"""Source-equivalent pitch variation on fixed, published references only."""
import argparse
import json
import os
import subprocess
import numpy as np
from .audio import canonical_pcm, pcm, retarded
from .common import ROOT, RESULTS, require, read, canonical, filehash, offline, lock
from .event import contests, DRAWS, SEED
from .listening import CLOCK_SEED, N, center_pcm
from .passages import load

FILES=('docs/allowance-design.md','docs/waveform-sources.json','results/prediction.json',
       'sky/study/allowance.py','sky/study/audio.py','sky/study/event.py','sky/study/passages.py',
       'sky/study/listening.py','tools/allowance-trace.cjs','tools/engine.cjs','web/inference.js')
FRAMES=94
LEVELS=(2500,5000,10000,20000,50000)


def read_clips(cases):
    payload=bytearray()
    times=np.arange(FRAMES+480)/4+.375-60-12
    normal,late=[],[]
    for case in cases:
        raw,rate=pcm(case.wave)
        y=center_pcm(canonical_pcm(raw,rate))
        payload.extend(np.asarray(y,dtype='<f4').tobytes())
        track=case.track.copy()
        track[:,0]-=len(raw)/(2*rate)
        for collection,t in ((normal,times),(late,times+7200)):
            collection.append(retarded(track,t))
    env={key:os.environ[key] for key in ('PATH','TMPDIR','SYSTEMROOT') if key in os.environ}
    reply=subprocess.run(['node','tools/allowance-trace.cjs'],input=bytes(payload),env=env,
                         cwd=ROOT,stdout=subprocess.PIPE,check=True)
    signals=json.loads(reply.stdout)
    require(len(signals)==len(cases)==N,'incomplete signal set')
    return signals,np.asarray(normal),np.asarray(late)


def valid(x):
    return np.isfinite(x)&(x>.5)&(x<1.55)


def band(x):
    """Smallest symmetric fractional band about an unknown positive level."""
    top=x.max(axis=-1)
    bottom=x.min(axis=-1)
    return (top-bottom)/(top+bottom)


def overlap(x,y):
    """Minimum common allowance. Verify the constructive solution directly."""
    r=np.tanh(np.ptp(np.log(x/y),axis=-1)*.25)
    witness=np.sqrt(x*y)
    for profile in (x,y):
        require(np.allclose(r,band(witness/profile),rtol=1e-11,atol=1e-13),'overlap witness')
    return r


def ppm(value):
    return int(np.ceil(1e6*value)) if np.isfinite(value) else None


def clocks(profile,shifts):
    centre=profile[np.flatnonzero(shifts==0)[0]]
    other=profile[(np.abs(shifts)>=5)&valid(profile).all(axis=1)]
    if not valid(centre).all() or not len(other):return None
    out={'alternatives':len(other)}
    for duration,trim in ((8,31),(16,15),(24,0)):
        use=slice(trim,FRAMES-trim)
        out[str(duration)]=ppm(overlap(centre[use],other[:,use]).min())
    require(out['8']<=out['16']<=out['24'],'non-nested motion profiles')
    return out


def compare(profile,points):
    shape=profile.shape[:2]
    if len(points)<24:return np.full(shape,np.inf),np.full(shape,np.inf)
    idx,hz=np.asarray(points).T
    require(np.all(idx==np.floor(idx)) and np.all((idx>=0)&(idx<FRAMES)) and
            np.all(np.diff(idx)>0) and np.all(np.isfinite(hz)&(hz>0)),'bad ridge')
    d=profile[:,:,idx.astype(int)]
    support=valid(d).all(axis=-1)
    corrected=hz/np.where(support[...,None],d,1.)
    return (np.where(support,band(corrected),np.inf),
            np.where(support,np.std(np.log(corrected),axis=-1),np.inf))


