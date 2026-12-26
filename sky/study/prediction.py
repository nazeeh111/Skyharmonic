"""Masked waveform checks at verified, known references. No site search."""
from __future__ import annotations
import argparse
import json
import os
import subprocess
import numpy as np
from .audio import pcm, canonical_pcm, retarded
from .common import ROOT, RESULTS, require, read, canonical, filehash, offline, lock
from .event import contests, DRAWS, SEED
from .listening import CLOCK_SEED, N, NO_SCORE, center_pcm, boundaries, verdict
from .passages import load

FILES=('docs/prediction-design.md','docs/clock-design.md','tools/clock_fit.cjs','docs/waveform-sources.json','results/waveforms.json',
       'web/inference.js','web/forecast.js','web/transport.js','tools/prediction.cjs',
       'tools/engine.cjs','sky/study/prediction.py','sky/study/audio.py',
       'sky/study/listening.py','sky/study/event.py','sky/study/passages.py')
KEYS=('outside','middle','pooled','strongest','reversed','late')


def features(cases):
    # Send only mono samples and relative motion factors through an anonymous
    # local pipe. A separate time grid covers real reports in the late control.
    jitter=np.random.default_rng(CLOCK_SEED).integers(-30,31,N)
    time=np.arange(4*(120+24)-2)/4+.375-60-12
    buffer=bytearray()
    for row,delta in zip(cases,jitter,strict=True):
        raw,hz=pcm(row.wave)
        y=center_pcm(canonical_pcm(raw,hz))
        track=row.track.copy()
        track[:,0]-=len(raw)/(2*hz)
        for arr in (y,retarded(track,time),retarded(track,time+7200),[delta]):
            buffer.extend(np.asarray(arr,dtype='<f4').tobytes())
    env={k:os.environ[k] for k in ('PATH','TMPDIR','SYSTEMROOT') if k in os.environ}
    out=subprocess.run(['node','tools/prediction.cjs'],input=bytes(buffer),cwd=ROOT,
                       env=env,stdout=subprocess.PIPE,check=True)
    return json.loads(out.stdout)


def compare_orders(replies,days,groups,donors,ties):
    a=np.array([row['order'] for row in replies])
    require(a.shape==(N,N,4) and np.isfinite(a).all(),'invalid ordered comparison')
    n=len(replies)
    score,reverse,late,errors=(a[:,:,j] for j in range(4))
    require(np.all((score>NO_SCORE)==(errors>=0)),'missing reference error')
    mask=np.eye(n,dtype=bool)
    indices=np.arange(n)
    good=np.array([row['qualified'] for row in replies])
    cut=boundaries(score,days)
    cut[~good]=np.inf
    def hits(s):
        return np.argmin(np.where(groups,-s[None,:,:]+ties,np.inf),axis=2)==indices
    primary=np.where(groups,score,-np.inf)
    omission=np.where(groups&~mask,score,-np.inf)
    swapped=np.where(groups,score[donors],-np.inf)
    after=np.where(groups,late,-np.inf)
    reversed_audio=np.where(groups,reverse,-np.inf)
    def support(m):
        return (m>NO_SCORE).any(axis=2)
    def attribute(x):
        out=np.zeros_like(x)
        out[np.arange(DRAWS)[:,None],donors]=x
        return out
    accepted=verdict(primary,cut)
    wins=hits(score)
    flags=dict(hits=wins,reversed_hits=hits(reverse),answered=accepted,
               correct=accepted&(np.argmax(primary,axis=2)==indices),
               omitted=verdict(omission,cut),swapped=attribute(verdict(swapped,cut[donors])),
               late=verdict(after,cut),reversed_answers=verdict(reversed_audio,cut),
               supported=support(primary),omitted_supported=support(omission),
               swapped_supported=attribute(support(swapped)),late_supported=support(after))
    summaries=[]
    for i,row in enumerate(replies):
        err=int(errors[i,i])
        rec={k:int(v[:,i].sum()) for k,v in flags.items()}
        rec.update(qualified=row['qualified'],initial=row['initial'],
                   error=err if err>=0 else None,joint2=rec['hits'] if 0<=err<=2 else 0,
                   joint5=rec['hits'] if 0<=err<=5 else 0)
        summaries.append(rec)
    return summaries


