"""Audit the published detection masks, paired gains and spectrum fits."""
from hashlib import sha256
from pathlib import Path
from statistics import mean
import json

ROOT=Path(__file__).resolve().parents[1]
RESULTS=ROOT/'results'
EXPECTED='448fd9ec0ca2f4db4c0315d83e38f8c677af6d401d7b8d8d7807136450f64471'
FILES={'docs/spectrum-design.md','docs/waveform-sources.json','results/allowance.json',
       'results/learning.json','sky/study/allowance.py','sky/study/learning.py','sky/study/audio.py',
       'sky/study/event.py','sky/study/listening.py','sky/study/passages.py','sky/study/spectrum.py',
       'sky/study/spectral_scale.py','tools/allowance-trace.cjs','tools/engine.cjs','web/inference.js'}
LENGTHS={'ridge':2,'forward':2,'direction':2,'combined':3,'upper':2,'highband':3,'positive':3}
CONTROLS=('omitted','swapped','late','reverse')
PAIRED=('gained','lost','reversed_joint','reversed_first')
COLUMNS=('first','joint','answer','correct','high','wrong_high',*PAIRED)
LOSSES=('brier','conditional')


def check(ok):
    if not ok:raise ValueError('Invalid spectrum experiment.')


def summarize(rows):
    def average(values):
        v=[x for x in values if x is not None]
        return round(mean(v),7) if v else None
    out={}
    for key in LENGTHS:
        samples=[r['methods'][key] for r in rows]
        out[key]=dict(**{k:sum(a[k] for a in samples) for k in COLUMNS},
            **{k:average(a[k] for a in samples) for k in LOSSES},
            controls={k:[sum(a['controls'][k][j] for a in samples) for j in (0,1)]
                      for k in CONTROLS},
            improved=sum(a['gained']>a['lost'] for a in samples),
            worsened=sum(a['lost']>a['gained'] for a in samples),
            answering=sum(a['answer']>0 for a in samples))
    return dict(n=len(rows),queries=512*len(rows),methods=out,
                supported=sum(r['methods']['ridge']['conditional'] is not None for r in rows))


def recount(data):
    check(set(data)=={'files','draws','rows','folds'} and set(data['files'])==FILES)
    for p,h in data['files'].items():check(sha256((ROOT/p).read_bytes()).hexdigest()==h)
    prior=json.loads((RESULTS/'allowance.json').read_bytes())['rows']
    earlier=json.loads((RESULTS/'learning.json').read_bytes())
    rows,folds=data['rows'],data['folds']
    check(data['draws']==512 and len(rows)==len(prior)==40 and set(folds)==set(earlier['folds']))
    for k,v in folds.items():
        check(set(v)=={'paths','signals','params'} and set(v['params'])==set(LENGTHS))
        check(all(v[x]==earlier['folds'][k][x] for x in ('signals','paths')))
        check(v['params']['ridge']==earlier['folds'][k]['params']['ridge'])
        for label,params in v['params'].items():
            check(len(params)==LENGTHS[label] and abs(params[0])<99 and all(0<=x<99 for x in params[1:]))
    for r,a,prev in zip(rows,prior,earlier['rows'],strict=True):
        check(set(r)=={'id','block','frames','screen','below','methods'})
        check(type(r['below']) is bool and (not r['below'] or r['frames']>=24))
        check(all(r[k]==a[k]==prev[k] for k in ('id','block','frames','screen')))
        check(r['block'] in folds and set(r['methods'])==set(LENGTHS))
        base=prev['methods']['ridge']
        for name,t in r['methods'].items():
            check(set(t)=={*COLUMNS,*LOSSES,'controls'})
            check(all(type(t[f]) is int and 0<=t[f]<=512 for f in COLUMNS))
            check(t['correct']<=t['joint']<=t['first'] and t['reversed_joint']<=t['reversed_first'])
            check(t['correct']<=t['answer']<=a['tested']['main'] and (r['screen'] or not t['answer']))
            check(t['wrong_high']<=t['high']<=t['answer'] and t['high']-t['wrong_high']<=t['correct'])
            check(t['wrong_high']<=t['answer']-t['correct'])
            check(t['joint']==base['joint']+t['gained']-t['lost'])
            check(t['lost']<=base['joint'] and t['gained']<=512-base['joint'])
            if name=='ridge':
                check({k:v for k,v in t.items() if k not in PAIRED}==base and not t['gained'] and not t['lost'])
            check(set(t['controls'])==set(CONTROLS))
            for key,(hits,high) in t['controls'].items():
                check(0<=high<=hits<=a['tested'][key] and (r['screen'] or not hits))
            for key in LOSSES:
                check((t[key] is None)==(base[key] is None))
                if t[key] is not None:check(0<=t[key]<=1)
    return dict(total=summarize(rows),below=summarize([r for r in rows if r['below']]),
                days={k:summarize([r for r in rows if r['block']==k]) for k in folds},
                coefficients={k:fold['params']['combined'] for k,fold in folds.items()})


def verify(path=None):
    raw=(path or RESULTS/'spectrum.json').read_bytes()
    check(sha256(raw).hexdigest()==EXPECTED)
    return recount(json.loads(raw))


if __name__=='__main__':
    print(json.dumps(verify()['total'],indent=2))