def thresholds(nominal,days,eligible):
    """Nearest-rank 90th percentile on other signal days. Absent means abstain."""
    cuts=np.full(len(days),-1,dtype=int)
    for day in set(days):
        train=sorted(b for b,d,ok in zip(nominal,days,eligible,strict=True)
                     if b is not None and d!=day and ok)
        if train:cuts[np.asarray(days)==day]=train[(9*len(train)+9)//10-1]
    return cuts


def decisions(cost,limits,groups,nominal,eligible):
    """Each contest is indexed by the signal, including when it is a donor."""
    within=cost<=limits[:,None,None]/1e6
    options=groups&within.any(axis=-1)[None]
    paths=options.sum(axis=-1)
    winner=options.argmax(axis=-1)
    source=np.arange(len(cost))
    lo=within.argmax(axis=-1)[source,winner]
    hi=(60-within[...,::-1].argmax(axis=-1))[source,winner]
    take=(paths==1)&(hi-lo<=4)&eligible[None,:]
    midpoint=(lo+hi)//2
    witness=((lo+hi)%2==0)&within[source,winner,midpoint]
    return dict(answer=take,correct=take&(winner==source)&(np.abs(hi+lo-2*nominal)<=4),
                edge=take&((lo==0)|(hi==60)),unseen_midpoint=take&~witness,
                empty=paths==0,wide=(paths>1)|((paths==1)&(hi-lo>4)))


def winners(scores,groups,ties):
    # No additive perturbation. Unsupported ties still force a choice.
    best=np.where(groups,scores[None],np.inf).min(axis=-1,keepdims=True)
    return np.where(groups&(scores[None]==best),ties,np.inf).argmin(axis=-1)

def evaluate(signals,normal,late,prior):
    n=len(signals)
    ids=np.arange(n)
    days=[x['block'] for x in prior]
    eligible=np.array([q['screen'] for q in signals],dtype=bool)
    jitter=np.random.default_rng(CLOCK_SEED).integers(-30,31,n)
    cols=30-jitter
    grids={k:np.full((n,n,61),np.inf) for k in ('main','rms','reverse','late')}
    rows=[]
    timed=np.zeros((n,n,61),bool)
    for i,q in enumerate(signals):
        require(abs(jitter[i])==prior[i]['ordered']['initial'] and
                eligible[i]==prior[i]['ordered']['qualified'],'reference order')
        shifts=np.arange(-30,31)+jitter[i]
        index=(shifts+60)[:,None]*4+np.arange(FRAMES)
        p=normal[:,index]
        points=q['points']
        if points:
            timed[i]=np.isfinite(p[:,:,[t for t,_ in points]]).all(axis=-1)
        rev=[[FRAMES-1-t,hz] for t,hz in reversed(points)]
        grids['main'][i],grids['rms'][i]=compare(p,points)
        grids['reverse'][i]=compare(p,rev)[0]
        grids['late'][i]=compare(late[:,index],points)[0]
        right=grids['main'][i,i]
        true=right[cols[i]]
        other=right[np.abs(shifts)>=5].min()
        trim=None
        if np.isfinite(true):
            z=np.sort([f/p[i,cols[i],k] for k,f in points])
            trim=ppm(min(band(z[1:]),band(z[:-1])))
        rows.append(dict(id=prior[i]['id'],block=days[i],frames=len(points),screen=bool(eligible[i]),
                         nominal=ppm(true),trimmed=trim,shared=ppm(max(true,other)),
                         constructed=clocks(p[i],shifts),rank={},fits={}))
    cuts=thresholds([r['nominal'] for r in rows],days,eligible)
    groups,donors,_,ties=contests(n,DRAWS,SEED)
    require(np.all(np.sort(donors,axis=1)==ids),'duplicate donors')
    swapped=np.zeros_like(groups)
    swapped[np.arange(DRAWS)[:,None],donors]=groups
    require(not swapped[:,ids,ids].any(),'donor appears among competitors')
    choices={'main':groups,'reverse':groups,'late':groups,
             'omitted':groups&~np.eye(n,dtype=bool),'swapped':swapped}
    usable=np.isfinite(grids['main'])
    require(np.all(usable<=timed) and np.array_equal(usable,np.isfinite(grids['rms'])),'support mismatch')
    available=usable.any(axis=2)
    multiple=available[ids,ids][None]&((groups&available[None]).sum(axis=2)>=2)
    support_wins=winners(np.where(available,0.,np.inf),groups,ties)==ids
    for i,r in enumerate(rows):
        r['coverage']=dict(timed=int(timed[i].sum()),usable=int(usable[i].sum()),
                           paths=int(available[i].sum()),multiple=int(multiple[:,i].sum()),
                           first=int(support_wins[:,i].sum()),
                           multiple_first=int((support_wins[:,i]&multiple[:,i]).sum()))
    for key,grid in grids.items():
        cost=grid.min(axis=2)
        correct=winners(cost,groups,ties)==ids
        errors=np.abs(grid[ids,ids].argmin(axis=-1)-cols)
        for i,r in enumerate(rows):
            r['rank'][key]=dict(first=int(correct[:,i].sum()),
                                multiple_first=int((correct[:,i]&multiple[:,i]).sum()),
                                seconds=int(errors[i]) if np.isfinite(cost[i,i]) else None)
    for name,g in choices.items():
        valid_pair=np.isfinite(grids.get(name,grids['main'])).any(axis=-1)
        counts=(g&valid_pair[None]).any(axis=-1).sum(axis=0)
        for r,v in zip(rows,counts,strict=True):r.setdefault('tested',{})[name]=int(v)
    settings={str(k):np.full(n,k,dtype=int) for k in LEVELS}
    settings['learned']=cuts
    for name,limits in settings.items():
        for i,r in enumerate(rows):
            r['fits'][name]=dict(budget=int(limits[i]) if limits[i]>=0 else None,
                                 included=bool(r['nominal'] is not None and r['nominal']<=limits[i]))
        for mode,g in choices.items():
            flags=decisions(grids.get(mode,grids['main']),limits,g,cols,eligible)
            for i,r in enumerate(rows):
                out=r['fits'][name]
                if mode=='main':
                    out.update({k:int(v[:,i].sum()) for k,v in flags.items()})
                else:out[mode]=int(flags['answer'][:,i].sum())
    return rows


def run():
    prior=read(RESULTS/'prediction.json')['cohorts']['30']
    cases,audit=load()
    require(audit['distinct_pcm']==N and audit['points']==14349,'source checks')
    require([c.block for c in cases]==[r['block'] for r in prior],'case order')
    print('Rechecked forty fixed references and source digests.',flush=True)
    rows=evaluate(*read_clips(cases),prior)
    return dict(files={name:filehash(ROOT/name) for name in FILES},draws=DRAWS,rows=rows)


if __name__=='__main__':
    os.umask(0o077)
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--candidate',action='store_true',help='Save a new anonymous comparison in .local.')
    args=parser.parse_args()
    with offline():
        data=run()
        if args.candidate:
            print('Candidate saved',lock(ROOT/'.local/allowance-candidate.json',data))
        else:
            require(canonical(data)==canonical(read(RESULTS/'allowance.json')),'outcomes changed')
            print('Reproduced all forty recordings and all six allowance settings.')
