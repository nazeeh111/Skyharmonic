"""Recount every scheduled, paired, corrupted and hindsight answer.

Standard library only. The anonymous ledger contains counts and errors.
Rebuilding individual probability surfaces requires the offline study.
"""
from collections import Counter
from hashlib import sha256
from itertools import product
from math import ceil,comb,isfinite
from pathlib import Path
from statistics import mean,median
import json

ROOT=Path(__file__).resolve().parents[1]
RESULTS=ROOT/'results'
EXPECTED='2d4f8b4439408b2724623bbda820b72259920c54cb94d1f3bc894788c5c41eab'
PROFILE='4169f4d9af96499ebe25156c0a45a7d0ec50515c5c63f1de2634fc8e17a9dfdf'
FILES={'docs/choice-design.md','docs/background-design.md','sky/study/choice.py',
       'sky/study/common.py','sky/study/background.py','sky/study/estimator.py',
       'sky/study/field.py','sky/study/replay.py','sky/study/pathak.py','sky/study/score.py',
       'results/background-trials.json'}
NAMES=tuple(f'G{n:02d}' for n in range(1,33))
POLICIES=('next','geometry','uncertainty','all','reach','distance','separate','defer')
GEOMETRIES=('forecast','updated')
DELAYS=(6,0,30)
CONTROLS=('primary','wrong','swap','missing')
FIELDS={'answer','used','score','reason','area_km2','mass','clock_error_s','error_m',
        'covered','false_confident','work'}
REASONS={'no eligible pass','all opportunities passed','no usable observation',
         'accepted','insufficient precision','inconsistent observations','competing regions'}


def check(ok,msg='Inconsistent or incomplete pass-selection ledger.'):
    if not ok:raise ValueError(msg)


def real(v):return type(v) in (float,int) and isfinite(v)
def count(v):return type(v) is int and v>=0
def site(name):return 'S'+str(NAMES.index(name)%4+1)
def med(values):
    a=list(values)
    return round(median(a),4) if a else None


def score(r,used):
    check(set(r)==FIELDS and count(r['used']) and r['used']==used)
    check(r['reason'] in REASONS and r['answer'] is (r['reason']=='accepted'))
    check(type(r['covered']) is bool and r['false_confident'] is (r['answer'] and not r['covered']))
    check(r['work']==used*160*160*3 and real(r['score']))
    if not used:
        check(not r['covered'] and not r['answer'] and r['mass']==[] and r['score']==-1e6)
        check(r['area_km2'] is None and r['error_m'] is None and r['clock_error_s'] is None)
        return
    check(0<=r['clock_error_s']<=60 and 0<=r['error_m']<=28285)
    check(0<r['area_km2']<=400 and abs(64*r['area_km2']-round(64*r['area_km2']))<.0001)
    masses=r['mass']
    check(len(masses)>0 and masses==sorted(masses,reverse=True) and all(0<=v<=1 for v in masses))
    check(.9-len(masses)*1e-6<=sum(masses)<=1+len(masses)*1e-6)
    check(r['reason'] in {'accepted','insufficient precision','inconsistent observations','competing regions'})
    if r['reason']=='competing regions':check(masses[1]>=.15)
    if r['answer']:
        check(r['area_km2']<=12 and (len(masses)<2 or masses[1]<.15))
        check(r['score']+r['area_km2']*.001>=.4999999)


def validate_ceiling(r):
    check(set(r)=={'id','site','delay',*GEOMETRIES})
    check(r['id'] in NAMES and r['site']==site(r['id']) and r['delay'] in DELAYS)
    for g in GEOMETRIES:
        q=r[g]
        check(set(q)=={'usable','tested','answers','km','near'} and all(map(count,q.values())))
        check(q['tested']==sum(comb(q['usable'],k) for k in (1,2,3)))
        check(q['near']<=q['km']<=q['answers']<=q['tested'])