def evaluate(replies,prior):
    n=len(prior)
    require(len(replies)==n==N,'full cohort required')
    matrix=np.array([row['scores'] for row in replies])
    require(matrix.shape==(n,n,len(KEYS)) and np.isfinite(matrix).all() and
            ((matrix==NO_SCORE)|((matrix>=0)&(matrix<=1+1e-8))).all(),'invalid test scores')
    groups,donors,_,ties=contests(n,DRAWS,SEED)
    truth=np.arange(n)
    wins={}
    for k,m in enumerate(KEYS):
        if m=='late':continue
        winner=np.argmin(np.where(groups,-matrix[None,:,:,k]+ties,np.inf),axis=2)
        wins[m]=winner==truth
    scores=matrix[:,:,KEYS.index('pooled')]
    require(np.all((scores>NO_SCORE)==(matrix[:,:,0]>NO_SCORE)),'coverage differs')
    days=[row['block'] for row in prior]
    ordered=compare_orders(replies,days,groups,donors,ties)
    cutoff=boundaries(scores,days)
    keep=np.where(groups,scores,-np.inf)
    dropped=np.where(groups&~np.eye(n,dtype=bool),scores,-np.inf)
    swapped=np.where(groups,scores[donors],-np.inf)
    adjusted=np.zeros_like(donors,dtype=bool)
    moved=np.zeros_like(donors,dtype=bool)
    back=np.arange(DRAWS)[:,None],donors
    adjusted[back]=verdict(swapped,cutoff[donors])
    moved[back]=(swapped>NO_SCORE).any(axis=-1)
    late=np.where(groups,matrix[:,:,KEYS.index('late')],-np.inf)
    reject=np.where(groups,matrix[:,:,KEYS.index('reversed')],-np.inf)
    answered=verdict(keep,cutoff)
    flags=dict(answered=answered,correct=answered&(np.argmax(keep,axis=2)==truth),
               omitted=verdict(dropped,cutoff),swapped=adjusted,late=verdict(late,cutoff),
               reversed_answers=verdict(reject,cutoff),supported=(keep>NO_SCORE).any(axis=2),
               omitted_supported=(dropped>NO_SCORE).any(axis=2),swapped_supported=moved,
               late_supported=(late>NO_SCORE).any(axis=2))
    rows=[]
    for i,base in enumerate(prior):
        count=lambda a:int(a[:,i].sum())
        hits={k:base['hits'][k] for k in ('clock','peak','spectrum')}
        hits.update({k:count(a) for k,a in wins.items()})
        rows.append(dict(id=base['id'],block=base['block'],queries=DRAWS,hits=hits,
                         diagnostic=replies[i]['diagnostic'],ordered=ordered[i],**{k:count(a) for k,a in flags.items()}))
    return rows


def run():
    prior=read(RESULTS/'waveforms.json')['raw']
    require((prior['clock_seed'],prior['seed'],prior['draws'])==(CLOCK_SEED,SEED,DRAWS),'unexpected draws')
    cases,audit=load()
    require(audit['distinct_pcm']==N and audit['points']==14349,'unverified input')
    require([c.block for c in cases]==[r['block'] for r in prior['rows']],'source order')
    print('Rechecked all fixed signals, tracks and timing references.',flush=True)
    replies=features(cases)
    return {'files':{p:filehash(ROOT/p) for p in FILES},
            'cohorts':{str(slack):evaluate(replies[str(slack)],prior['cohorts'][str(slack)]['rows'])
                       for slack in (0,30)}}


if __name__=='__main__':
    os.umask(0o077)
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--candidate',action='store_true',help='Create a new anonymous review file in .local. Never overwrite a ledger.')
    args=cli.parse_args()
    with offline():
        result=run()
        if args.candidate:
            print('Review .local/prediction-candidate.json',lock(ROOT/'.local/prediction-candidate.json',result))
        else:
            require(canonical(result)==canonical(read(RESULTS/'prediction.json')),'replay differs')
            print('Both clock settings and all 80 rows reproduced.')
