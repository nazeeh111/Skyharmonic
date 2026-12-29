"""Every clock and competing set for the 40 checksum-bound flyovers.

Keep all geometry at the published reference. No file or lookup arguments.
Only anonymous ranks and support counts can enter the public output.
"""
from __future__ import annotations
import argparse
import itertools
import math
import os

import numpy as np
from .common import ROOT,RESULTS,PRIVATE,canonical,filehash,lock,offline,read,require
from .allowance import FRAMES,compare,read_clips
from .audio import canonical_pcm,pcm
from .listening import CLOCK_SEED,N,center_pcm
from .spectral_scale import Comparisons
from .event import contests,DRAWS,SEED
from .passages import load

FILES=('docs/tournament-design.md','docs/waveform-sources.json','results/spectrum.json',
       'sky/study/allowance.py','sky/study/audio.py','sky/study/event.py','sky/study/listening.py',
       'sky/study/passages.py','sky/study/tournament.py','sky/study/spectral_scale.py',
       'tools/allowance-trace.cjs','tools/engine.cjs','web/inference.js')
METHODS=('support','pitch','forward','direction','peak','interval')
H=61
TRUTH=60


def measurements(profile,points,table,reverse=False):
    """Score 121 distinct shifts. An individual query may access only 61."""
    n=len(profile)
    result=np.full((3,n,121),-np.inf)
    if len(points)<24:return result
    idx,hz=np.array(points).T
    require(np.all(idx==idx.astype(int)) and np.all(np.diff(idx)>0) and idx.min()>=0
            and idx.max()<FRAMES and np.all(hz>0),'incorrect frame order')
    times=idx.astype(int)
    if reverse:times=FRAMES-1-times
    steps=4*np.arange(121)[:,None]
    d=profile[:,steps+times]
    good=(np.isfinite(d)&(d>.50)&(d<1.55)).all(axis=-1)
    if not good.any():return result
    # Repeat the earlier pitch and support check using the original code.
    track=points if not reverse else [[FRAMES-1-i,h] for i,h in reversed(points)]
    _,check=compare(profile[:,steps+np.arange(FRAMES)],track)
    require(np.array_equal(np.isfinite(check),good),'unequal support masks')
    ratios=d[good]
    rms=np.std(np.log(hz/ratios),axis=1)
    require(np.allclose(rms,check[good],atol=1e-12,rtol=1e-11),'RMS drift')
    raw=table.statistics(np.log2(ratios))
    result[:,good]=np.stack((-np.log1p(rms/.005),raw[:,0]/.02,raw[:,1]/.02))
    require(np.all(np.isfinite(result)==good[None]),'inconsistent masks')
    return result


def choose(scores):
    """Receive exactly one window, with no truth, absolute time or label."""
    require(scores.ndim==3 and scores.shape[0]==3 and scores.shape[2]==H,
            'one 61-clock query required')
    mask=np.isfinite(scores[0])
    require(np.all(np.isfinite(scores)==mask[None]) and not np.isnan(scores).any()
            and not np.isposinf(scores).any(),'changed support')
    pitch,forward,direction=scores
    peak=pitch+.5*(forward+direction)
    normal=float(peak.max())
    # Common shift cancels in comparisons. Unsupported centres stay excluded.
    mass=np.exp(peak-normal) if np.isfinite(normal) else np.zeros_like(peak)
    padded=np.pad(mass,((0,0),(2,2)))
    interval=sum(padded[:,j:j+H] for j in range(5))
    interval=np.where(mask,interval,-np.inf)
    choices=np.stack([pitch,forward,direction,peak,interval])
    shifts=np.argmax(choices,axis=2)
    values=np.max(choices,axis=2)
    coverage=mask.sum(axis=1)
    clock=np.argmin(np.where(mask,np.abs(np.arange(H)-30),1000),axis=1)
    return dict(zip(METHODS,[(coverage,clock),*zip(values,shifts,strict=True)],strict=True))


def order(value,tie):
    """Return the strict dominance matrix and never perturb a score."""
    return ((value[:,None]>value[None,:])|
            ((value[:,None]==value[None,:])&(tie[:,None]<tie[None,:])))


def agreements(wins,shifts,eligible,screen,actual,truth):
    """Return sufficient counts for two optional agreement rules.

    One row per eligible candidate without path identity. Output records
    tolerance needed, number of other rivals beaten, outcome when paired.
    """
    if not screen:return []
    same=wins['pitch']&wins['direction']&wins['interval']
    diff=np.maximum(np.abs(shifts['interval']-shifts['pitch']),
                    np.abs(shifts['interval']-shifts['direction']))
    signatures=[]
    for j in np.flatnonzero(eligible&(diff<=2)):
        # The true path can enter a false winner's rivals. Do not count it twice.
        dominates=int(same[j,actual])
        rivals=int(same[j].sum())-dominates
        kind=(3 if abs(int(shifts['interval'][j])-truth)<=2 else 2) if j==actual else dominates
        signatures.append([int(diff[j]),rivals,kind])
    return sorted(signatures)