def validate_row(r,cap):
    p,c=r['policy'],r['control']
    fields={'id','site','delay','control','policy','passed','opportunities','inspections','eligible',
            'wait_s','updates','cpu_ms','update_ms','events',*GEOMETRIES}
    if c=='missing':fields.add('removed')
    if c=='swap':fields.add('no_donor')
    check(set(r)==fields and r['site']==site(r['id']))
    check(p in POLICIES and r['delay'] in DELAYS and c in (CONTROLS if r['delay']==6 else ('primary',)))
    check(all(count(r[k]) for k in ('opportunities','passed','updates','eligible','inspections')))
    check(all(real(r[k]) and r[k]>=0 for k in ('cpu_ms','update_ms','wait_s')))
    n=r['inspections']
    check(r['updates']<=n==len(r['events']) and n+r['passed']<=r['eligible']<=r['opportunities']<=512)
    if p=='all':check(n==r['eligible'])
    else:check(n<=3)
    if p!='defer':check(r['passed']==0)
    if p in ('next','all'):check(n==(r['eligible'] if p=='all' else min(3,r['eligible'])))
    check(120<=r['wait_s']<=2700 and (p!='all' and n==3 or r['wait_s']==2700))
    if c=='missing':
        check(count(r['removed']) and r['removed']<=r['opportunities']-r['eligible'])
        check(not r['updates'] and r['forecast']==r['updated'])
    if c=='swap':check(type(r['no_donor']) is bool)
    check(r['updates']==sum(e['changed'] for e in r['events']))
    for e in r['events']:
        check(set(e)=={'options','discard','changed','discard_after','invalid','counts'})
        check(all(type(e[k]) is bool for k in ('discard','changed','discard_after','invalid')))
        check(count(e['options']) and 1<=e['options']<=r['eligible'])
        check(not e['invalid'] or (e['discard'] and e['discard_after']))
        check(e['changed'] or e['discard']==e['discard_after'])
        if p in POLICIES[:4]:check(e['counts'] is None)
        else:
            a,b,x,y=e['counts']
            check(all(map(count,e['counts'])) and y<=x<=b<=256 and b*2<=a<=b+256)
    for g,discard in zip(GEOMETRIES,('discard','discard_after'),strict=True):
        q=r[g]
        score(q,n-sum(e[discard] for e in r['events']))
        if not n:check(q['reason']==('all opportunities passed' if r['eligible'] else 'no eligible pass'))
        elif not q['used']:check(q['reason']=='no usable observation')
        if c=='primary':
            top=cap[g]
            check(q['used']<=top['usable']<=r['eligible'])
            if p=='all':check(q['used']==top['usable'])
            if q['answer'] and p!='all':
                check(top['answers']>0 and (q['error_m']>=1000 or top['km']>0)
                      and (q['error_m']>=250 or top['near']>0))
        if c=='wrong' or r.get('no_donor'):check(not q['used'])


def cpu(r,g):return r['cpu_ms']+(r['update_ms'] if g=='updated' else 0)


def tie(name):
    return sha256(json.dumps(['tie',name],separators=(',',':')).encode()).hexdigest()


def profiles(groups,path=None):
    raw=(path or RESULTS/'choice-profiles.json').read_bytes()
    check(sha256(raw).hexdigest()==PROFILE)
    data=json.loads(raw)
    check(set(data)=={'groups','schema','kind','side_cells','cell_km2'})
    check(data['schema']==1 and data['kind']=='virtual probability rank counts' and
          data['side_cells']==160 and data['cell_km2']==1/64)
    records=data['groups']
    check(set(records)=={'background/'+p+'/'+g for p in POLICIES for g in GEOMETRIES})
    for p,g in product(POLICIES,GEOMETRIES):
        ref=records['background/'+p+'/'+g]
        check(set(ref)=={'levels','cases'})
        lev=ref['levels']
        check(lev==sorted(set(lev)) and 0<=lev[0]<=lev[-1]<=1)
        check(set(ref['cases'])=={r['id'] for r in groups[p] if r[g]['used']})
        for case in ref['cases'].values():
            check(set(case)=={'ordinal','cells'} and case['ordinal'] in range(len(lev)))
            check(len(case['cells'])==len(lev))
            l=h=0
            for low,high in case['cells']:
                check(count(low) and count(high) and l<=low<=high<=160*160 and high>=h)
                l,h=low,high
    return records


def area_check(profile,chosen,reported):
    cases=[profile['cases'][r['id']] for r in chosen]
    k=len(cases)
    ranks=sorted(c['ordinal'] for c in cases)
    j=ranks[ceil(.9*k)-1]
    lo=sum(x<j for x in ranks)/k
    hi=sum(x<=j for x in ranks)/k
    weight=(.9-lo)/(hi-lo)
    cells=[case['cells'][j] for case in cases]
    value=mean((l*(1-weight)+h*weight)/64 for l,h in cells)
    check(reported['mean_area_km2']==round(value,5),'incorrect matched area')
    check(reported['boundary_mass']==round(profile['levels'][j],10))
    check(reported['boundary_fraction']==round(weight,6))
    check(reported['bracket']==[round(lo,5),round(hi,5)])


