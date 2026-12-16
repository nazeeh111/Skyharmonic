"""Delayed, chronological inspection, independent of any listener identity."""
from dataclasses import replace
import heapq
import time
import math
from .common import *
from .estimator import Belief,Forecast,Reading,availability_audit,LABELS,terms,GRID,CELL_AREA,region,X,Y,cell
import numpy as np

WINDOW=2700
HALF=210
DELAY=6
ARMS=("traffic","time","endpoint","curve","chance")
POLICIES=tuple(LABELS)
SEED=24075029


def select(policy,visible,chosen,belief):
    if policy in ('next','all'):
        return min(visible,key=lambda f:(f.commit,f.tag))
    def value(f):
        if policy=="geometry":
            diversity=min((abs(f.ux*k.uy-f.uy*k.ux) for k in chosen),default=0.)
            gain=diversity*1.85-math.hypot(f.b,f.height)/10000
        elif policy=="uncertainty":
            gain=belief.forecast_gain(f)
        else:
            raise ValueError("unknown selection policy")
        return gain,-f.commit,-f.tag
    return max(visible,key=value)


def replay(packets,inspect,policy,method="curve",limit=12.):
    """At commitment, only already arrived packets are known. At completion,
    read one charged observation. Deferred audio is invisible to selection.
    """
    require(policy in POLICIES,"invalid policy")
    require(len({f.tag for f in packets})==len(packets),"duplicate forecast")
    require(len(packets)<=512,"too many forecasts in one stationary session")
    cpu=time.process_time()
    belief=Belief(method)
    reservations=[]
    log=[]
    pending=[]
    available={}
    seen=0
    # A chronological priority queue with arrivals before same-time cutoffs.
    schedule=[(f.received,0,f.tag,f) for f in packets if 0<=f.commit and f.complete<=WINDOW]
    heapq.heapify(schedule)
    while schedule:
        at,kind,tag,f=heapq.heappop(schedule)
        if at>WINDOW:break
        if kind==0:
            if at<=f.commit:
                seen+=1
                available[tag]=f
                heapq.heappush(schedule,(f.commit,2,tag,f))
        elif kind==1:
            # The model cannot see a future clip, even if it has been reserved.
            row=next(r for r in log if r['tag']==f.tag)
            feature=None if method in ("chance","traffic") else inspect(f,at,method)
            used=belief.add(f,feature)
            row.update(discard=not used,quality_known=at)
        elif tag in available:
            if policy!="all" and len(reservations)>=3:
                available.pop(tag)
                continue
            options=[x for x in available.values() if x.commit>=at]
            selected=select(policy,options,reservations,belief)
            # One choice per deadline. A current opportunity that was passed
            # over is no longer an option. It has not been inspected.
            available.pop(tag,None)
            available.pop(selected.tag,None)
            reservations.append(selected)
            log.append(dict(tag=selected.tag,decision=at,sent=selected.sent,received=selected.received,
                latest_input=max(x.received for x in options),complete=selected.complete,
                options=len(options),previous_features=belief.used))
            heapq.heappush(schedule,(selected.complete,1,selected.tag,selected))
    require(len(log)<=3 or policy=="all",'budget exceeded')
    availability_audit(log)
    result=belief.result(limit)
    if not log:result["reason"]="no eligible pass"
    result.update(inspections=len(log),eligible=seen,
                  discards=sum(r["discard"] for r in log),log=log,
                  wait_s=round(max(r["complete"] for r in log),3) if policy!="all" and len(log)==3 else WINDOW,
                  cpu_ms=round(1000*(time.process_time()-cpu),4))
    return result,belief.w


