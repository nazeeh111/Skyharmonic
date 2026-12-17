"""Post-score diagnostic for the false confident all-pass answer in G20.

This uses a virtual listener only, fixed after the original run. No answer,
calibration or selection is modified. Reject any input except the prescribed
sealed archive run.
"""
import argparse
import math
import os
import numpy as np

from .background import BASE,packets_for,truth_at,data_for
from .common import ROOT,RESULTS,offline,read,store,require,filehash
from .estimator import Belief,Reading,cell,region,terms
from .pathak import read_cases
from .replay import trial,DELAY


def diagnose(directory,stream_pin):
    stream=directory/'stream.lock'
    require(filehash(stream)==stream_pin,'stream changed')
    meta=read(stream)
    require(not meta['pilot'] and meta['plan']==filehash(ROOT/'docs/background-design.md'),'wrong protocol')
    i=19
    stream_file=directory/f'{i:02d}.json'
    require(filehash(stream_file)==meta['bins'][i]['checksum'],'changed interval')
    rows=read(stream_file)
    rng=np.random.default_rng(144010)
    listener=rng.uniform(-8000,8000,(4,2)).tolist()[i%4]
    shift=float(rng.uniform(-30,30,i+1)[-1])
    spec=data_for(rows,i,DELAY,read_cases(),listener,shift,'short')
    predicted,dist=trial(spec,'all','curve')
    expected,=[x for x in read(RESULTS/'background-trials.json')
               if x['id']=='G20' and x['policy']=='all' and x['delay_s']==DELAY and x['control']=='primary']
    require(predicted['answer'] and expected['false_confident'] and
            round(math.dist(predicted['point'],listener),3)==expected['error_m'],'baseline changed')
    # Recover the per-packet simulated measurements from the exact same
    # group of track segments. The original trial determines which contribute.
    ordered=[]
    for pts in rows:
        f=packets_for([pts],DELAY,'short')
        if f:ordered.append((f[0].received,pts))
    ordered.sort(key=lambda p:p[0])
    models={k:Belief('curve') for k in ('observed','no_transfer_error','ideal_motion','both_ideal')}
    checks=[]
    for row in sorted(predicted['log'],key=lambda r:r['complete']):
        if row['discard']:continue
        tag=row['tag']
        f=spec['packets'][tag]
        a,v,r=truth_at(ordered[tag][1],listener,f)
        measured=spec['obs'][tag]['curve']
        t,d=terms(f,*listener)
        eta=float(t+d/340)
        d=float(d)
        dt=measured.arrival-(a+shift)
        readings=dict(observed=measured,no_transfer_error=Reading(a+shift,v,r),
            ideal_motion=Reading(eta+shift+dt,f.speed*measured.speed/v,d*measured.slant/r),
            both_ideal=Reading(eta+shift,f.speed,d))
        checks.append(dict(arrival_residual_s=round(a-eta,3),range_residual_m=round(r-d,1),
                           speed_residual_pct=round(100*(v/f.speed-1),2),measurement_offset_s=round(dt,3)))
        for arm,b in models.items():b.add(f,readings[arm])
    require(len(checks)==predicted['used']==expected['used'],'changed evidence')
    summary={}
    for label,model in models.items():
        result=model.result()
        summary[label]=dict(answer=result['answer'],reason=result['reason'],used=result['used'],
            covered=bool(region(model.w)[cell(*listener)] and result['used']),
            area_km2=result['area_km2'],error_m=round(math.dist(result['point'],listener),3) if result['answer'] else None)
    require(np.allclose(models['observed'].w,dist,atol=1e-12,rtol=0) and
            summary['observed']['error_m']==expected['error_m'],'failed to reproduce original answer')
    return dict(id='G20',policy='all',delay_s=DELAY,post_hoc=True,virtual=True,
                inspections=predicted['inspections'],rejected=predicted['discards'],
                residuals=checks,arms=summary)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('label')
    p.add_argument('--pin',required=True)
    args=p.parse_args()
    os.umask(0o077)
    require(args.label.replace('-','').isalnum(),'invalid archive run')
    with offline():
        result=diagnose(BASE/args.label,args.pin)
        store(RESULTS/'failure.json',result)
        print(result)
