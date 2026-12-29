"""A retrospective ceiling and prospective choices on the sealed virtual day.

This module accepts only the fixed public-traffic experiment. A scheduler
gets forecast packets and an inspection callback, never listener truth,
future positions, case labels or the results of an uncharged inspection.
"""
import argparse
from dataclasses import replace
import heapq
from itertools import combinations
import math
import os
import time

import numpy as np
from scipy.special import ndtri

from . import background, replay
from .common import (PRIVATE,RESULTS,ROOT,canonical,digest,filehash,lock,offline,
                     read,require)
from .estimator import Belief,Forecast,X,Y,availability_audit,cell,region,terms
from .pathak import read_cases
from .score import compare,rank_curve

STREAM='cba1de48b2614173470ffc5db0da3aee40cb1b80e90cf5f528a3156e45f7df56'
POLICIES=(*replay.POLICIES,'reach','distance','separate','defer')
GEOMETRIES=('forecast','updated')
DELAYS=(6,0,30)
CONTROLS=('primary','swap','wrong','missing')
FILES=('docs/choice-design.md','docs/background-design.md','sky/study/choice.py',
       'sky/study/common.py','sky/study/background.py','sky/study/estimator.py',
       'sky/study/field.py','sky/study/replay.py','sky/study/pathak.py','sky/study/score.py',
       'results/background-trials.json')
PAIRS=256
QUANTILES=np.random.default_rng(44781).random((2,2,PAIRS))
TIMES=np.linspace(-60,60,41)


def candidates(belief):
    index=np.searchsorted(np.cumsum(belief.w),QUANTILES[0]).clip(0,len(X)-1)
    shift=(60*QUANTILES[1]-30 if not belief.used else np.clip(
        belief.delta[index]+ndtri(QUANTILES[1])*belief.sigma_clock,-30,30))
    return X[index],Y[index],shift


def separation(f,hypotheses):
    """Four counts. No observations from this flight enter its score."""
    x,y,shift=hypotheses
    t,r=terms(f,x,y)
    observed=t+r/340.
    ok=(r<=7000)&(observed>=f.commit)&(observed<=f.complete)
    ok&=(observed+shift>=f.commit)&(observed+shift<=f.complete)
    both=ok[0]&ok[1]
    apart=both&(np.hypot(x[0]-x[1],y[0]-y[1])>500)
    if not np.any(apart):return int(ok.sum()),int(both.sum()),0,0
    beta=f.speed/340.
    k=1-beta**2
    # Same clock samples under both explanations. Correct their offsets.
    z=TIMES+f.tc-(t+shift)[:,apart,None]
    d=(1-beta*z/np.sqrt(z*z+k*(r[:,apart,None]/f.speed)**2))/k
    required=np.tanh(.25*np.ptp(np.log(d[0]/d[1]),axis=1))
    return int(ok.sum()),int(both.sum()),int(apart.sum()),int(np.sum(required>.02))


def plan(policy,options,reserved,belief,expiring):
    if policy in replay.POLICIES:
        return replay.select(policy,options,reserved,belief),None
    require(policy in POLICIES,'unknown rule')
    hypotheses=candidates(belief)
    counts={f.tag:separation(f,hypotheses) for f in options}
    def value(f):
        single,both,apart,matched=counts[f.tag]
        extra={'reach':0,'distance':apart,'separate':matched,'defer':matched}[policy]
        return single+2*extra,-f.commit,-f.tag
    if policy=='defer':
        threshold=value(expiring)
        if not threshold[0] or sum(value(f)>threshold for f in options)>=3-len(reserved):
            return None,None
        return expiring,counts[expiring.tag]
    best=max(options,key=value)
    return best,counts[best.tag]


def eligible(packets):
    return [p for p in packets if 0<=p.commit and p.received<=p.commit and p.complete<=replay.WINDOW]


def audit(log,packets):
    available={p.tag:p for p in eligible(packets)}
    availability_audit(log)
    require(len({r['tag'] for r in log})==len(log),'duplicate reservation')
    for row in log:
        p=available.get(row['tag'])
        require(p is not None and p.received<=row['decision']<=p.commit and
                row['complete']==p.complete and row['received']==p.received and
                row['sent']==p.sent,'expired or inconsistent reservation')


