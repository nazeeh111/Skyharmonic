"""Actual archived civil traffic with a separately generated sensor response.

Passes are proposed before a virtual listener is assigned. All results here
are simulated acoustics, including the archive-backed schedules.
"""
from __future__ import annotations

import argparse,collections,contextlib,csv,math,os
import numpy as np
from pathlib import Path
from .common import *
from .estimator import GRID,cell,region,LABELS
from .replay import POLICIES,ARMS,DELAY,WINDOW,trial
from .field import forecasts,project
from .pathak import read_cases
from .score import rank_curve,metrics,compare,breakdown,sensitivity
from ..archive import connect,summary,decode,BUCKET,continuous
from ..live import AIRPORTS
from .estimator import Reading

DATE="2026-12-15"
ORIGIN=stamp(DATE+'T00:00:00Z')
SITE='SFO'
CENTER=dict(origin_lat=AIRPORTS[SITE][6],origin_lon=AIRPORTS[SITE][5])
BASE=PRIVATE/'background'


def compile_traffic(source,cache,*,pilot=False):
    require(not cache.exists(),"preserve existing stream")
    cache.mkdir(mode=0o700,parents=True)
    with contextlib.closing(connect(source)) as db:
        info=summary(db)
        require(ORIGIN<=info['t0']<ORIGIN+DAY and info['t1']<ORIGIN+DAY,'wrong UTC day')
        if not pilot:
            require(not info['source']['member_limit'] and info['members']==64426 and info['source']['kind']=='archive','full verified day required')
        # The selection buffer encloses the analysis square plus a forecasting
        # horizon. Exact filtering follows the coarse slice index lookup.
        y,x=CENTER["origin_lat"],CENTER["origin_lon"]
        latpad=150000/110000
        lonpad=latpad/math.cos(math.radians(y))
        attrs=dict(source=info,plan=filehash(ROOT/'docs/background-design.md'),bins=[],pilot=pilot)
        for j in range(32):
            start=ORIGIN+WINDOW*j
            rows={}
            query="""SELECT flight,observations FROM slices INDEXED BY by_time
             WHERE slot BETWEEN ? AND ? AND south<=? AND north>=? AND west<=? AND east>=?
             ORDER BY slot,flight"""
            for flight,blob in db.execute(query,(int(start/BUCKET),int((start+WINDOW)/BUCKET)-1,
                                                 y+latpad,y-latpad,x+lonpad,x-lonpad)):
                for p in decode(blob):
                    if p.ground or p.geo is None or p.mode!=0:continue
                    dx,dy=project(dict(lon=p.lon,lat=p.lat),CENTER)
                    if max(abs(dx),abs(dy))>150000:continue
                    # Geometric heights are an ellipsoidal proxy; reference set
                    # to 0 in the virtual world. No claimed terrain correction.
                    rows.setdefault(flight,[]).append([round(p.t-start,3),round(dx,2),round(dy,2),round(.3048*p.geo,2)])
            safe=[v for v in rows.values() if len(v)>=2]
            h=lock(cache/f"{j:02d}.json",safe)
            attrs["bins"].append({"checksum":h,"segments":len(safe),"samples":sum(map(len,safe))})
            print(j+1,len(safe),flush=True)
    return lock(cache/'stream.lock',attrs)


def packets_for(rows,delay,mode="short"):
    time_order=[]
    for k,pts in enumerate(rows):
        for t,x,y,h in pts:
            time_order.append(dict(track=f"{k:016x}",t=t,received=t+delay,east=x,north=y,height=h))
    time_order.sort(key=lambda r:r['received'])
    return forecasts(time_order,"measured",210,240) if mode=="long" else forecasts(time_order,"measured")


def truth_at(pts,listener,f):
    """Closest observed chord before release. Do not invent support across gaps."""
    p=np.array(pts)
    t=p[:,0]
    dist=p[:,1:]-np.array([*listener,0])
    dt=np.diff(t)
    diff=np.diff(dist,axis=0)
    ok=(dt>0)&(dt<=40)&(t[1:]+f.received-f.sent<=f.complete)&(t[:-1]>=f.commit)
    speed=np.linalg.norm(diff[:,:2],axis=1)/np.maximum(dt,1e-3)
    ok&=(speed>=25)&(speed<=275)
    if not np.any(ok):return None
    proportion=np.clip(-(dist[:-1]*diff).sum(axis=1)/np.maximum(.01,(diff*diff).sum(axis=1)),0,1)
    xyz=dist[:-1]+proportion[:,None]*diff
    R=np.linalg.norm(xyz,axis=1)
    i=int(np.argmin(np.where(ok,R,np.inf)))
    arrival=t[i]+proportion[i]*dt[i]+R[i]/340
    if R[i]>7000 or xyz[i,2]<150 or abs(arrival-f.tc)>60:return None
    return float(arrival),float(speed[i]),float(R[i])