def session_specs(rows):
    """Actual published start schedules and a distinct harder competition.
    Only released scalar measurements are used. No private track survives.
    """
    rng=np.random.default_rng(SEED)
    samples=[]
    for r in rows:
        record=dict(h=float(r["H_ADSB_above_recorder_m"]),v=float(r["V_ADSB_median_kmh"])/3.6,
                    cross=float(r["L_ADSB_m"]),r=float(r["R_ADSB_m"]))
        for arm,k in [('endpoint','MI'),('curve','MII')]:
            record[arm]=[float(r[k+"_V_kmh"])/3.6,float(r[k+"_Rmin_m"])]
        samples.append(record)
    # These are never real recorder positions. Do not even use observer fields.
    truth=rng.uniform(-8000,8000,(4,2))
    by=group(list(range(len(rows))),lambda i:int(rows[i]['t']//WINDOW))
    day_keys=sorted({k//32 for k in by})
    manifest=[]
    for j,(window,indices) in enumerate(sorted(by.items())):
        manifest.append(('A'+str(j+1).zfill(2),'schedule',j%4,day_keys.index(window//32),
                         [(i,round(rows[i]['t']-window*WINDOW,2)) for i in indices]))
    for j in range(32):
        dev=j<12
        # Both quiet rows and opportunities beyond the inspection cap.
        rid=j if dev else j-12
        k=0 if rid%13==3 else [3,6,7,2,5,4,1,8][(rid+int(not dev))%8]
        idx=rng.choice(len(samples),size=k,replace=False)
        tc=np.sort(rng.uniform(225,2475,k))
        site=rid%(2 if dev else 4)
        day=(rid//2)%3 if dev else 3+(rid//4)%5
        manifest.append((('D' if dev else 'V')+str(rid+1).zfill(2),'dev' if dev else 'virtual',site,day,list(zip(idx,tc))))
    for j,(key,cohort,site,day,pairs) in enumerate(manifest):
        rs=np.random.default_rng(71101+j)
        x,y=map(float,truth[site])
        shift=round(float(rs.uniform(-30,30)),5)
        c=float(rs.uniform(333,347))
        packets=[];observations={};distractors=[]
        for tag,(i,tc) in enumerate(pairs):
            s=samples[i]
            theta=rs.uniform(0,2*math.pi)
            ux,uy=math.cos(theta),math.sin(theta)
            b=-uy*x+ux*y+float(rs.choice([-1,1]))*s['cross']
            commit,complete=float(tc-HALF),float(tc+HALF)
            lead=float(rs.choice([3,18,100,205,300],p=[.09,.13,.16,.22,.40]))
            sent=max(0.,commit-lead)
            f=Forecast(tag=tag,sent=sent,received=sent+DELAY,commit=commit,complete=complete,
                       tc=float(tc),ux=ux,uy=uy,b=b,height=s['h'],speed=s['v'])
            packets.append(f)
            utc=tc+(ux*x+uy*y)/s['v']+s['r']/c
            received=float(utc+shift+rs.normal(0,1.8))
            valid=bool(commit<=utc<=complete and (cohort=='schedule' or rs.random()>=.13))
            # Swapped recordings retain their original quality and use an
            # unrelated center offset. The time window is held fixed.
            alt=samples[(i+1+tag)%len(samples)]
            alt_t=float(tc+shift+rs.uniform(-100,100))
            observations[tag]={}
            for arm in ("endpoint","curve"):
                speed,r=s[arm]
                observations[tag][arm]=Reading(received,speed,r,valid)
                observations[tag]["swap_"+arm]=Reading(alt_t,*alt[arm],valid)
            a=rs.uniform(0,math.tau)
            distractors.append(replace(f,ux=math.cos(a),uy=math.sin(a),b=float(rs.uniform(-9000,9000)),
                                       height=alt['h'],speed=alt['v']))
        yield dict(id=key,cohort=cohort,site="S"+str(site+1),day="B"+str(day+1),
                   truth=(x,y),shift=shift,packets=packets,obs=observations,distractors=distractors)


def trial(spec,policy,method,*,delay=DELAY,control="primary"):
    observations=spec['obs']
    def inspect(f,at,arm):
        require(f.complete==at,"unavailable measurement")
        key='endpoint' if arm=='endpoint' else 'curve'
        r=observations[f.tag][('swap_' if control=='swap' else '')+key]
        if control=='wrong':return replace(r,arrival=r.arrival+7200)
        return r
    packets=spec['distractors'] if control=='missing' else spec['packets']
    packets=[replace(p,received=p.sent+delay) for p in packets]
    result,surface=replay(packets,inspect,policy,method)
    if method=='chance' and result['used']:
        # Independent deterministic uniform guess for rank-matched comparisons.
        ix=int(digest(("null",spec['id']))[:8],16)%len(X)
        result.update(point=[float(X[ix]),float(Y[ix])],score=int(digest(('rank-null',spec['id']))[:13],16)/(16**13))
    result.update(id=spec['id'],cohort=spec['cohort'],policy=policy,method=method,control=control,
                  delay_s=delay,opportunities=len(spec['packets']))
    return result,surface
