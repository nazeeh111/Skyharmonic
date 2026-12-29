"""Day-blocked, open-set flight and clock comparisons at fixed references.

Training never receives a held-out path or signal. No coordinates or
timestamps enter the classifier, and no fitted classifier enters the app.
"""
import argparse
import json
import os
import subprocess

import numpy as np
from scipy.optimize import minimize

from .allowance import FRAMES,valid,band,winners
from .audio import canonical_pcm,pcm,retarded
from .common import ROOT,RESULTS,require,read,canonical,filehash,offline,lock
from .event import contests,DRAWS,SEED
from .listening import CLOCK_SEED,N,center_pcm
from .passages import load

FILES=('docs/learning-design.md','docs/waveform-sources.json','results/allowance.json',
       'sky/study/allowance.py','sky/study/learning.py','sky/study/audio.py','sky/study/event.py',
       'sky/study/listening.py','sky/study/passages.py','tools/phase-trace.cjs',
       'tools/engine.cjs','web/inference.js','web/phase.js')
METHODS={'ridge':(0,),'phase':(1,),'shape':(0,1,2,3),'full':(0,1,2,3,4,5),
         'support':(),'positive':(0,1,2,3,4,5)}
SCALES=np.array([.005,.005,.005,.01,.2,.2])
H=61


def distance(track,times,factors):
    """Slant range at emission, using bisection on the reference segment."""
    out=np.full_like(times,np.nan,dtype=float)
    support=np.isfinite(factors)
    if not support.any():return out
    times=times[support]
    t=track[:,0]
    xyz=track[:,1:]
    arrival=t+np.linalg.norm(xyz,axis=1)/340
    ix=np.searchsorted(arrival,times,side='right').clip(1,len(t)-1)
    start=t[ix-1]
    dt=t[ix]-start
    require(np.all((dt>0)&(dt<=40)),'unsupported slant range')
    origin,delta=xyz[ix-1],xyz[ix]-xyz[ix-1]
    lo=np.zeros_like(times)
    hi=np.ones_like(times)
    for _ in range(36):
        mid=(lo+hi)*.5
        r=np.linalg.norm(origin+mid[:,None]*delta,axis=1)
        earlier=start+mid*dt+r/340<times
        lo=np.where(earlier,mid,lo)
        hi=np.where(earlier,hi,mid)
    require(np.max(np.abs(start+mid*dt+r/340-times))<.002 and np.all(r>0),'invalid range root')
    out[support]=r
    return out


def features(cases):
    payload=bytearray()
    t=np.arange(FRAMES+480)/4+.375-60-12
    now,later=[],[]
    for case in cases:
        raw,rate=pcm(case.wave)
        y=center_pcm(canonical_pcm(raw,rate))
        payload.extend(np.asarray(y,dtype='<f4').tobytes())
        track=case.track.copy()
        track[:,0]-=len(raw)/(2*rate)
        for collection,times in ((now,t),(later,t+7200)):
            d=retarded(track,times)
            collection.append([d,distance(track,times,d)])
    env={k:os.environ[k] for k in ('PATH','TMPDIR','SYSTEMROOT') if k in os.environ}
    reply=subprocess.run(['node','tools/phase-trace.cjs'],input=bytes(payload),cwd=ROOT,env=env,
                         stdout=subprocess.PIPE,check=True)
    sounds=json.loads(reply.stdout)
    require(len(sounds)==len(cases)==N,'incomplete phase input')
    return sounds,np.asarray(now),np.asarray(later)


def losses(profiles,indices,points,reverse=False):
    """Return paths × clock offsets × features. Every column has identical support."""
    n=len(profiles)
    if len(points)<24:return np.full((n,H,len(SCALES)),np.nan)
    index,hz,phase,level,tone=np.asarray(points).T
    require(np.all(np.isfinite(points)) and np.all(index==np.floor(index)) and
            np.all(np.diff(index)>0) and index.min()>=0 and index.max()<FRAMES and
            np.all((hz>0)&(phase>0)&(level>=0)&(tone>=0)),'invalid audio measurements')
    if reverse:
        index=FRAMES-1-index
    ix=indices[:,index.astype(int)]
    d=profiles[:,0][:,ix]
    r=profiles[:,1][:,ix]
    use=valid(d).all(axis=2)
    require(np.all(np.isfinite(r[use])),'missing range on supported path')
    d=np.where(use[...,None],d,1.)
    r=np.where(use[...,None],r,1.)
    corrected=hz/d
    logpitch=np.log(corrected)
    def spread(samples):return np.std(samples,axis=-1)
    def amp(v):return spread(np.log(np.maximum(v,1e-12)*r))
    values=np.stack([spread(logpitch),spread(np.log(phase/d)),
                     np.mean(np.abs(logpitch-np.median(logpitch,axis=-1,keepdims=True)),axis=-1),
                     band(corrected),amp(level),amp(tone)],axis=-1)
    require(values.shape==(n,H,len(SCALES)) and np.isfinite(values).all(),'invalid features')
    require(np.array_equal(use,valid(profiles[:,0][:,ix]).all(axis=-1)),'changed support')
    return np.where(use[...,None],np.log1p(values/SCALES),np.nan)