def data_for(rows,j,delay,records,listener,shift,mode="short"):
    # Forecast each track without access to the listener. After sorting, tags
    # are internal stream indices, not the original aircraft identifiers.
    packet_list=[]
    from dataclasses import replace
    for pts in rows:
        p=packets_for([pts],delay,mode)
        if p:packet_list.append((p[0],pts))
    packet_list.sort(key=lambda x:x[0].received)
    packets=[replace(p,tag=k) for k,(p,_) in enumerate(packet_list)]
    out={}
    for i,(f,pts) in enumerate(packet_list):
        oracle=truth_at(pts,listener,f)
        rng=np.random.default_rng([342,j,i])
        r=records[int(rng.integers(len(records)))]
        out[i]={}
        if oracle is None:
            out[i].update(endpoint=Reading(float(f.tc),60.,1200.,False),curve=Reading(float(f.tc),60.,1200.,False))
            continue
        a,v,s=oracle
        obs=a+shift+float(rng.normal(0,1.8))
        for method,m in [('endpoint','MI'),('curve','MII')]:
            fitted_v=v*float(r[m+"_V_kmh"])/float(r['V_ADSB_median_kmh'])
            fitted_s=s*float(r[m+"_Rmin_m"])/float(r['R_ADSB_m'])
            if abs(obs-f.tc)>60 or not (1<=fitted_v<=600 and 1<=fitted_s<=2e5):
                out[i][method]=Reading(float(f.tc),60.,1200.,False)
            else:out[i][method]=Reading(obs,fitted_v,fitted_s)
    return dict(id=f"G{j+1:02d}",cohort="background",site=f"S{j%4+1}",day="B1",
                truth=listener,shift=shift,packets=packets,obs=out,distractors=[])


def permute(spec,donor):
    """Withhold true pairings. Swap features between windows, never search for their source."""
    from dataclasses import replace
    m=len(donor["packets"])
    spec['donor_missing']=not bool(m)
    for i,p in enumerate(spec["packets"]):
        for key in ['curve','endpoint']:
            if m:
                f=donor["packets"][i%m]
                audio=donor["obs"][i%m][key]
                spec["obs"][i]["swap_"+key]=replace(audio,arrival=audio.arrival-f.tc+p.tc)
            else:
                spec["obs"][i]["swap_"+key]=Reading(p.tc,100.,1500.,False)
        # Substitute another forecast geometry while retaining the current
        # inspection clock. With no alternative the track is simply absent.
        if i:
            d=spec["packets"][i-1]
            require(d.received<=p.received,'future replacement geometry')
            spec["distractors"].append(replace(p,ux=d.ux,uy=d.uy,b=d.b,height=d.height,speed=d.speed))


def scenarios(cache,receipt,lag,mode):
    require(filehash(cache/'stream.lock')==receipt,'traffic seal mismatch')
    meta=read(cache/'stream.lock')
    require(meta['plan']==filehash(ROOT/'docs/background-design.md'),'background design changed')
    # The stream has been sealed first. No station is used to choose it.
    rng=np.random.default_rng(144010)
    listeners=rng.uniform(-8000,8000,(4,2)).tolist()
    rows=read_cases()
    all_data=[]
    for j,record in enumerate(meta['bins']):
        file=cache/f"{j:02d}.json"
        require(filehash(file)==record['checksum'],'traffic changed')
        all_data.append(data_for(read(file),j,lag,rows,listeners[j%4],float(rng.uniform(-30,30)),mode))
    for j,s in enumerate(all_data):
        permute(s,all_data[(j+1)%len(all_data)])
    return all_data


def variants(lag):
    for p in POLICIES:yield p,'curve','primary'
    if lag==DELAY:
        for m in ARMS:
            if m!='curve':yield "next",m,"primary"
        for c in ('wrong','swap','missing'):yield 'uncertainty','curve',c


