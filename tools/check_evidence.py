"""Recount the anonymous learned rules and finite simulation grids offline."""
from hashlib import sha256
import json
from pathlib import Path
from statistics import mean

ROOT=Path(__file__).resolve().parents[1]
RESULTS=ROOT/'results'
DAY_SHA='313031b7c944abb4b0fc4540a986fe2821d061887877aa39ac2b60a83d65c4b0'
GRID_SHA='3e44f20a9c2ba56af34ec8e75fdbe4d25d21c3b8071d02951775010512bfba20'
DAY_FILES={'docs/learning-design.md','docs/waveform-sources.json','results/allowance.json',
           'sky/study/allowance.py','sky/study/learning.py','sky/study/audio.py','sky/study/event.py',
           'sky/study/listening.py','sky/study/passages.py','tools/phase-trace.cjs',
           'tools/engine.cjs','web/inference.js','web/phase.js'}
GRID_FILES={'docs/limits-design.md','tools/limits.cjs','tools/engine.cjs','web/limits.js',
            'web/inference.js','web/simulation.js','results/pairing.json'}
MODES={'ridge':1,'phase':1,'shape':4,'full':6,'positive':6,'support':0}
COLUMNS=('first','joint','answer','correct','high','wrong_high')
CONTROLS=('omitted','swapped','late','reverse')
ARMS=('first','both','drift','omitted','swapped','late')
LEVELS=[25,50,100,200,500]


def check(cond):
    if not cond:raise ValueError('Unexpected comparison, inputs or count.')


def load(path,digest,field,names):
    raw=path.read_bytes()
    check(sha256(raw).hexdigest()==digest)
    data=json.loads(raw)
    check(set(data[field])==names)
    for filename,h in data[field].items():
        check(sha256((ROOT/filename).read_bytes()).hexdigest()==h)
    return data


def score(rows,prior):
    def avg(values):
        usable=[v for v in values if v is not None]
        return round(mean(usable),7) if usable else None
    methods={}
    for label in MODES:
        m=[r['methods'][label] for r in rows]
        methods[label]=dict(**{k:sum(r[k] for r in m) for k in COLUMNS},
            answering=sum(r['answer']>0 for r in m),wrong=sum(r['answer']>r['correct'] for r in m),
            brier=avg(r['brier'] for r in m),conditional=avg(r['conditional'] for r in m),
            controls={k:[sum(r['controls'][k][j] for r in m) for j in (0,1)] for k in CONTROLS})
    return dict(n=len(rows),queries=512*len(rows),methods=methods,
                supported={k:sum(prior[r['id']]['tested'][k] for r in rows) for k in CONTROLS},
                evaluated=sum(r['methods']['full']['brier'] is not None for r in rows),
                conditional=sum(r['methods']['full']['conditional'] is not None for r in rows),
                frames=sum(r['frames'] for r in rows),clean=sum(r['clean'] for r in rows),
                admitted=sum(r['usable'] for r in rows),accepted=sum(r['accepted'] for r in rows))


def learning(path=None):
    data=load(path or RESULTS/'learning.json',DAY_SHA,'files',DAY_FILES)
    parent=json.loads((RESULTS/'allowance.json').read_bytes())['rows']
    rows,folds=data['rows'],data['folds']
    check(len(rows)==len(parent)==40 and data['draws']==512 and len(folds)==6)
    for day,fold in folds.items():
        train=[r for r in parent if r['block']!=day]
        check(fold['paths']==len(train) and fold['signals']==sum(r['nominal'] is not None for r in train))
        check(set(fold['params'])==set(MODES) and fold['params']['ridge'][1]>0)
        for k,m in fold['params'].items():
            check(len(m)==MODES[k]+1 and abs(m[0])<99 and all(0<=v<99 for v in m[1:]))
    for r,p in zip(rows,parent,strict=True):
        check(set(r)=={'block','id','frames','screen','methods','usable','clean','accepted'})
        check(all(r[k]==p[k] for k in ('block','id','frames','screen')) and r['block'] in folds)
        check(0<=r['clean']<=r['accepted']<=r['frames'])
        check(r['usable']==(r['frames']>=24 and 10*r['clean']>=9*r['frames']))
        check(set(r['methods'])==set(MODES))
        for label,s in r['methods'].items():
            check(set(s)=={*COLUMNS,'brier','conditional','controls'})
            check(0<=s['correct']<=s['joint']<=s['first']<=512)
            check(s['correct']<=s['answer']<=p['tested']['main'] and 0<=s['wrong_high']<=s['high']<=s['answer'])
            check(s['high']-s['wrong_high']<=s['correct'] and s['wrong_high']<=s['answer']-s['correct'])
            check(set(s['controls'])==set(CONTROLS))
            for k,(answers,high) in s['controls'].items():
                check(0<=high<=answers<=p['tested'][k] and (r['screen'] or not answers))
            check(r['screen'] or not s['answer'])
            for key,possible in [('brier',True),('conditional',p['tested']['omitted']>0)]:
                check((s[key] is not None)==(possible and p['nominal'] is not None))
                if s[key] is not None:check(0<=s[key]<=1)
            if label=='ridge':
                a=p['rank']['rms']
                check(s['first']==a['first'] and s['joint']==(s['first'] if
                    a['seconds'] is not None and a['seconds']<=2 else 0))
            if label=='support':check(s['first']==p['coverage']['first'])
    lookup={p['id']:p for p in parent}
    return dict(total=score(rows,lookup),days={d:score([r for r in rows if r['block']==d],lookup) for d in folds},
                coefficients={d:folds[d]['params']['full'] for d in folds})