def training(grid,ids,cols,features):
    """Slice both axes before looking for nominal support or evaluating any loss."""
    ids=np.asarray(ids)
    all_features=grid[ids][:,ids]
    valid=np.isfinite(all_features[...,0])
    require(np.all(np.isfinite(all_features)==valid[...,None]),'different feature masks')
    x=all_features[...,list(features)]
    c=cols[ids]
    diag=(np.arange(len(ids)),np.arange(len(ids)),c)
    keep=valid[diag]
    target=x[diag][keep]
    own=np.flatnonzero(keep)
    require(len(target)>0 and len(ids)>1,'insufficient training examples')
    values=x[keep]
    valid=valid[keep]
    return np.where(valid[...,None],values,0.),valid,target,own


def objective(params,x,mask,target,own,paired=True):
    """Paired log loss with a unit-weight no-match state and exact gradient."""
    n,p,h,d=x.shape
    b=params[0]
    weights=params[1:]
    linear=b-np.einsum('ijkd,d->ijk',x,weights)
    # With nonnegative losses and weights, the maximum log weight is
    # at most the bias. Apply the same scaling to the no-match weight.
    offset=max(b,0.)
    mass=np.where(mask,np.exp(linear-offset),0.)
    masked=mass.copy()
    masked[np.arange(n),own]=0
    full,negative=mass/(p*h),masked/((p-1)*h)
    z=full.sum(axis=(1,2))+np.exp(-offset)
    zn=negative.sum(axis=(1,2))+np.exp(-offset)
    proba=full/z[:,None,None]
    terms=np.log(z)+offset-b+target@weights+np.log(p*h)
    if paired:
        proba+=negative/zn[:,None,None]
        terms+=np.log(zn)+offset
    factor=1/(1+int(paired))
    loss=factor*np.mean(terms)
    score=np.einsum('ijk,ijkd->d',proba,x)
    grad=factor*np.concatenate(([proba.sum()-n],target.sum(axis=0)-score))/n
    return loss+.005*params@params,grad+.01*params


def fit(training_data,paired=True):
    n=training_data[0].shape[-1]
    result=minimize(objective,np.zeros(n+1),args=(*training_data,paired),method='L-BFGS-B',jac=True,
                    bounds=[(-100,100)]+[(0,100)]*n,options={'ftol':1e-13,'gtol':1e-9,'maxiter':500})
    require(result.success and np.all(np.abs(result.x)<99),'classifier did not converge')
    projected=result.jac.copy()
    projected[1:]=np.where(result.x[1:]==0,np.minimum(projected[1:],0),projected[1:])
    require(np.max(np.abs(projected))<1e-5,'classifier stationarity')
    return result.x


def logits(grid,coeff,columns):
    use=grid[...,list(columns)]
    logwt=coeff[:,0,None,None]-np.einsum('ijkl,il->ijk',use,coeff[:,1:])
    return np.where(np.isfinite(grid[...,0]),logwt,-np.inf)


def predict(logwt,groups,ties,columns,screen):
    """Compare the most likely individual pair with the normalized +/−2 s mass."""
    w=np.exp(logwt)
    ids=np.arange(len(w))
    number=groups.sum(axis=2)*H
    norm=number+(groups*w.sum(axis=2)).sum(axis=2)
    best=logwt.argmax(axis=2)
    paths=winners(-logwt.max(axis=2),groups,ties)
    window=((np.abs(np.arange(H)-best[...,None])<=2)*w).sum(axis=2)
    confidence=window[ids,paths]/norm
    none=number/norm
    first=paths==ids
    supported=np.isfinite(logwt.max(axis=2)[ids,paths])
    joint=first&supported&(np.abs(best[ids,paths]-columns)<=2)
    answer=(confidence>.5)&screen
    high=(confidence>.9)&screen
    require(not (answer&~supported).any() and np.all(confidence+none<1+1e-10),'invalid decision')
    return dict(supported=supported,first=first,joint=joint,answer=answer,correct=joint&answer,
                high=high,wrong_high=high&~joint,none=none,confidence=confidence)


