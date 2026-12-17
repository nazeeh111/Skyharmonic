"""Conditional event-time ablation on the two verified publication PDFs only."""
from __future__ import annotations
import math
import os
import numpy as np
from scipy import special
from .common import ROOT,RESULTS,require,offline,filehash,store,stamp
from .figures import table,curves,panels
from .figure_tracks import build_profiles
from .refit import refit

SEED=387126
DRAWS=512
SIGMA=1.95
LABELS=('clock','event','endpoint','speed','slant','curve','swap')


def closest(track):
    """Arrival of the closest emitted point on a short supported chord."""
    delta=np.diff(track[:,1:],axis=0)
    dt=np.diff(track[:,0])
    upper=(dt>0)&(dt<=40)
    require(upper.any(),'no supported chord')
    proj=-np.sum(track[:-1,1:]*delta,axis=1)/np.maximum(.01,np.sum(delta*delta,axis=1))
    q=np.clip(proj,0,1)
    dist=np.linalg.norm(track[:-1,1:]+delta*q[:,None],axis=1)
    hit=int(np.argmin(np.where(upper,dist,np.inf)))
    return float(track[hit,0]+q[hit]*dt[hit]+dist[hit]/340)


def time_loss(difference,slack):
    """Common likelihood factors cancel within a candidate set."""
    mag=abs(difference)
    if slack==0:return .5*(mag/SIGMA)**2
    upper=special.ndtr((slack-mag)/SIGMA)
    lower=special.ndtr((-slack-mag)/SIGMA)
    return -np.log(np.maximum(1e-300,upper-lower))


def contests(n,draws,seed):
    require(n>=10 and n%5==0,'disjoint five-way comparison needed')
    rng=np.random.default_rng(seed)
    membership=np.zeros((draws,n,n),bool)
    donors=np.empty((draws,n),int)
    for i in range(draws):
        groups=rng.permutation(n).reshape(-1,5)
        for row,other in zip(groups,np.roll(groups,-1,axis=0),strict=True):
            membership[i][np.ix_(row,row)]=True
            donors[i,row]=other
    require(not membership[np.arange(draws)[:,None],np.arange(n),donors].any(),'donor in candidate set')
    return membership,donors,rng.uniform(-1,1,(draws,n)),rng.uniform(0,1e-10,(draws,n,n))


def experiment(arrival,predicted,endpoints,estimates,reference,days):
    n=len(arrival)
    require(n==40 and len(days)==40 and len(set(days))==6,'incomplete figure cohort')
    groups,donors,offset,ties=contests(n,DRAWS,SEED)
    # These costs have no access to the originating row label.
    def costs(obs):
        z=(np.log(obs[:,None,:])-np.log(reference[None,:,:]))/np.array([.20,.35])
        return .5*z**2
    end=costs(endpoints).sum(axis=2)
    data=costs(estimates)
    both=data.sum(axis=2)
    story={}
    for slack in (30,0):
        delta=arrival[None,:,None]+offset[:,:,None]*slack-predicted[None,None,:]
        base=time_loss(delta,slack)
        losses={'clock':np.zeros_like(base),'event':base,'endpoint':base+end,
                'speed':base+data[:,:,0],'slant':base+data[:,:,1],
                'curve':base+both,'swap':base+both[donors]}
        ranks={}
        for name,loss in losses.items():
            # Shared random tie resolution with no access to answer geometry.
            criterion=np.where(groups,loss+ties,np.inf)
            own=np.diagonal(criterion,axis1=1,axis2=2)
            ranks[name]=1+np.sum(criterion<own[:,:,None],axis=2)
            require(np.all((1<=ranks[name])&(ranks[name]<=5)),'rank outside group')
        baseline=ranks['event']==1
        def tally(rank,index):
            good=rank==1
            better=(~baseline)&good
            worse=baseline&(~good)
            return dict(correct=int(good[:,index].sum()),queries=int(good[:,index].size),
                        mean_rank=round(float(np.mean(rank[:,index])),6),
                        reciprocal_rank=round(float(np.mean(1/rank[:,index])),6),
                        rescued=int(better[:,index].sum()),harmed=int(worse[:,index].sum()))
        rows=[dict(id=f'Z{i+1:02d}',block='B'+str(sorted(set(days)).index(day)+1),
                   methods={label:tally(r,i) for label,r in ranks.items()}) for i,day in enumerate(days)]
        by_day={f'B{i+1}':{label:tally(r,np.asarray(days)==day) for label,r in ranks.items()}
                for i,day in enumerate(sorted(set(days)))}
        stats={label:tally(r,slice(None)) for label,r in ranks.items()}
        for key,g in stats.items():
            g['rate']=round(g['correct']/g['queries'],6)
            g['gain_pp']=round(100*(g['rescued']-g['harmed'])/g['queries'],4)
            effects=[]
            for block in by_day.values():
                v=block[key]
                effects.append(100*(v['rescued']-v['harmed'])/v['queries'])
            g['mean_day_gain_pp']=round(float(np.mean(effects)),4)
            g['positive_days']=sum(e>0 for e in effects)
            g['day_gain_range_pp']=[round(min(effects),4),round(max(effects),4)]
        story[str(slack)]=dict(methods=stats,days=by_day,rows=rows)
    return story


def evaluate(rows,series,tracks):
    observed=[];predicted=[];ref=[];full=[];end=[];days=[]
    for i,k in enumerate(sorted(rows,key=lambda j:stamp(rows[j]['audio_start_utc']))):
        row=rows[k];t,f=series[k]
        fit=refit(t,f)
        require(fit and not fit['bounded'],'fit unavailable or on a bound')
        _,v,r,tc=fit['par']
        midpoint=.5*(t[0]+t[-1])
        observed.append(tc-midpoint)
        predicted.append(closest(tracks[k])-midpoint)
        end.append([float(row['MI_V_kmh'])/3.6,float(row['MI_Rmin_m'])])
        full.append([v,r])
        ref.append([float(row['V_ADSB_median_kmh'])/3.6,float(row['R_ADSB_m'])])
        days.append(row['audio_start_utc'][:10])
        print('Time comparison input',i+1,flush=True)
    results=experiment(*[np.asarray(x) for x in (observed,predicted,end,full,ref)],days)
    return dict(design=filehash(ROOT/'docs/event-design.md'),source='Zenodo 24075029 figures and published table',
                cohorts=results,n=40,draws=DRAWS,seed=SEED,group_size=5,sigma_time=SIGMA,
                ranking='Forced choice with true candidate present. Identical event cue in all informed arms.')


def run():
    source=table()
    data=curves()
    paths,_=build_profiles(source,data,panels())
    report=evaluate(source,data,paths)
    store(RESULTS/'event.json',report)
    for slack,cohort in report['cohorts'].items():
        print('Clock bound',slack,{k:m['rate'] for k,m in cohort['methods'].items()})


if __name__=='__main__':
    os.umask(0o077)
    with offline():run()