def within(budget,level):
    return budget is not None and budget<=level


def check_arm(arm,truth):
    if not arm['screen']:
        check(arm=={'screen':False})
        return
    fields={'screen','min','place','clock','levels'}
    if truth:fields.update(('original','center'))
    check(set(arm)==fields)
    for k in fields-{'screen','levels'}:
        v=arm[k]
        check(v is None or type(v) is int and 0<=v<=(10000 if k=='original' else 500))
        if k!='original' and v is not None:check(within(arm['min'],v))
    prev=[0]*5
    for b,counts in zip(LEVELS,arm['levels'],strict=True):
        check(all(type(a) is int and a>=p for a,p in zip(counts,prev,strict=True)))
        count,cells,times,d2,span=counts
        check(max(cells,times)<=count<=cells*times and cells<=4096 and times<=61)
        check(times-1<=span<=60 and (times>1)==(span>0))
        check((cells>1)==(d2>0) and d2<=2*63**2)
        check(bool(count)==within(arm['min'],b) and (span>4)==within(arm['clock'],b))
        check((d2*312.5**2>500**2)==within(arm['place'],b))
        prev=counts


def grid_stats(rows):
    base={'n':len(rows)}
    for k in ARMS:
        tested=[r for r in rows if r[k]['screen']]
        results=[]
        for i,b in enumerate(LEVELS):
            ok=[r for r in tested if r[k]['levels'][i][0]]
            tight=[r for r in ok if r[k]['levels'][i][3]*312.5**2<=500**2 and r[k]['levels'][i][4]<=4]
            facts=dict(any=len(ok),narrow=len(tight),seeds=[r['seed'] for r in tight])
            if k in ('first','both','drift'):
                truth=lambda r:within(r[k]['original'],b)
                cell=lambda r:within(r[k]['center'],b)
                facts.update(original=sum(map(truth,tested)),center=sum(map(cell,tested)),
                    lost=sum(truth(r) and not cell(r) for r in tested),
                    gained=sum(cell(r) and not truth(r) for r in tested),
                    narrow_misses=sum(not cell(r) for r in tight))
            results.append(facts)
        base[k]=dict(screen=len(tested),levels=results)
    return base


def limits(path=None):
    data=load(path or RESULTS/'limits.json',GRID_SHA,'inputs',GRID_FILES)
    rows=data['rows']
    previous=json.loads((RESULTS/'pairing.json').read_bytes())['rows']
    check(data['levels']==LEVELS and len(rows)==len(previous)==24)
    for r,ref in zip(rows,previous,strict=True):
        check(set(r)=={'seed','donor',*ARMS} and r['seed']==ref['seed'] and r['donor']==ref['donor'])
        for k in ARMS:
            check_arm(r[k],k in ('first','both','drift'))
        for less,more in [('both','first'),('omitted','both'),('swapped','first'),('late','first')]:
            if not r[less]['screen']:continue
            check(r[more]['screen'])
            for a,b in zip(r[less]['levels'],r[more]['levels'],strict=True):
                check(all(x<=y for x,y in zip(a,b,strict=True)))
    return dict(levels=LEVELS,total=grid_stats(rows),earlier=grid_stats(rows[:12]),later=grid_stats(rows[12:]))


if __name__=='__main__':
    print(json.dumps(dict(learning=learning()['total'],limits=limits()['total']),indent=2))
