"""Numerical archive controls for licensed research signals at known references.

There is no audio path argument and there is no spatial search. Match only the
pinned, already paired cohort in passages.py. Detector inputs are nameless PCM.
"""
from __future__ import annotations

import numpy as np
from scipy.ndimage import maximum_filter1d

from .anonymous import phase_null
from .audio import canonical_pcm,detect,matched_spectrum,pcm,retarded,spectrum
from .common import require,med,quantile
from .event import closest,contests,time_loss,DRAWS,SEED

HZ=4096
CLOCK_SEED=14090261
NO_SCORE=-1000.
GRID=np.arange(70,980,3,dtype=float)
METHODS=('clock','support','peak','event','features','spectrum')
COUNTS=('queries','answers','correct','rescued','harmed','detected','event_hits','feature_hits',
        'omitted','swapped','late','late_supported')
# Every rate has the same denominator except detector-only summaries.
N=40


def center_pcm(samples):
    count=24*HZ
    require(len(samples)>=count,'short clip')
    i=(len(samples)-count)//2
    return samples[i:i+count].copy()


def peak_clock(samples):
    """Strongest one-second energy, without flight or human-selected inputs."""
    n=len(samples)
    require(n==24*HZ,'unexpected duration')
    integral=np.empty(n+1)
    integral[0]=0.
    np.cumsum(samples.astype(float)**2,out=integral[1:])
    k=int(np.argmax(integral[HZ:]-integral[:-HZ]))
    return (k+HZ/2-n/2)/HZ


def bands(sp):
    """Excess over the two flanks after the same filtering as matched_spectrum."""
    f=sp.f
    require(f[0]==35 and f[-1]==1300 and np.all(np.diff(f)==1),'unknown FFT grid')
    high=maximum_filter1d(sp.z[:,::2],size=5,axis=0)
    idx=np.arange(len(high))
    low=(high[(idx-12).clip(0,len(idx)-1)]+high[(idx+12).clip(0,len(idx)-1)])*.5
    # The final row is a zero-contribution cell for an unsupported frame.
    return np.vstack((high-np.maximum(0,low),np.zeros(high.shape[1],dtype=high.dtype)))


def profile_indices(ratios,n_freq):
    """Index a bank of predicted curves. Retain the same length for every test."""
    valid=np.isfinite(ratios)&(ratios>.50)&(ratios<1.55)
    supported=np.mean(valid,axis=1)>=.8
    safe=np.where(valid,ratios,0)
    bins=np.rint(safe[:,None,:]*GRID[None,:,None]-35.).astype(np.int16)
    bins[(bins<0)|(bins>=n_freq)]=n_freq
    return bins,supported


def direct(band,indices,supported):
    """Profile over both emitted frequency and the supported clock shifts."""
    require(len(indices)==len(supported) and indices.shape[2]==band.shape[1],'shape mismatch')
    if not np.any(supported):return NO_SCORE
    ii=indices[supported]
    # The ratio test excludes missing flight brackets. Require the
    # profiled tone itself to be inside the STFT band just as often.
    in_band=(ii<band.shape[0]-1).mean(axis=2)>=.8
    if not in_band.any():return NO_SCORE
    evidence=band[ii,np.arange(band.shape[1])]
    return float(evidence.mean(axis=2,dtype=np.float64)[in_band].max())


def feature_error(feature,reference):
    if not feature:return None
    return [round(100*float(abs(x/ref-1)),5)
            for x,ref in zip((feature.velocity,feature.distance),reference,strict=True)]


def whole(case,y,rng):
    sp=spectrum(y)
    feature=detect(sp)
    backwards=detect(spectrum(y[::-1].copy()))
    noise=detect(spectrum(phase_null(y,rng)))
    pred=retarded(case.track,sp.t)
    def quality(ratio):
        item=matched_spectrum(sp,ratio)
        return None if item is None else item['score']
    # Use the exact same supported frames for the static-tone comparison.
    ok=np.isfinite(pred)&(pred>.50)&(pred<1.55)
    constant=np.where(ok,1.,np.nan)
    return dict(candidate=feature is not None,reversed=backwards is not None,
                phase=noise is not None,ape_pct=feature_error(feature,case.reference),
                excluded_ratios=int(np.sum(np.isfinite(pred)&~ok)),
                forward=quality(pred),reverse_path=quality(pred[::-1]),constant=quality(constant))