def schedule(packets,inspect,policy):
    """Reproduce the signed event order. Only the decision function differs."""
    cpu=time.process_time()
    require(len({f.tag for f in packets})==len(packets)<=512,'invalid forecasts')
    belief=Belief()
    reserved,log,diagnostics=[],[],[]
    seen=passed=0
    available={}
    queue=[(f.received,0,f.tag,f) for f in packets if f.commit>=0 and f.complete<=replay.WINDOW]
    heapq.heapify(queue)
    while queue:
        at,kind,tag,f=heapq.heappop(queue)
        if at>replay.WINDOW:break
        if kind==0:
            if at<=f.commit:
                seen+=1
                available[tag]=f
                heapq.heappush(queue,(f.commit,2,tag,f))
        elif kind==1:
            row=next(r for r in log if r['tag']==f.tag)
            used=belief.add(f,inspect(f,at))
            row.update(discard=not used,quality_known=at)
        elif tag in available:
            if policy!='all' and len(reserved)>=3:
                available.pop(tag)
                continue
            opts=[v for v in available.values() if v.commit>=at]
            chosen,counts=plan(policy,opts,reserved,belief,f)
            available.pop(tag)
            if chosen is None:
                passed+=1
                continue
            require(chosen.received<=at<=chosen.commit,'selection at wrong time')
            available.pop(chosen.tag,None)
            reserved.append(chosen)
            log.append(dict(tag=chosen.tag,decision=at,sent=chosen.sent,received=chosen.received,
                            latest_input=max(v.received for v in opts),complete=chosen.complete,
                            options=len(opts),previous_features=belief.used))
            diagnostics.append(counts)
            heapq.heappush(queue,(chosen.complete,1,chosen.tag,chosen))
    audit(log,packets)
    require(seen==len(eligible(packets)) and (len(log)<=3 or policy=='all'),'budget or coverage')
    result=belief.result()
    if not log:result['reason']='all opportunities passed' if seen else 'no eligible pass'
    result.update(inspections=len(log),eligible=seen,discards=sum(r['discard'] for r in log),log=log,
                  wait_s=round(max(r['complete'] for r in log),3) if policy!='all' and len(log)==3 else replay.WINDOW,
                  cpu_ms=round(1000*(time.process_time()-cpu),4))
    return result,belief.w,diagnostics,passed


def refit(f,points,delay):
    """Receive only permitted updates. Linear fits never adjust a deadline."""
    local=[p for p in points if p[0]+delay<=f.complete and f.commit<=p[0] and abs(p[0]-f.tc)<=30]
    if len(local)<2:return f
    raw=np.asarray(local,float)
    t=raw[:,0]
    require(np.max(t)+delay<=f.complete,'future update')
    if t[-1]-t[0]<5 or not np.all((np.diff(t)>0)&(np.diff(t)<=40)):return f
    mean=t.mean()
    u=t-mean
    delta=np.sum(u[:,None]*raw[:,1:],axis=0)/(u@u)
    speed=float(np.hypot(*delta[:2]))
    if not 25<=speed<=275:return f
    x,y,z=raw[:,1:].mean(axis=0)
    ux,uy=delta[:2]/speed
    tc=mean-(x*ux+y*uy)/speed
    height=z+delta[2]*(tc-mean)
    if height<150 or not f.commit<=tc<=f.complete:return f
    return replace(f,tc=float(tc),b=float(y*ux-x*uy),ux=float(ux),uy=float(uy),
                   speed=speed,height=float(height))


def revised(reservations,packets,inspect,tracks,delay):
    """Score the exact reservations again, releasing geometry at completion."""
    cpu=time.process_time()
    lookup={p.tag:p for p in packets}
    order=sorted(reservations,key=lambda r:(r['complete'],r['tag']))
    belief=Belief()
    updates=set()
    kept={}
    for row in order:
        f=lookup[row['tag']]
        require(row['quality_known']==f.complete and row['decision']<=f.commit,'invalid release')
        new=refit(f,tracks.get(f.tag,()),delay)
        if new is not f:updates.add(f.tag)
        kept[f.tag]=belief.add(new,inspect(f,f.complete))
    result=belief.result()
    return result,belief.w,updates,kept,round(1000*(time.process_time()-cpu),4)


