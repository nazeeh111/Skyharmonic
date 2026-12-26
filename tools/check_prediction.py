"""Check anonymous forecast decisions and reaggregate them without NumPy."""
from __future__ import annotations
from collections import Counter
from hashlib import sha256
from itertools import product
import json
import math
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SOURCES={'docs/prediction-design.md','docs/clock-design.md','tools/clock_fit.cjs','docs/waveform-sources.json','results/waveforms.json',
         'web/inference.js','web/forecast.js','web/transport.js','tools/prediction.cjs',
         'tools/engine.cjs','sky/study/prediction.py','sky/study/audio.py',
         'sky/study/listening.py','sky/study/event.py','sky/study/passages.py'}
BASE=('clock','peak','spectrum')
METHODS=BASE+('outside','middle','pooled','strongest','reversed')
FLAGS=('answered','correct','omitted','swapped','late','reversed_answers','supported',
       'omitted_supported','swapped_supported','late_supported')


def check(value,why):
    if not value:raise ValueError('Prediction check: '+why)


def check_order(row):
    check(set(row)=={'hits','reversed_hits','qualified','error','initial','joint2','joint5',*FLAGS},'ordered fields')
    for k in ('hits','reversed_hits','joint2','joint5',*FLAGS):
        check(type(row[k]) is int and 0<=row[k]<=512,'ordered count')
    check(type(row['qualified']) is bool and type(row['initial']) is int and 0<=row['initial']<=30,'ordered starting clock')
    err=row['error']
    check(err is None or type(err) is int and 0<=err<=60,'ordered fitted clock')
    check(row['correct']<=row['answered']<=row['supported'] and row['correct']<=row['hits'],'ordered decision')
    check(row['omitted_supported']<=row['supported'],'ordered removal created support')
    if err is None:
        check(row['hits']<=512-row['supported'] and not row['correct'],'unsupported ordered source won')
    else:
        check(row['supported']==512,'ordered source support missing')
    for s in (2,5):
        check(row['joint'+str(s)]==(row['hits'] if err is not None and err<=s else 0),'joint clock outcome')
    for f in ('omitted','swapped','late'):
        check(row[f]<=row[f+'_supported'],'ordered unsupported control')
    if not row['qualified']:
        check(not any(row[k] for k in ('answered','omitted','swapped','late','reversed_answers')),'ordered eligibility')


def checked_rows(rows,previous):
    check(len(rows)==len(previous)==40,'expected all 40 signals')
    for i,(row,ref) in enumerate(zip(rows,previous,strict=True)):
        check(set(row)=={'id','block','queries','diagnostic','ordered','hits',*FLAGS} and
              row['id']==ref['id']==f'Z{i+1:02d}' and row['block']==ref['block'] and
              row['queries']==ref['queries']==512,'row membership')
        check(set(row['hits'])==set(METHODS) and
              all(row['hits'][m]==ref['hits'][m] for m in BASE),'baseline or method changed')
        for v in [*(row[f] for f in FLAGS),*row['hits'].values()]:
            check(type(v) is int and 0<=v<=512,'invalid count')
        check(row['correct']<=row['answered']<=row['supported'] and
              row['reversed_answers']<=row['supported'] and
              row['correct']<=row['hits']['pooled'],'decision or tie')
        for f in ('omitted','late','swapped'):
            check(row[f]<=row[f+'_supported'],'answer with no comparison')
        check(row['omitted_supported']<=row['supported'],'a removal created support')
        check_order(row['ordered'])
        d=row['diagnostic']
        if d['status'] in ('signal','track'):
            check(set(d)=={'status'},'measurements on untestable signal')
            continue
        measures=('observed','smooth','other','reversed','flightValid','smoothValid','otherSmooth','reverseSmooth')
        check(set(d)=={'status','total','reverseAhead','otherAhead',*measures} and
              d['total']==30 and all(type(d[k]) is int and 0<=d[k]<=30 for k in measures),
              'held section size')
        def state(source,base):
            a,b=d[source],d[base]
            check(a<=d['flightValid'] and b<=d['smoothValid'],'unsupported diagnostic hit')
            if min(d['flightValid'],d['smoothValid'])<27:return 'range'
            return 'weak' if a<15 else 'ahead' if a-b>=5 else 'ambiguous'
        check(d['status']==state('observed','smooth'),'unexpected support label')
        check(d['reverseAhead'] is (state('reversed','reverseSmooth')=='ahead'),'reversal lead')
        check(d['otherAhead'] is (state('other','otherSmooth')=='ahead'),'donor lead')