def frontier(block,rows,policies,g,forced,records):
    ranked={}
    for p in policies:
        usable=[r for r in rows[p] if r[g]['used'] and r[g]['reason']!='inconsistent observations']
        eligible=usable if forced else [r for r in usable if r[g]['answer']]
        ranked[p]=sorted(eligible,key=lambda r:(-r[g]['score'],tie(r['id'])))
    n=min(map(len,ranked.values()))
    check(block['max_k']==n and block['n']==32)
    check(block['selection']==('forced rank including abstentions' if forced else 'accepted only'))
    expected=sorted({min(n,k) for k in (4,8,12,20)}) if n else []
    check(len(block['levels'])==len(expected))
    for k,level in zip(expected,block['levels'],strict=True):
        check(set(level)==set(policies))
        for p,r in level.items():
            chosen=ranked[p][:k]
            area_check(records['background/'+p+'/'+g],chosen,r)
            selected=[t[g] for t in chosen]
            errors=sorted(q['error_m'] for q in selected)
            check(r['windows']==[t['id'] for t in chosen] and r['k']==k and r['rate']==round(k/32,5))
            check(r['median_m']==med(errors) and r['p90_m']==errors[ceil(.9*k)-1])
            check(r['within_1km']==sum(e<=1000 for e in errors))
            check(r['raw_area_km2']==med(q['area_km2'] for q in selected))
            check(r['raw_coverage']==round(sum(q['covered'] for q in selected)/k,5))
            check(r['forced_by_reason']==Counter(q['reason'] for q in selected if not q['answer']))
            check(r['median_wait_min']==med(q['wait_s']/60 for q in chosen))
            check(r['median_cpu_ms']==med(cpu(q,g) for q in chosen))
            check(r['mean_wait_all_min']==round(mean(q['wait_s']/60 for q in rows[p]),4))
            check(r['mean_cpu_all_ms']==round(mean(cpu(q,g) for q in rows[p]),4))
            check(r['evaluations_all']==sum(q[g]['work'] for q in rows[p]))
            check(r['inspections_all']==sum(q['inspections'] for q in rows[p]))
            lo,hi=r['bracket']
            f=r['boundary_fraction']
            check(r['coverage']==.9 and 0<=lo<.9<=hi<=1 and 0<=f<=1)
            check(abs((1-f)*lo+f*hi-.9)<1e-5)
            check(0<=r['mean_area_km2']<=400 and 0<=r['boundary_mass']<=1)


def describe(rows,g):
    choices=[r[g] for r in rows]
    decided=[q for q in choices if q['answer']]
    events=[e for r in rows for e in r['events']]
    participants=[e['counts'] for e in events if e['counts'] is not None]
    return dict(n=len(rows),empty=sum(not r['eligible'] for r in rows),
        eligible=sum(r['eligible'] for r in rows),inspected=len(events),
        invalid=sum(e['invalid'] for e in events),updated=sum(e['changed'] for e in events),
        rescued=sum(e['discard'] and not e['discard_after'] for e in events),
        lost=sum(not e['discard'] and e['discard_after'] for e in events),
        passed=sum(r['passed'] for r in rows),usable=sum(q['used'] for q in choices),
        none=sum(not q['used'] for q in choices),answers=len(decided),
        near=sum(q['error_m']<=250 for q in decided),km=sum(q['error_m']<=1000 for q in decided),
        excluded=sum(q['false_confident'] for q in decided),reasons=dict(Counter(q['reason'] for q in choices)),
        wait_min=med(r['wait_s']/60 for r in rows),cpu_ms=med(cpu(r,g) for r in rows),
        median_m=med(q['error_m'] for q in decided),median_area=med(q['area_km2'] for q in decided),
        clock_s=med(q['clock_error_s'] for q in decided),
        diagnostic=[sum(c) for c in zip(*participants)])


def potential(rows,g):
    caps=[r[g] for r in rows]
    return dict(n=len(rows),tested=sum(q['tested'] for q in caps),usable=sum(q['usable'] for q in caps),
        possible=sum(q['answers']>0 for q in caps),accepted=sum(q['answers'] for q in caps),
        km=sum(q['km']>0 for q in caps),near=sum(q['near']>0 for q in caps),
        none=sum(q['usable']==0 for q in caps),few=sum(q['usable']<3 for q in caps))


def group(data,delay,g,site_id=None):
    use=lambda r:r['delay']==delay and (site_id is None or r['site']==site_id)
    caps=[r for r in data['ceilings'] if use(r)]
    rows=[r for r in data['rows'] if use(r) and r['control']=='primary']
    return dict(bound=potential(caps,g),
                policies={p:describe([r for r in rows if r['policy']==p],g) for p in POLICIES})