def query(scores,ties,screen,actual,truth):
    """Evaluate only after the choices are fixed."""
    best=choose(scores)
    wins={k:order(v[0],ties) for k,v in best.items()}
    shifts={k:v[1] for k,v in best.items()}
    mask=np.isfinite(scores[0])
    supported=mask.any(axis=1)
    edges=np.abs(np.arange(H)-truth)<=2
    ranks=[]
    for m in METHODS:
        good=bool(supported[actual])
        hit=good and abs(int(shifts[m][actual])-truth)<=2
        ranks.append([int(wins[m][actual].sum()),int(hit)])
    return dict(r=ranks,shared=int((wins['pitch'][actual]&wins['interval'][actual]).sum()),
                pool=int(supported.sum()),own=int(supported[actual]),
                possible=int(mask[actual,edges].sum()),
                agree=agreements(wins,shifts,supported,screen,actual,truth))


def replay(prior,key,i,scores,groups,ties,actual):
    result=choose(scores)
    for name,k in [('pitch','ridge'),('forward','forward'),('direction','direction')]:
        values,offset=result[name]
        mask=groups[:,i,:]
        largest=np.where(mask,values,-np.inf).max(axis=1,keepdims=True)
        selected=np.argmin(np.where(mask&(values==largest),ties[:,i,:],np.inf),axis=1)
        hit=int(np.sum(selected==i))
        joint=hit if np.isfinite(values[i]) and abs(int(offset[i])-actual)<=2 else 0
        old=prior['methods'][k]
        lead='reversed_' if key=='reverse' else ''
        require(hit==old[lead+'first'] and joint==old[lead+'joint'],'published contests changed')


def direct_slice(scores,ties,screen,actual,truth,row):
    """Brute force all 82,251 groups in one independently counted slice."""
    opponents=[x for x in range(N) if x!=actual]
    group=np.asarray(list(itertools.combinations(opponents,4)))
    group=np.column_stack((np.full(len(group),actual),group))
    choices=choose(scores)
    leaders={}
    for k,(values,offsets) in choices.items():
        cols=values[group]
        col=np.where(cols==cols.max(axis=1,keepdims=True),ties[group],np.inf).argmin(axis=1)
        f=group[np.arange(len(group)),col]
        leaders[k]=f
        require(int((f==actual).sum())==math.comb(row['r'][METHODS.index(k)][0],4),
                'direct rank enumeration')
    shared=(leaders['pitch']==actual)&(leaders['interval']==actual)
    require(int(shared.sum())==math.comb(row['shared'],4),'incorrect joint intersection')
    name=leaders['interval']
    candidate=choices['interval'][1][name]
    for tol in (0,2):
        agree=screen&np.isfinite(choices['interval'][0][name])
        for key in ('pitch','direction'):
            agree&=(leaders[key]==name)&(np.abs(candidate-choices[key][1][name])<=tol)
        total=joint=0
        for d,w,kind in row['agree']:
            if d>tol:continue
            if kind>=2:total+=math.comb(w,4)
            if kind==3:joint+=math.comb(w,4)
            if kind==1:total+=math.comb(w,3)
        require(agree.sum()==total and (agree&(name==actual)&(np.abs(candidate-truth)<=2)).sum()==joint,
                'direct agreement enumeration')


def run():
    files={name:filehash(ROOT/name) for name in FILES}
    archive,audit=load()
    require(audit['distinct_pcm']==N==40 and audit['points']==14349,'source checks')
    prior=read(RESULTS/'spectrum.json')['rows']
    sounds,normal,late=read_clips(archive)
    groups,_,_,old_ties=contests(N,DRAWS,SEED)
    jitter=np.random.default_rng(CLOCK_SEED).integers(-30,31,N)
    rng=np.random.default_rng(20261229)
    rows=[]
    for i,(case,s,old) in enumerate(zip(archive,sounds,prior,strict=True)):
        tie=rng.permutation(N)
        pts=s['points']
        require(len(pts)==old['frames'] and old['block']==case.block and s['screen']==old['screen'],
                'source or screen changed')
        table=None
        if len(pts)>=24:
            raw,rate=pcm(case.wave)
            y=center_pcm(canonical_pcm(raw,rate))
            table=Comparisons.from_clip(y,np.asarray([j for j,hz in pts]))
        record={k:old[k] for k in ('id','block','screen','frames')}
        for k,profile in [('main',normal),('reverse',normal),('late',late)]:
            scores=measurements(profile,pts,table,k=='reverse')
            start=int(jitter[i])+30
            if k!='late':replay(old,k,i,scores[:,:,start:start+H],groups,old_ties,TRUTH-start)
            data=[]
            for j in range(H):
                window=scores[:,:,j:j+H]
                q=query(window,tie,s['screen'],i,TRUTH-j)
                if k=='main' and i==0 and j==30:
                    direct_slice(window,tie,s['screen'],i,TRUTH-j,q)
                data.append(q)
            record[k]=data
        rows.append(record)
        print('Completed all perturbations for',i+1,'of',N,flush=True)
    require(files=={name:filehash(ROOT/name) for name in FILES},'source drift')
    return dict(files=files,rows=rows)


if __name__=='__main__':
    os.umask(0o077)
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--candidate',action='store_true',help='Store a new local anonymous rank table.')
    candidate=cli.parse_args().candidate
    with offline():
        result=run()
        if candidate:
            print('Candidate digest',lock(PRIVATE/'tournament-candidate.json',result))
        else:
            require(canonical(result)==canonical(read(RESULTS/'tournament.json')),'all-clock outcomes changed')
            print('Reproduced all 40 recordings and all 61 perturbations including controls.')
