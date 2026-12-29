"""Test predicted spectral translations at the published references only.

Use the earlier held-out estimator and every prior support and donor mask.
Emit only a fixed anonymous study ledger. There is no arbitrary media input.
"""
import argparse
import os
import numpy as np

from .allowance import FRAMES,read_clips,compare
from .audio import pcm,canonical_pcm
from .common import ROOT,RESULTS,PRIVATE,canonical,filehash,lock,offline,read,require
from .event import contests,DRAWS,SEED
from .learning import fit,logits,predict,training
from .listening import N,CLOCK_SEED,center_pcm
from .passages import load
from .spectral_scale import comparison,Comparisons

FILES=('docs/spectrum-design.md','docs/waveform-sources.json','results/allowance.json',
       'results/learning.json','sky/study/allowance.py','sky/study/learning.py','sky/study/audio.py',
       'sky/study/event.py','sky/study/listening.py','sky/study/passages.py','sky/study/spectrum.py',
       'sky/study/spectral_scale.py','tools/allowance-trace.cjs','tools/engine.cjs','web/inference.js')
METHODS={'ridge':(0,),'forward':(1,),'direction':(2,),'combined':(0,2),
         'upper':(3,),'highband':(0,3),'positive':(0,2)}
KEYS=('first','joint','answer','correct','high','wrong_high')


def prepare(cases,prior):
    sounds,normal,late=read_clips(cases)
    jitter=np.random.default_rng(CLOCK_SEED).integers(-30,31,N)
    shifts=30-jitter
    blocks={k:np.full((N,N,61,4),np.nan) for k in ('main','reverse','late')}
    rows=[]
    for i,(case,s,old) in enumerate(zip(cases,sounds,prior,strict=True)):
        raw,rate=pcm(case.wave)
        y=center_pcm(canonical_pcm(raw,rate))
        points=s['points']
        require(old['block']==case.block and old['screen']==s['screen'] and
                old['frames']==len(points),'source order or detector changed')
        eligible=len(points)>=24
        below=eligible and all(hz<550 for _,hz in points)
        rows.append(dict(id=old['id'],block=case.block,screen=s['screen'],frames=len(points),
                         below=below,methods={}))
        if eligible:
            keep=np.array([j for j,hz in points])
            pitch=np.array([hz for j,hz in points])
            table=Comparisons.from_clip(y,keep)
        ix=(np.arange(-30,31)+jitter[i]+60)[:,None]*4
        for name,profiles in [('main',normal),('reverse',normal),('late',late)]:
            ref=points if name!='reverse' else [[93-j,f] for j,f in reversed(points)]
            _,rms=compare(profiles[:,ix+np.arange(FRAMES)],ref)
            if eligible:
                indices=ix+(FRAMES-1-keep if name=='reverse' else keep)
                blocks[name][i]=comparison(table,profiles[:,indices],pitch)
            check=blocks[name][i]
            valid=np.isfinite(rms)
            require(np.all(np.isfinite(check)==valid[...,None]),'spectral support changed')
            require(np.allclose(check[...,0][valid],np.log1p(rms[valid]/.005),rtol=1e-11,atol=1e-12),
                    'shift or ordering mismatch')
        mask=np.isfinite(blocks['main'][i,:,:,0])
        require(int(mask.sum())==old['coverage']['usable'] and
                mask[i,shifts[i]]==(old['nominal'] is not None),'baseline support changed')
        print('Compared frame pairs on',i+1,'of',N,'recordings',flush=True)
    return rows,blocks,shifts


def partitions():
    groups,donors,_,ties=contests(N,DRAWS,SEED)
    ids=np.arange(N)
    require(np.all(np.sort(donors,axis=1)==ids),'donors not a permutation')
    swapped=np.zeros_like(groups)
    swapped[np.arange(DRAWS)[:,None],donors]=groups
    require(not swapped[:,ids,ids].any() and np.all(swapped.sum(axis=2)==5),'invalid swaps')
    return dict(main=groups,swapped=swapped,omitted=groups&~np.eye(N,dtype=bool),
                late=groups,reverse=groups),ties


