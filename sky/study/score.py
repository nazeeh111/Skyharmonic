"""Complete denominators, retained modes, honest matched-rate comparison."""
import math
import statistics
from pathlib import Path
import numpy as np
from .common import *
from .estimator import GRID,cell,CELL_AREA,region,LEVEL


def metrics(rows):
    chosen=[r for r in rows if r["answer"]]
    errors=[r['error_m'] for r in chosen]
    n=len(rows);k=len(chosen)
    hits=sum(e<=1000 for e in errors)
    covered=sum(r['covered'] for r in chosen)
    confident=sum(not r['covered'] for r in chosen)
    return dict(n=n,answers=k,answer_fraction=round(k/n,5) if n else None,
            answer_wilson95=wilson(k,n),abstentions=n-k,empty=sum(not r['eligible'] for r in rows),
            within_250m=sum(d<=250 for d in errors),within_1km=hits,hit_wilson95_all=wilson(hits,n),
            false_confident=confident,over_1km=k-hits,
            coverage=round(covered/k,5) if k else None,coverage_wilson95=wilson(covered,k),
            median_m=med(errors),p90_m=quantile(errors,.9),
            median_area_km2=med(r["area_km2"] for r in chosen),
            median_wait_min=med(r["wait_s"]/60 for r in rows),
            median_wait_answered_min=med(r["wait_s"]/60 for r in chosen),
            median_cpu_ms=med(r["cpu_ms"] for r in rows),
            inspections=sum(r["inspections"] for r in rows),discards=sum(r["discards"] for r in rows))


def breakdown(rows):
    return {k:{v:metrics(g) for v,g in group(rows,lambda r:r[k]).items()} for k in ['site','day']}


def rank_curve(w,truth_cell):
    """HPD entry score = mass of cells strictly denser than the true cell."""
    ordered=np.sort(np.asarray(w,dtype=float))[::-1]
    cdf=np.cumsum(ordered)
    cdf=np.minimum(cdf/cdf[-1],1.)
    greater=int(np.searchsorted(-ordered,-w[truth_cell],side='left'))
    score=float(cdf[greater-1]) if greater else 0.
    return score,ordered,cdf


def area_at(curve,q,include):
    _,ordered,cdf=curve
    if q<=0 and not include:return 0.
    i=np.searchsorted(cdf,q,side='right' if include else 'left')
    if i>=len(cdf):return 400.
    return float(np.searchsorted(-ordered,-ordered[i],side='right')*CELL_AREA)


def standardize(curves,target=.90):
    """Post-hoc interpolation at exactly matched empirical conditional coverage.

    At the boundary score, use the larger set with probability alpha. This is
    a descriptive statistic for area, not a prospective confidence guarantee.
    """
    scores=np.array([x[0] for x in curves])
    n=len(scores)
    require(n>0 and 0<target<=1,'empty comparison')
    q=float(np.sort(scores)[math.ceil(target*n)-1])
    lo=float((scores<q).mean());hi=float((scores<=q).mean())
    alpha=(target-lo)/(hi-lo)
    area=statistics.mean((1-alpha)*area_at(c,q,False)+alpha*area_at(c,q,True) for c in curves)
    return dict(coverage=target,mean_area_km2=round(area,5),boundary_mass=round(q,10),
                boundary_fraction=round(alpha,6),bracket=[round(lo,5),round(hi,5)])


def conformal_calibration(development):
    # Finite-sample split-conformal order statistic. When not enough answered
    # examples exist, use all 400 km². Repeated sites are not exchangeable.
    n=len(development)
    k=math.ceil((n+1)*.90)
    if k>n:return 1.
    return float(np.sort([c[0] for c in development])[k-1])


def _frontier(groups,curves,training=None,*,forced=False):
    """Compute ranked frontiers. Do not use an evaluation label to rank answers."""
    def rank(g):
        ok=([r for r in g if r['used']>0 and r['reason']!='inconsistent observations']
            if forced else [r for r in g if r['answer']])
        return sorted(ok,key=lambda r:(-r['score'],digest(("tie",r["id"]))))
    ranks={k:rank(g) for k,g in groups.items()}
    counts={len(g) for g in groups.values()}
    require(len(counts)==1 and len({tuple(sorted(r['id'] for r in g)) for g in groups.values()})==1,'cohort mismatch')
    n=counts.pop()
    ceiling=min(map(len,ranks.values()))
    common=dict(n=n,max_k=ceiling,selection='forced rank including abstentions' if forced else 'accepted only',
                area_estimand='retrospective mean area at matched empirical coverage, randomized boundary')
    if not ceiling:return dict(**common,levels=[])
    levels=[]
    for k in sorted({min(ceiling,value) for value in [4,8,12,math.ceil(n*.6)]}):
        out={}
        for name,ranked in ranks.items():
            r=ranked[:k]
            cs=[curves[t['token']] for t in r]
            stats=standardize(cs)
            stats.update(k=k,rate=round(k/n,5),median_m=med(t['error_m'] for t in r),
                         p90_m=quantile([t['error_m'] for t in r],.9),
                         within_1km=sum(t['error_m']<=1000 for t in r),
                         raw_area_km2=med(t['area_km2'] for t in r),
                         raw_coverage=round(sum(t['covered'] for t in r)/k,5),
                         median_wait_min=med(t['wait_s']/60 for t in r),
                         mean_wait_all_min=round(statistics.mean(t['wait_s']/60 for t in groups[name]),4),
                         median_cpu_ms=med(t['cpu_ms'] for t in r),
                         mean_cpu_all_ms=round(statistics.mean(t['cpu_ms'] for t in groups[name]),4),
                         inspections_all=sum(t['inspections'] for t in groups[name]),
                         evaluations_all=sum(t['work'] for t in groups[name]),
                         forced_by_reason={reason:len(g) for reason,g in group(
                             [t for t in r if not t['answer']],lambda row:row['reason']).items()})
            if training:
                dev=rank(training[name])
                # Matched answer fraction in the small development cohort.
                chosen=dev[:math.ceil(len(training[name])*k/n)]
                mass=conformal_calibration([curves[t['token']] for t in chosen])
                required=math.ceil((len(chosen)+1)*.90)
                insufficient=required>len(chosen)
                stats.update(development_n=len(chosen),development_rank_required=required,
                             calibration_available=not insufficient,
                             development_mass=None if insufficient else round(mass,9),
                             development_mean_area_km2=None if insufficient else round(statistics.mean(area_at(c,mass,True) for c in cs),5),
                             development_coverage=None if insufficient else round(sum(c[0]<=mass for c in cs)/k,5),
                             fallback_area_km2=400 if insufficient else None)
            out[name]=stats
        levels.append(out)
    return dict(**common,levels=levels)


def compare(groups,curves,training=None):
    accepted=_frontier(groups,curves,training)
    accepted['ranked_only']=_frontier(groups,curves,training,forced=True)
    return accepted


def sensitivity(rows):
    out={}
    for factor in ['site','day']:
        levels=sorted({r[factor] for r in rows})
        stats=[metrics([r for r in rows if r[factor]!=key]) for key in levels] if len(levels)>1 else []
        def bounds(key):
            vals=[s[key] for s in stats if s[key] is not None]
            return [min(vals),max(vals)] if vals else None
        out[factor]=dict(groups=len(levels),leave_one_out={k:bounds(k) for k in ('answer_fraction','median_m','p90_m','coverage')})
    return out