def evaluate(sounds,now,later,prior):
    n=len(sounds)
    ids=np.arange(n)
    days=np.array([r['block'] for r in prior])
    screen=np.array([s['screen'] for s in sounds],dtype=bool)
    jitter=np.random.default_rng(CLOCK_SEED).integers(-30,31,n)
    cols=30-jitter
    matrices={k:[] for k in ('main','late','reverse')}
    rows=[]
    for i,q in enumerate(sounds):
        indices=(np.arange(-30,31)+jitter[i]+60)[:,None]*4+np.arange(FRAMES)
        old=prior[i]
        pts=q['points']
        require(len(pts)==old['frames'] and q['screen']==old['screen'],'detector drift')
        for key,profile in [('main',now),('reverse',now),('late',later)]:
            matrices[key].append(losses(profile,indices,pts,reverse=key=='reverse'))
        row=matrices['main'][-1]
        require(np.isfinite(row[...,0]).sum()==old['coverage']['usable'],'support changed')
        require(bool(np.isfinite(row[i,cols[i],0]))==(old['nominal'] is not None),'nominal support')
        rows.append(dict(id=old['id'],block=old['block'],frames=old['frames'],screen=q['screen'],
                         clean=q['clean'],usable=q['usable'],accepted=q['accepted'],methods={}))
    matrices={k:np.asarray(v) for k,v in matrices.items()}
    groups,donors,_,ties=contests(n,DRAWS,SEED)
    require(np.all(np.sort(donors,axis=1)==ids),'donor duplication')
    swapped=np.zeros_like(groups)
    swapped[np.arange(DRAWS)[:,None],donors]=groups
    require(not swapped[:,ids,ids].any(),'donor track leaked')
    contests_by_mode=dict(main=groups,swapped=swapped,omitted=groups&~np.eye(n,dtype=bool),
                          late=groups,reverse=groups)
    folds={}
    for method,features_used in METHODS.items():
        coeff=np.empty((n,len(features_used)+1))
        for day in sorted(set(days.tolist())):
            train=ids[days!=day]
            data=training(matrices['main'],train,cols,features_used)
            fit_params=fit(data,paired=method!='positive')
            if method=='ridge':require(fit_params[1]>0,'RMS ranking lost strict order')
            coeff[days==day]=fit_params
            folds.setdefault(day,dict(paths=len(train),signals=len(data[2]),params={}))
            folds[day]['params'][method]=[round(float(p),6) for p in fit_params]
        print('Fit all withheld days for',method,flush=True)
        scores={k:logits(m,coeff,features_used) for k,m in matrices.items()}
        guesses={k:predict(scores.get(k,scores['main']),g,ties,cols,screen)
                 for k,g in contests_by_mode.items()}
        main=guesses['main']
        for i,(r,old) in enumerate(zip(rows,prior,strict=True)):
            def count(a):return int(a[:,i].sum())
            for k,g in guesses.items():
                require(count(g['supported'])==old['tested'][k],'control support changed')
            out={k:count(main[k]) for k in ('first','joint','answer','correct','high','wrong_high')}
            if method=='ridge':
                baseline=old['rank']['rms']
                correct_clock=baseline['seconds'] is not None and baseline['seconds']<=2
                require(out['first']==baseline['first'] and
                        out['joint']==(baseline['first'] if correct_clock else 0),'RMS ranks changed')
            out['controls']={k:[count(g['answer']),count(g['high'])]
                             for k,g in guesses.items() if k!='main'}
            out['brier']=out['conditional']=None
            if old['nominal'] is not None:
                score=.5*(main['none'][:,i]**2+(1-guesses['omitted']['none'][:,i])**2)
                out['brier']=round(float(np.mean(score)),8)
                has_rival=guesses['omitted']['supported'][:,i]
                if has_rival.any():out['conditional']=round(float(np.mean(score[has_rival])),8)
            r['methods'][method]=out
    return dict(rows=rows,folds=folds,draws=DRAWS)


def run():
    prior=read(RESULTS/'allowance.json')['rows']
    cases,audit=load()
    require(audit['distinct_pcm']==N and audit['points']==14349,'source checks')
    require([c.block for c in cases]==[r['block'] for r in prior],'case order')
    print('Rechecked forty fixed references and source digests.',flush=True)
    result=evaluate(*features(cases),prior)
    return dict(files={name:filehash(ROOT/name) for name in FILES},**result)


if __name__=='__main__':
    os.umask(0o077)
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--candidate',action='store_true',help='Write a new anonymous study under .local.')
    args=cli.parse_args()
    with offline():
        data=run()
        if args.candidate:
            print('Candidate saved',lock(ROOT/'.local/learning-candidate.json',data))
        else:
            require(canonical(data)==canonical(read(RESULTS/'learning.json')),'learning outcomes changed')
            print('Reproduced six held-out days, four models, two additional baselines and all controls.')