def ceiling(packets,inspect,tracks,delay):
    """Private, unbudgeted enumeration. Does not call the scheduler."""
    usable=[]
    for f in sorted(eligible(packets),key=lambda p:(p.complete,p.tag)):
        new=refit(f,tracks.get(f.tag,()),delay)
        signal=inspect(f,f.complete)
        if Belief().add(new,signal):usable.append((new,signal))
    accepted=[]
    tested=0
    for size in (1,2,3):
        for subset in combinations(usable,size):
            b=Belief()
            for flight,audio in subset:require(b.add(flight,audio),'state-dependent rejection')
            result=b.result()
            tested+=1
            if result['answer']:accepted.append(result['point'])
    require(tested==sum(math.comb(len(usable),k) for k in (1,2,3)),'incomplete enumeration')
    return dict(used=len(usable),tested=tested,accepted=accepted)


def stream(where):
    meta=read(where/'stream.lock')
    require(meta['plan']==filehash(ROOT/'docs/background-design.md') and not meta['pilot'] and
            len(meta['bins'])==32 and meta['source']['members']==64426 and
            digest([b['checksum'] for b in meta['bins']])==STREAM,'wrong traffic stream')
    for j,batch in enumerate(meta['bins']):
        path=where/f'{j:02d}.json'
        require(filehash(path)==batch['checksum'],'changed traffic')
        yield read(path)


def generated():
    rng=np.random.default_rng(144010)
    listeners=rng.uniform(-8000,8000,(4,2)).tolist()
    return [(listeners[j%4],float(rng.uniform(-30,30))) for j in range(32)]


def day(where,delay):
    # Reuse the original assignment without exporting any real trajectories.
    rows=read_cases()
    cases=[]
    positions=generated()
    for j,data in enumerate(stream(where)):
        case=background.data_for(data,j,delay,rows,*positions[j],'short')
        order=[]
        for pts in data:
            f=background.packets_for([pts],delay,'short')
            if f:order.append((f[0],pts))
        order.sort(key=lambda r:r[0].received)
        require([replace(p,tag=i) for i,(p,_) in enumerate(order)]==case['packets'],'misaligned path')
        case['reports']={i:pts for i,(_,pts) in enumerate(order)}
        del case['truth'],case['shift']
        cases.append(case)
    for j,case in enumerate(cases):background.permute(case,cases[(j+1)%32])
    return cases


def task(case,delay,control):
    packets=case['distractors'] if control=='missing' else case['packets']
    tracks={} if control=='missing' else case['reports']
    packets=[replace(p,received=p.sent+delay) for p in packets]
    readings=case['obs']
    def inspect(f,at):
        require(at==f.complete,'premature inspection')
        value=readings[f.tag]['swap_curve' if control=='swap' else 'curve']
        return replace(value,arrival=value.arrival+7200) if control=='wrong' else value
    return packets,tracks,inspect


def retain(result,w,where,name,save):
    require(abs(float(w.sum())-1)<1e-6 and np.isfinite(w).all() and (w>=0).all(),'invalid posterior')
    keep=('answer','used','score','reason','area_km2','point','clock_s','work')
    summary={k:result[k] for k in keep}
    summary['mass']=[a['mass'] for a in result['alternatives']]
    summary['mask']=np.packbits(region(w)).tobytes().hex()
    if save:
        path=where/(name+'.npy')
        with path.open('xb') as fp:np.save(fp,w,allow_pickle=False)
        summary['surface']=filehash(path)
    return summary