def observations(cases):
    """Only aggregated errors and detection flags survive outside this process."""
    generator=np.random.default_rng(24075029)
    book=[];features=[];peaks=[];band=[];tracks=[];expected=[]
    for i,case in enumerate(cases):
        raw,hz=pcm(case.wave)
        mid=.5*len(raw)/hz
        y=canonical_pcm(raw,hz)
        clip=center_pcm(y)
        sp=spectrum(clip)
        feature=detect(sp)
        item=whole(case,y,generator)
        item.update(id=f'Z{i+1:02d}',block=case.block,short_candidate=feature is not None)
        book.append(item)
        features.append(feature)
        peaks.append(peak_clock(clip))
        band.append(bands(sp))
        path=case.track.copy()
        path[:,0]-=mid
        tracks.append(path)
        expected.append(closest(path))
        print('Measured spectrum',i+1,flush=True)
    return dict(ledger=book,features=features,peaks=np.asarray(peaks),bands=band,
                tracks=tracks,arrivals=np.asarray(expected),seconds=sp.t[::2]-12.,
                reference=np.asarray([c.reference for c in cases]))


def summarize_signals(rows):
    def error(k):
        x=[r['ape_pct'][k] for r in rows if r['ape_pct'] is not None]
        return dict(n=len(x),median=med(x),p90=quantile(x,.9))
    verified=[r for r in rows if all(r[k] is not None for k in ('forward','reverse_path','constant'))]
    return dict(n=len(rows),**{k:sum(x[k] for x in rows) for k in ('candidate','reversed','phase','short_candidate')},
                speed_pct=error(0),range_pct=error(1),excluded_ratios=sum(x['excluded_ratios'] for x in rows),nominal_pairs=len(verified),
                **{k:med(x[k] for x in verified) for k in ('forward','reverse_path','constant')},
                beats_reversed=sum(x['forward']>x['reverse_path'] for x in verified),
                beats_constant=sum(x['forward']>x['constant'] for x in verified))


def score_spectra(obs,jitter):
    """Profile shifts once per candidate. Every row is an independent signal."""
    seconds=obs['seconds']
    n=len(obs['bands'])
    offsets=np.arange(-60,61)
    # Jitter is the error in the recorder clock. The alignment offset can undo
    # it. Demand actual bracket support for each combination of both.
    times=seconds[None,:]+offsets[:,None]
    result={s:dict(spectrum=np.full((n,n),NO_SCORE),wrong=np.full((n,n),NO_SCORE),support=np.zeros((n,n))) for s in (0,30)}
    for j,track in enumerate(obs['tracks']):
        ratio=retarded(track,times)
        # The raw KMLs can cover more than one flight. Evaluate later
        # brackets rather than presuming the two-hour control is empty.
        late=retarded(track,times+7200)
        bad,late_valid=profile_indices(late,obs['bands'][0].shape[0]-1)
        indices,valid=profile_indices(ratio,obs['bands'][0].shape[0]-1)
        for i,band in enumerate(obs['bands']):
            for slack in (30,0):
                anchor=60+(int(jitter[i]) if slack else 0)
                subset=slice(anchor-slack,anchor+slack+1)
                result[slack]['support'][i,j]=int(valid[subset].sum())
                result[slack]['spectrum'][i,j]=direct(band,indices[subset],valid[subset])
                result[slack]['wrong'][i,j]=direct(band,bad[subset],late_valid[subset])
        print('Scored spectral candidate',j+1,flush=True)
    return result


def score_clocks(obs,jitter,slack):
    seen=np.array([bool(f) for f in obs['features']])
    arrivals=obs['arrivals'][None,:]
    offset=jitter if slack else np.zeros_like(jitter)
    def baseline(values):
        return -time_loss((values+offset)[:,None]-arrivals,slack)
    peak=baseline(obs['peaks'])
    event=baseline(np.array([f.center-12 if f else 0 for f in obs['features']]))
    estimates=np.array([[f.velocity,f.distance] if f else [1.,1.] for f in obs['features']])
    z=(np.log(estimates[:,None,:])-np.log(obs['reference'][None,:,:]))/np.array([.20,.35])
    features=event-.5*(z*z).sum(axis=2)
    # A detector miss is explicitly marked. Give no candidate a preference.
    event[~seen]=0.
    features[~seen]=0.
    return dict(clock=np.zeros_like(event),peak=peak,event=event,features=features)


def boundaries(scores,days):
    """One conservative rejection boundary per held-out signal day."""
    n=len(scores)
    dif=np.logical_not(np.eye(n,dtype=bool))
    days=np.asarray(days)
    out=[]
    for day in days:
        train=(days!=day)
        use=dif&train[:,None]&train[None,:]&(scores>NO_SCORE)
        out.append(scores[use].max() if use.any() else np.inf)
    return np.array(out)