def ordered(rows):
    d=[r['ordered'] for r in rows]
    errors=[r['error'] for r in d if r['error'] is not None]
    queries=len(d)*512
    pct=lambda k:round(100*sum(r[k] for r in d)/queries,3)
    return dict(n=len(d),eligible=sum(r['qualified'] for r in d),queries=queries,
                earlier=round(100*sum(r['hits']['spectrum'] for r in rows)/queries,3),
                forced=pct('hits'),reversed=pct('reversed_hits'),paired2=pct('joint2'),paired5=pct('joint5'),
                supported_files=len(errors),initial2=sum(r['initial']<=2 for r in d),
                within2=sum(e<=2 for e in errors),within5=sum(e<=5 for e in errors),
                answered_files=sum(r['answered']>0 for r in d),
                **{k:sum(r[k] for r in d) for k in FLAGS})


def summarize(rows):
    n=sum(r['queries'] for r in rows)
    hits={k:sum(r['hits'][k] for r in rows) for k in METHODS}
    rates={k:round(v/n*100,3) for k,v in hits.items()}
    scores=[r['diagnostic'] for r in rows]
    return {'files':len(rows),'queries':n,'ranking_percent':rates,
            'ordered':ordered(rows),
            'difference_pp':round((hits['pooled']-hits['spectrum'])*100/n,3),
            'answered_files':sum(r['answered']>0 for r in rows),
            **{k:sum(r[k] for r in rows) for k in FLAGS},
            'decisions':dict(sorted(Counter(s['status'] for s in scores).items())),
            'reversal_leads':sum(s.get('reverseAhead',False) for s in scores),
            'donor_leads':sum(s.get('otherAhead',False) for s in scores)}


def blocks(rows):
    # Descriptive sensitivity to resampling six whole source days. Keep the
    # same candidate sets. The 512 reuses of each signal are not independent.
    days=sorted(set(r['block'] for r in rows))
    check(days==[f'B{i}' for i in range(1,7)],'incomplete blocks')
    groups=[[r for r in rows if r['block']==d] for d in days]
    def resample(hit):
        counts=[(sum(hit(r)-r['hits']['spectrum'] for r in g),len(g)*512) for g in groups]
        ratios=sorted(100*sum(a for a,b in p)/sum(b for a,b in p) for p in product(counts,repeat=6))
        return [round(ratios[math.ceil(q*len(ratios))-1],3) for q in (.025,.975)]
    lo,hi=resample(lambda r:r['hits']['pooled'])
    timing=resample(lambda r:r['ordered']['hits'])
    return {**summarize(rows),'ordered_by_day':[ordered(g) for g in groups],
            'ordered_development':ordered(rows[:22]),'day_delta_pp':[summarize(g)['difference_pp'] for g in groups],
            'resampling_range_pp':[lo,hi],'ordered_range_pp':timing}


def verify():
    report=json.loads((ROOT/'results/prediction.json').read_bytes())
    check(set(report)=={'files','cohorts'} and set(report['files'])==SOURCES,'sources')
    for name,h in report['files'].items():
        check(sha256((ROOT/name).read_bytes()).hexdigest()==h,'changed source '+name)
    previous=json.loads((ROOT/'results/waveforms.json').read_bytes())['raw']
    check(set(report['cohorts'])=={'0','30'},'clock cohorts')
    scores={}
    for clock,rows in report['cohorts'].items():
        checked_rows(rows,previous['cohorts'][clock]['rows'])
        if clock=='0':
            check(all(r['ordered']['initial']==0 and r['ordered']['error'] in (0,None) for r in rows),'exact clock')
        scores[clock]=blocks(rows)
    return scores


if __name__=='__main__':
    print(json.dumps(verify(),indent=2))