def run(cache,expected,dest,mode):
    meta=read(cache/"stream.lock")
    require(not dest.exists(),'select new evidence path')
    dest.mkdir(mode=0o700)
    records=[]
    surfaces={}
    truth={}
    for lag in [DELAY,0,30]:
        for s in scenarios(cache,expected,lag,mode):
            name=s['id']
            truth[name]=s['truth']
            for p,m,c in variants(lag):
                r,w=trial(s,p,m,delay=lag,control=c)
                if c=='swap':r['no_donor']=s['donor_missing']
                if c=='missing':r['removed_without_substitute']=len(s['packets'])-len(s['distractors'])
                key=f"{name}-{p}-{m}-{lag}-{c}"
                r['token']=key;r['site']=s['site'];r['day']=s['day']
                records.append(r)
                data=dest/(key+'.npy')
                with data.open('xb') as f:np.save(f,w,allow_pickle=False)
                surfaces[key]=filehash(data)
            print(lag,name,len(s['packets']),flush=True)
    pin=lock(dest/'background.lock',{'stream':expected,'records':records,'surfaces':surfaces})
    require(filehash(dest/'background.lock')==pin,'answer seal mismatch')
    records=read(dest/'background.lock')['records']
    curves={}
    for r in records:
        data=dest/(r['token']+'.npy')
        require(filehash(data)==surfaces[r['token']],"surface mismatch")
        t=truth[r['id']];idx=cell(*t)
        w=np.load(data,allow_pickle=False)
        r['error_m']=round(math.dist(r['point'],t),3) if r['point'] else None
        r["covered"]=bool(region(w)[idx] and r['used'])
        r["false_confident"]=r["answer"] and not r["covered"]
        r['modes']=len(r['alternatives'])
        r['alternative_mass']=[a['mass'] for a in r['alternatives']]
        r['inspected']=[dict(sequence=i+1,discard=u['discard'],options=u['options']) for i,u in enumerate(r['log'])]
        if r['control']=='primary' and r['delay_s']==DELAY:
            curves[r['token']]=rank_curve(w,idx)
    def sub(p,m='curve',c='primary',lag=DELAY):
        return [r for r in records if r['policy']==p and r['method']==m and r['control']==c and r['delay_s']==lag]
    main={p:sub(p) for p in POLICIES}
    by_method={m:sub('next',m) for m in ARMS}
    report=dict(horizon=mode,simulated_acoustics=True,real_traffic=True,pilot=meta['pilot'],n=32,
                samples=sum(r["samples"] for r in meta["bins"]),
                forecasts=sum(r["opportunities"] for r in main['all']),
                policy={p:metrics(v) for p,v in main.items()},
                method={m:metrics(v) for m,v in by_method.items()},
                matched_policies=compare(main,curves),matched_methods=compare(by_method,curves),
                groups=breakdown(main['uncertainty']),sensitivity=sensitivity(main['uncertainty']),
                missing_donor_windows=sum(r['no_donor'] for r in sub('uncertainty',c='swap')),
                removed_unpaired=sum(r['removed_without_substitute'] for r in sub('uncertainty',c='missing')),
                matched_signals=compare({k:by_method[k] for k in ('time','endpoint','curve')},curves),
                controls={c:metrics(sub('uncertainty',c=c)) for c in ('wrong','swap','missing')},
                delays={str(d):{p:metrics(sub(p,lag=d)) for p in POLICIES} for d in (0,6,30)})
    out=dest if meta["pilot"] else RESULTS
    stem='background' if mode=='short' else 'background-long'
    store(out/(stem+'.json'),report)
    safe=[{k:v for k,v in r.items() if k not in ('log','point','alternatives','clock_s','token')} for r in records]
    store(out/(stem+'-trials.json'),safe)
    fields=['id','site','day','opportunities','eligible','inspections','discards','used','answer','reason',
            'error_m','area_km2','covered','false_confident','modes','wait_s','cpu_ms']
    with (out/(stem+'-ledger.csv')).open('w',newline='') as f:
        writer=csv.DictWriter(f,fields,extrasaction='ignore',lineterminator='\n')
        writer.writeheader()
        for r in main['uncertainty']:
            writer.writerow(dict(r,error_m=r['error_m'] if r['answer'] else None))
    print(report["policy"]['uncertainty'])


def main():
    p=argparse.ArgumentParser()
    p.add_argument('label')
    p.add_argument('--index',type=Path)
    p.add_argument('--pilot',action='store_true')
    p.add_argument('--use-pin')
    p.add_argument('--mode',choices=['long','short','both'],default='both')
    args=p.parse_args()
    require(args.label.replace('-','').isalnum(),'invalid run ID')
    cache=BASE/args.label
    os.umask(0o077)
    with offline():
        pin=args.use_pin or compile_traffic(args.index,cache,pilot=args.pilot)
        print('Traffic lock',pin,flush=True)
        for mode in (['short','long'] if args.mode=='both' else [args.mode]):
            run(cache,pin,cache/('run-'+mode),mode)


if __name__=='__main__':
    main()