def verdict(values,cut):
    """Consider each row, including rows in which every candidate is missing."""
    order=np.partition(values,-2,axis=-1)
    best=order[...,-1]
    return (best>cut)&(best>order[...,-2])&(best>NO_SCORE)


def aggregate(rows):
    n=len(rows)
    sums={key:sum(x[key] for x in rows) for key in COUNTS}
    hits={key:sum(x['hits'][key] for x in rows) for key in METHODS}
    total=sums['queries']
    rate=lambda k,d:round(k/d,6) if d else None
    return dict(n=n,**sums,hits=hits,rates={k:rate(v,total) for k,v in hits.items()},
                gain_pp=round(100*(sums['rescued']-sums['harmed'])/total,4),
                precision=rate(sums['correct'],sums['answers']),
                detector_time=rate(sums['event_hits'],sums['detected']),
                detector_features=rate(sums['feature_hits'],sums['detected']))


def contest(scores,ledger):
    days=np.array([x['block'] for x in ledger])
    detected=np.array([x['short_candidate'] for x in ledger])
    n=len(days)
    groups,donors,_,ties=contests(n,DRAWS,SEED)
    require(set(scores)==set(METHODS)|{'wrong'},'incomplete method comparison')
    winners={}
    for name in METHODS:
        matrix=scores[name]
        require(matrix.shape==(n,n) and np.isfinite(matrix).all(),'invalid score table')
        # All rows use identical tie breaks independent of the paired labels.
        index=np.argmin(np.where(groups,-matrix[None,:,:]+ties,np.inf),axis=2)
        winners[name]=index==np.arange(n)
    spectral=scores['spectrum']
    cut=boundaries(spectral,days)
    choices=np.where(groups,spectral,-np.inf)
    available=verdict(choices,cut)
    mask=np.eye(n,dtype=bool)
    omissions=verdict(np.where(groups&~mask,spectral,-np.inf),cut)
    # Use the donor signal's clock, features, scores and day exclusion. It
    # cannot be a candidate in this query. Its truth is absent by construction.
    swaps=verdict(np.where(groups,spectral[donors],-np.inf),cut[donors])
    # Each donor is used exactly once in a partition. In a swap the source
    # signal's day (not the recipient set's day) owns the negative outcome.
    by_signal=np.empty_like(swaps)
    by_signal[np.arange(DRAWS)[:,None],donors]=swaps
    require(by_signal.sum()==swaps.sum(),'unbalanced swapped signals')
    shifted=np.where(groups,scores['wrong'],-np.inf)
    late=verdict(shifted,cut)
    late_supported=(shifted>NO_SCORE).any(axis=-1)
    accepted_truth=available&(np.argmax(choices,axis=-1)==np.arange(n))
    wins=winners['spectrum']
    reference=winners['peak']
    records=[]
    for i,row in enumerate(ledger):
        def count(a):return int(a[:,i].sum())
        hits={k:count(a) for k,a in winners.items()}
        records.append(dict(id=row['id'],block=row['block'],queries=DRAWS,hits=hits,
            detected=DRAWS if detected[i] else 0,
            event_hits=hits['event'] if detected[i] else 0,feature_hits=hits['features'] if detected[i] else 0,
            rescued=count(wins&~reference),harmed=count(~wins&reference),
            answers=count(available),correct=count(accepted_truth),omitted=count(omissions),
            swapped=count(by_signal),late=count(late),late_supported=count(late_supported)))
    by_day={d:aggregate([r for r in records if r['block']==d]) for d in sorted(set(days.tolist()))}
    gains=[s['gain_pp'] for s in by_day.values()]
    return dict(summary=aggregate(records),days=by_day,rows=records,
                gain_range_pp=[min(gains),max(gains)],positive_days=sum(v>0 for v in gains))


def run(cases):
    require(len(cases)==N,'incomplete study cohort')
    obs=observations(cases)
    jitter=np.random.default_rng(CLOCK_SEED).integers(-30,31,N)
    spectra=score_spectra(obs,jitter)
    cohorts={str(s):contest({**spectra[s],**score_clocks(obs,jitter,s)},obs['ledger']) for s in (30,0)}
    base=obs['ledger']
    days={d:summarize_signals([x for x in base if x['block']==d]) for d in sorted(set(x['block'] for x in base))}
    return dict(rows=base,signals=summarize_signals(base),days=days,clock_seed=CLOCK_SEED,seed=SEED,draws=DRAWS,
                offsets='Uniform integer jitter per passage, profiled over the same clock bound',
                cohorts=cohorts)
