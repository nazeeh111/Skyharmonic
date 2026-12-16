"""Rescore released outcome rows, not the location or recordings of third parties."""
from collections import Counter
from pathlib import Path
import csv,json,math
import numpy as np
from .common import *

AW=SOURCES/'aircraftwitness-main'
RATE=math.pi/400


def csv_rows(path):
    with Path(path).open(encoding='utf-8-sig',newline='') as source:
        yield from csv.DictReader(source)


def json_rows(path):
    with path.open() as source:
        yield from map(json.loads,source)


def summarize(xs):
    ok=[float(r['distance_km'])*1000 for r in xs if r['status']=='ok']
    hits=sum(d<=1000 for d in ok)
    # Only a diagnostic. Independent, uniform square guesses are not a model
    # for repeated environmental measurements or for the other study designs.
    return dict(n=len(xs),answers=len(ok),hits=hits,median_m=med(ok),p90_m=quantile(ok,.9),
                missing=sum(r['status']=='missing' for r in xs),
                statuses=dict(Counter(r['status'] for r in xs)))


def witness(folder=AW):
    pins=read(ROOT/'docs/aircraftwitness-sha256.json')
    for rel,expected in pins.items():
        require(filehash(folder/rel)==expected,"AircraftWitness source mismatch: "+rel)
    out={}
    for cohort,n,arms in [('fresh',73,12),('e2e',1600,9)]:
        # Deliberately do not retain the source recording ID, identifier, location,
        # URL or time in any derived table. Use cluster keys in RAM only.
        rows=[]
        for r in csv_rows(folder/f'results/{cohort}_rows.csv'):
            row={k:r[k] for k in ['entrant','arm','packet','status','distance_km','hit']}
            row['cluster']=r.get('place') or r['place_group']
            require((row['status']=='ok')==bool(row['distance_km']),'inconsistent answer')
            h=bool(row['distance_km']) and float(row['distance_km'])<=1
            require(int(row['hit'])==h,'hit disagreement')
            rows.append(row)
        official=read(folder/f'results/{cohort}_results.json')['entrants']
        by=group(rows,lambda r:(r['entrant'],r['arm']))
        require(len(by)==arms,"entrant/arm count")
        report={}
        for (method,arm),xx in sorted(by.items()):
            require(len(xx)==len(set(r["packet"] for r in xx))==n,"duplicate/missing result")
            summary=summarize(xx)
            expected=official[method][arm]
            for a,b in (('answers','answered'),('hits','hits')):
                require(summary[a]==expected[b],"released count mismatch")
            groups=group(xx,lambda r:r['cluster'])
            summary['groups']=len(groups)
            summary['groups_with_hit']=sum(any(int(r["hit"]) for r in g) for g in groups.values())
            if cohort=='fresh':
                require(summary['groups_with_hit']==expected['hit_places'],'place count')
                summary['uniform_expected_groups']=round(sum(1-(1-RATE)**len(g) for g in groups.values()),5)
                summary['uniform_expected_if_answered']=round(sum(1-(1-RATE)**sum(r['status']=="ok" for r in g) for g in groups.values()),5)
                summary['place_hits_wilson95']=wilson(summary['groups_with_hit'],len(groups))
            report.setdefault(method,{})[arm]=summary
        # A restricted paired comparison for controls with incomplete execution.
        for method,arms_report in report.items():
            maps={arm:{r['packet']:r for r in by[method,arm]} for arm in "PWA"}
            for control in "WA":
                eligible=[key for key in maps["P"] if all(maps[a][key]["status"]!="missing" for a in ("P",control))]
                arms_report[control]['paired_available']={
                    'n':len(eligible),'primary_hits':sum(int(maps['P'][i]['hit']) for i in eligible),
                    'control_hits':sum(int(maps[control][i]['hit']) for i in eligible)}
        out[cohort]=report
    reported={}
    for r in csv_rows(folder/"data/results.csv"):
        if r['set']=='Test set' and r['column'] in ('ans','hits','n','wt','wa','sites'):
            reported.setdefault(r['entrant'],{})[r['column']]=int(r['value'])
    out['test360_published_cells']=reported
    liv=[r for r in json_rows(folder/'data/benchmark_answers.jsonl')
         if r['subset']=='LIV' and r['task']=='T1' and r['setup']=='protocol' and not r['oracle']]
    out['livermore_legacy_2s']={}
    for k,rs in group(liv,lambda r:r['method']+' '+r['version']).items():
        require(len(rs)==40 and len({r['recording'] for r in rs})==40,'legacy trial count')
        err=[float(r["error_m"]) for r in rs if r["status"]=="ok" and r["error_m"] is not None]
        out['livermore_legacy_2s'][k]=dict(n=len(rs),answers=len(err),median_m=med(err),p90_m=quantile(err,.90),
            hits1km=sum(x<=1000 for x in err),hits500m=sum(x<=500 for x in err),
            median_runtime_s=med(float(r['runtime_s']) for r in rs if r.get('runtime_s') is not None))
    cov=list(json_rows(folder/'data/coverage.jsonl'))
    out['inventory']={'rows':len(cov),'cut_status':dict(Counter(r['cut_status'] for r in cov)),
        'positive_pass_count':sum((r["pass_count"] or 0)>0 for r in cov),
        'unknown_counts':sum(r["pass_count"] is None for r in cov),
        'zero_counts':sum(r['pass_count']==0 for r in cov),
        'pass_labels':sum((r['pass_count'] or 0) for r in cov)}
    out['uniform_20km']={'per_250m':RATE/16,'per_1000m':RATE,'expected_20_at_1km':20*RATE}
    return out


if __name__=='__main__':
    with offline():
        w=witness()
        store(RESULTS/'witness.json',w)
        for cohort in ('fresh','e2e'):
            print(cohort,{k:[(r[a]['answers'],r[a]['hits']) for a in 'PWA'] for k,r in w[cohort].items()})
        print(w['inventory'])