def evaluate(rows,blocks,shifts,prior,reference):
    """Fit only after slicing training records and paths on both axes."""
    days=np.array([r['block'] for r in rows])
    screen=np.array([r['screen'] for r in rows])
    groups,ties=partitions()
    folds={}
    baseline=None
    for name,cols in METHODS.items():
        coef=np.full((N,len(cols)+1),np.nan)
        for day in sorted(set(days)):
            ids=np.flatnonzero(days!=day)
            train=training(blocks['main'],ids,shifts,cols)
            params=fit(train,paired=name!='positive')
            coef[days==day]=params
            fold=folds.setdefault(str(day),dict(paths=len(ids),signals=len(train[2]),params={}))
            fold['params'][name]=[round(float(v),6) for v in params]
            require(all(fold[k]==reference['folds'][day][k] for k in ('paths','signals')),
                    'unexpected training fold')
            if name=='ridge':
                require(params[1]>0 and fold['params'][name]==reference['folds'][day]['params'][name],
                        'RMS training changed')
        require(np.isfinite(coef).all(),'unassigned holdout')
        scores={k:logits(b,coef,cols) for k,b in blocks.items()}
        estimates={k:predict(scores.get(k,scores['main']),g,ties,shifts,screen) for k,g in groups.items()}
        current=estimates['main']
        if baseline is None:baseline=current
        for i,(r,old) in enumerate(zip(rows,prior,strict=True)):
            def number(a):return int(a[:,i].sum())
            for k,e in estimates.items():
                require(number(e['supported'])==old['tested'][k],'control support differs')
            stats={k:number(current[k]) for k in KEYS}
            stats['controls']={k:[number(e['answer']),number(e['high'])]
                               for k,e in estimates.items() if k!='main'}
            stats['brier']=stats['conditional']=None
            if old['nominal'] is not None:
                loss=.5*(current['none'][:,i]**2+(1-estimates['omitted']['none'][:,i])**2)
                ok=estimates['omitted']['supported'][:,i]
                stats['brier']=round(float(np.mean(loss)),8)
                if ok.any():stats['conditional']=round(float(np.mean(loss[ok])),8)
            if name=='ridge':
                require(stats==reference['rows'][i]['methods']['ridge'],'published RMS row changed')
            stats.update(gained=number(current['joint']&~baseline['joint']),
                         lost=number(baseline['joint']&~current['joint']),
                         reversed_first=number(estimates['reverse']['first']),
                         reversed_joint=number(estimates['reverse']['joint']))
            require(stats['joint']==number(baseline['joint'])+stats['gained']-stats['lost'],
                    'unpaired joint comparison')
            r['methods'][name]=stats
        print('Scored all six held-out days with',name,flush=True)
    return dict(rows=rows,folds=folds,draws=DRAWS)


def run():
    source={p:filehash(ROOT/p) for p in FILES}
    cases,audit=load()
    require(audit['distinct_pcm']==N and audit['points']==14349,'source verification')
    prior=read(RESULTS/'allowance.json')['rows']
    reference=read(RESULTS/'learning.json')
    require(len(cases)==len(prior)==len(reference['rows'])==N,'incomplete recordings')
    data=evaluate(*prepare(cases,prior),prior,reference)
    require(source=={p:filehash(ROOT/p) for p in FILES},'design changed during calculation')
    return dict(files=source,**data)


if __name__=='__main__':
    os.umask(0o077)
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--candidate',action='store_true',help='Prepare a new anonymous file under .local')
    args=cli.parse_args()
    with offline():
        result=run()
        if args.candidate:
            print('Anonymous candidate',lock(PRIVATE/'spectrum-candidate.json',result))
        else:
            require(canonical(result)==canonical(read(RESULTS/'spectrum.json')),'spectrum replay differed')
            print('Reproduced seven models, all forty rows and four controls.')