def run_case(case,delay,where):
    results=[]
    caps={}
    for control in CONTROLS if delay==6 else ('primary',):
        packets,tracks,inspect=task(case,delay,control)
        if control=='primary':
            for key,updates in [('forecast',{}),('updated',tracks)]:
                caps[key]=ceiling(packets,inspect,updates,delay)
        for policy in POLICIES:
            primary,w,diag,passed=schedule(packets,inspect,policy)
            if policy in replay.POLICIES:
                prior,other=replay.trial(case,policy,'curve',delay=delay,control=control)
                for k,v in primary.items():
                    if k!='cpu_ms':require(v==prior[k],'legacy mismatch '+k)
                require(np.array_equal(w,other),'changed baseline surface')
            log=primary['log']
            new,z,updates,used,ms=revised(log,packets,inspect,tracks,delay)
            if not log:new['reason']=primary['reason']
            if control=='missing':
                require(not updates and np.array_equal(w,z),'missing path restored')
            save=delay==6 and control=='primary'
            prefix=case['id']+'-'+policy+'-'
            choice=dict(id=case['id'],delay=delay,control=control,policy=policy,passed=passed,
                        opportunities=len(case['packets']),
                        inspections=len(log),eligible=primary['eligible'],wait_s=primary['wait_s'],
                        updates=len(updates),cpu_ms=primary['cpu_ms'],update_ms=ms,
                        forecast=retain(primary,w,where,prefix+'forecast',save),
                        updated=retain(new,z,where,prefix+'updated',save))
            lookup={p.tag:p for p in packets}
            choices=[]
            for row,counts in zip(log,diag,strict=True):
                tag=row['tag']
                f=lookup[tag]
                choices.append(dict(options=row['options'],discard=row['discard'],
                                    changed=tag in updates,discard_after=not used[tag],
                                    invalid=not inspect(f,f.complete).valid,
                                    counts=None if counts is None else list(counts)))
            choice['events']=choices
            if control=='missing':choice['removed']=len(case['packets'])-len(packets)
            if control=='swap':choice['no_donor']=case['donor_missing']
            results.append(choice)
    return dict(rows=results,ceiling=caps)


def generate(cache,where):
    # The written answers are immutable. New runs require a new directory.
    require(not where.exists(),'choose a fresh study name')
    where.mkdir(mode=0o700,parents=True)
    design={p:filehash(ROOT/p) for p in FILES}
    tracking={}
    for delay in DELAYS:
        print('Reading sealed day with delay',delay,flush=True)
        cases=day(cache,delay)
        for case in cases:
            name=case['id']+'-'+str(delay)
            data=run_case(case,delay,where)
            tracking[name]=lock(where/(name+'.json'),data)
            print('Locked',name,len(data['rows']),'arms',flush=True)
    require(len(tracking)==96,'missing windows')
    require(all(filehash(ROOT/p)==v for p,v in design.items()),'changed design during run')
    return lock(where/'answers.lock',dict(answers=tracking,files=design))