def window(cap,index):
    # Only the anonymous counts and answer diagnostics drive the interface.
    public=dict(cap,policies={})
    for name in POLICIES:
        r=index[cap['id'],cap['delay'],'primary',name]
        entry={k:r[k] for k in ('eligible','inspections','wait_s','updates')}
        for g in GEOMETRIES:
            q=r[g]
            entry[g]=dict(reason=q['reason'],used=q['used'])
            if q['answer']:
                entry[g].update({k:q[k] for k in ('error_m','clock_error_s','area_km2','covered')})
        public['policies'][name]=entry
    return public


def recount(data,rank_path=None):
    check(set(data)=={'rows','ceilings','matched','files'})
    check(set(data['files'])==FILES)
    for name,value in data['files'].items():check(sha256((ROOT/name).read_bytes()).hexdigest()==value)
    index={(r['id'],r['delay']):r for r in data['ceilings']}
    check(len(index)==len(data['ceilings'])==96 and set(index)==set(product(NAMES,DELAYS)))
    for cap in index.values():validate_ceiling(cap)
    rows=data['rows']
    keys={(r['id'],r['delay'],r['control'],r['policy']):r for r in rows}
    needed={(i,d,c,p) for i,d,p in product(NAMES,DELAYS,POLICIES)
                      for c in (CONTROLS if d==6 else ('primary',))}
    check(len(keys)==len(rows)==1536 and set(keys)==needed)
    for (i,d,c,p),r in keys.items():
        validate_row(r,index[i,d])
        reference=keys[i,d,c,'next']
        check(all(r.get(k)==reference.get(k) for k in ('opportunities','eligible','removed','no_donor')))
        if c=='swap':
            following=NAMES[(NAMES.index(i)+1)%len(NAMES)]
            check(r['no_donor'] is (not keys[following,d,'primary',p]['opportunities']))
        if c!='missing':check(r['eligible']==keys[i,d,'primary',p]['eligible'])
    legacy=[q for q in json.loads((RESULTS/'background-trials.json').read_bytes()) if q['method']=='curve']
    check(len(legacy)==480)
    for old in legacy:
        r=keys[old['id'],old['delay_s'],old['control'],old['policy']]
        for k in ('error_m','area_km2','score','work','reason','answer','covered','false_confident','used'):
            check(old[k]==r['forecast'][k])
        for k in ('opportunities','inspections','eligible','site','wait_s'):check(old[k]==r[k])
        check(old['alternative_mass']==r['forecast']['mass'])
        check(old['inspected']==[dict(sequence=i+1,options=e['options'],discard=e['discard'])
                                  for i,e in enumerate(r['events'])])
    matched=data['matched']
    check(set(matched)==set(GEOMETRIES))
    groups={p:[keys[i,6,'primary',p] for i in NAMES] for p in POLICIES}
    records=profiles(groups,rank_path)
    for g in GEOMETRIES:
        check(set(matched[g])=={'all','primary'})
        for key,policies in [('all',POLICIES),('primary',('reach','separate'))]:
            summary=matched[g][key]
            frontier(summary,groups,policies,g,False,records)
            frontier(summary['ranked_only'],groups,policies,g,True,records)
    controls=[r for r in rows if r['control']!='primary']
    return dict(n=len(rows),total={str(d):{g:group(data,d,g) for g in GEOMETRIES} for d in DELAYS},
        sites={'S'+str(k):{g:group(data,6,g,'S'+str(k)) for g in GEOMETRIES} for k in range(1,5)},
        missing_donor=sum(keys[i,6,'swap','next']['no_donor'] for i in NAMES),
        removed=sum(keys[i,6,'missing','next']['removed'] for i in NAMES),
        controls={g:{p:{c:describe([r for r in controls if r['policy']==p and r['control']==c],g)['answers']
                    for c in CONTROLS[1:]} for p in POLICIES} for g in GEOMETRIES},
        matched=matched,windows=[window(q,keys) for q in data['ceilings']])


def verify(path=None):
    raw=(path or RESULTS/'choice.json').read_bytes()
    check(sha256(raw).hexdigest()==EXPECTED,'Unexpected pass-selection ledger.')
    return recount(json.loads(raw))


if __name__=='__main__':
    out=verify()
    print(json.dumps(dict(n=out['n'],six_seconds=out['total']['6'],controls=out['controls']),indent=2))