def score_at(where,expected):
    require(filehash(where/'answers.lock')==expected,'changed answer index')
    receipt=read(where/'answers.lock')
    require(receipt['files']=={p:filehash(ROOT/p) for p in FILES},'changed design')
    for name,h in receipt['answers'].items():
        require(filehash(where/(name+'.json'))==h,'changed answers')
    # Reveal virtual answers only for the following error calculations.
    previous={(r['id'],r['delay_s'],r['control'],r['policy']):r
              for r in read(RESULTS/'background-trials.json') if r['method']=='curve'}
    rows=[]
    ceilings=[]
    curves={}
    for delay in DELAYS:
        for j,(truth,shift) in enumerate(generated()):
            name=f'G{j+1:02d}'
            key=name+'-'+str(delay)
            require(key in receipt['answers'],'missing lock')
            data=read(where/(key+'.json'))
            idx=cell(*truth)
            caps=dict(id=name,delay=delay,site='S'+str(j%4+1))
            for k in GEOMETRIES:
                cap=data['ceiling'][k]
                errors=[math.dist(p,truth) for p in cap['accepted']]
                caps[k]=dict(usable=cap['used'],tested=cap['tested'],answers=len(errors),
                             km=sum(v<=1000 for v in errors),near=sum(v<=250 for v in errors))
            ceilings.append(caps)
            for row in data['rows']:
                p=row['policy']
                c=row['control']
                require(row['id']==name and row['delay']==delay,'wrong window')
                row['site']=caps['site']
                for geometry in GEOMETRIES:
                    r=row[geometry]
                    point=r.pop('point')
                    fitted=r.pop('clock_s')
                    r['clock_error_s']=round(abs(fitted-shift),3) if fitted is not None else None
                    mask=np.unpackbits(np.frombuffer(bytes.fromhex(r.pop('mask')),dtype=np.uint8))
                    require(len(mask)==len(X),'wrong region size')
                    r['error_m']=round(math.dist(point,truth),3) if point is not None else None
                    r['covered']=bool(mask[idx] and r['used'])
                    r['false_confident']=bool(r['answer'] and not r['covered'])
                    if c=='primary' and p!='all' and r['answer']:
                        cap=caps[geometry]
                        require(cap['answers']>0 and (math.dist(point,truth)>1000 or cap['km']>0)
                                and (math.dist(point,truth)>250 or cap['near']>0),'ceiling violated')
                    if 'surface' in r:
                        token=name+'-'+p+'-'+geometry
                        path=where/(token+'.npy')
                        require(filehash(path)==r.pop('surface'),'changed score surface')
                        w=np.load(path,allow_pickle=False)
                        require(np.array_equal(region(w),mask),'wrong region mask')
                        curves[token]=rank_curve(w,idx)
                earlier=previous.get((name,delay,c,p))
                if earlier:
                    original=row['forecast']
                    for field in ('answer','used','reason','score','area_km2','error_m','covered','false_confident','work'):
                        require(earlier[field]==original[field],'legacy result changed for '+field)
                    require(earlier['day']=='B1' and earlier['site']==row['site'] and
                            earlier['modes']==len(original['mass']) and
                            earlier['discards']==row['inspections']-original['used'],'legacy accounting changed')
                    for field in ('inspections','wait_s','eligible','opportunities'):
                        require(earlier[field]==row[field],'legacy scheduling changed for '+field)
                    require(earlier['alternative_mass']==original['mass'],'legacy modes changed')
                    require(earlier['inspected']==[dict(sequence=i+1,options=r['options'],discard=r['discard'])
                            for i,r in enumerate(row['events'])],'legacy inspection changed')
                rows.append(row)
    matched={}
    for geometry in GEOMETRIES:
        groups={p:[] for p in POLICIES}
        for row in rows:
            if row['delay']!=6 or row['control']!='primary':continue
            p=row['policy']
            groups[p].append(dict(**row[geometry],id=row['id'],token=row['id']+'-'+p+'-'+geometry,
                              wait_s=row['wait_s'],cpu_ms=row['cpu_ms']+(row['update_ms'] if geometry=='updated' else 0),
                              inspections=row['inspections']))
        matched[geometry]={}
        for key,policies in [('all',POLICIES),('primary',('reach','separate'))]:
            subset={p:groups[p] for p in policies}
            result=compare(subset,curves)
            for block,forced in ((result,False),(result['ranked_only'],True)):
                for level in block['levels']:
                    k=level[policies[0]]['k']
                    for p in policies:
                        pool=[r for r in groups[p] if r['used'] and r['reason']!='inconsistent observations'
                              ] if forced else [r for r in groups[p] if r['answer']]
                        ordered=sorted(pool,key=lambda r:(-r['score'],digest(('tie',r['id']))))
                        level[p]['windows']=[r['id'] for r in ordered[:k]]
            matched[geometry][key]=result
    return dict(files=receipt['files'],rows=rows,ceilings=ceilings,matched=matched)


def stable(data):
    """The only nondeterministic measurements are process CPU times."""
    if isinstance(data,list):return [stable(r) for r in data]
    if isinstance(data,dict):
        return {k:stable(v) for k,v in data.items() if k not in
                ('cpu_ms','update_ms','median_cpu_ms','mean_cpu_all_ms')}
    return data


def main():
    os.umask(0o077)
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('label',help='New output directory name under .local/choices')
    parser.add_argument('--stream',default='full-day',help='The verified full day under .local/background')
    parser.add_argument('--verify',help='Re-score an existing locked run by printed digest')
    parser.add_argument('--candidate',action='store_true',help='Create an anonymous candidate inside this run')
    args=parser.parse_args()
    require(all(x.replace('-','').isalnum() for x in (args.label,args.stream)),'use local study names')
    dest=PRIVATE/'choices'/args.label
    with offline():
        signature=args.verify or generate(background.BASE/args.stream,dest)
        print('Answer seal',signature,flush=True)
        data=score_at(dest,signature)
        if args.candidate:
            print('Anonymous results',lock(dest/'scores.json',data))
        else:
            require(canonical(stable(data))==canonical(stable(read(RESULTS/'choice.json'))),'replay changed')
            print('Reproduced every non-timing field, including coverage and selections.')


if __name__=='__main__':main()
