"""Offline Pathak archive experiments. Only forward prediction at published references.

The local coordinate is a given input, never an answer. Data cannot be redirected
to a user-supplied location. No third-party recording search is performed.
"""
from __future__ import annotations
from collections import Counter
import csv,io,hashlib,json,math,os,statistics,zipfile,time
from pathlib import Path
from xml.etree import ElementTree as ET

import numpy as np

from .audio import pcm,spectrum,matched_spectrum,curve_fit,retarded,detect
from .common import *
from .witness import csv_rows

TABLE_DIGEST="d3fccfbfbf0d73fedd013f7e024b7d0da8329d93131e94b540561505a2a0f788"
ALT_DIGEST="add3685e3f123d1a2fb5772e8d25b92608412f2e65e7816b2f5178bad17e62a8"
ZIP_MD5="3f41bfd6ebaaddb86bdc50ae306c4093"
EARTH=6371008.8
PHASES=("MI","MII")
Z=SOURCES/'zenodo'
AW=SOURCES/'aircraftwitness-main'
PROTOCOL={"bounds":"20 km square, known references only","region":"Livermore, California",
          "utc_window":["2026-05-09","2026-05-18"],"slack_s":30,
          "type":"fixed-site forward validation and released feature matching"}


def read_cases():
    path=Z/'final_results_40_cases.csv'
    require(filehash(path)==TABLE_DIGEST,"Wrong Zenodo table revision")
    rows=list(csv_rows(path))
    baseline={r['source_recording_id']:r for r in csv_rows(AW/'data/livermore_published_passes.csv')}
    require(len(rows)==len(baseline)==40,'unexpected case count')
    for r in rows:
        other=baseline[r['case']]
        require(abs(float(other['published_slant_distance_m'])-float(r['R_ADSB_m']))<.01,'archived case disagreement')
        require(PROTOCOL['utc_window'][0]<=r['audio_start_utc'][:10]<PROTOCOL['utc_window'][1],'wrong release window')
        r['t']=stamp(r['audio_start_utc'])
    # The public benchmark consists of two author-supplied observer references,
    # both in one 20 km square. This scope excludes all arbitrary inputs.
    sites=sorted({(float(r['observer_lat']),float(r['observer_lon']),float(r['observer_elevation_m_EGM96'])) for r in rows})
    require(len(sites)==2,'unexpected reference count')
    require(max(np.ptp(x) for x in zip(*[s[:2] for s in sites]))*111320 <20000,'outside square')
    return sorted(rows,key=lambda r:r['t'])


def paired_sign(differences):
    # Descriptive sign-flip sensitivity by day. No population inference on six days.
    d=np.asarray(differences)
    if not len(d):return None
    require(len(d)<=12,"Unexpected block count")
    s=np.array([[(1 if mask>>j&1 else -1) for j in range(len(d))] for mask in range(2**len(d))])
    return round(float(np.mean((s@d)>=np.sum(d)-1e-10)),6)


def publisher(rows):
    out={}
    for r in rows:
        for m in PHASES:
            r[m+'_R_error_percent']=100*(float(r[m+'_Rmin_m'])/float(r['R_ADSB_m'])-1.)
    for suffix in ('V','H','R'):
        key=lambda m:m+'_'+suffix+'_error_percent'
        valid=[r for r in rows if all(r[key(m)] for m in PHASES)]
        vals={}
        for m in PHASES:
            xx=[abs(float(r[key(m)])) for r in rows if r[key(m)]]
            vals[m]=dict(reported=len(xx),missing=len(rows)-len(xx),median_ape=med(xx),p90_ape=quantile(xx,.9),
                         paired_median_ape=med(abs(float(r[key(m)])) for r in valid))
        blocks=[]
        for g in group(valid,lambda r:r['audio_start_utc'][:10]).values():
            blocks.append(statistics.mean(abs(float(r[key("MI")]))-abs(float(r[key("MII")])) for r in g))
        out[{'V':'speed','H':'height','R':'slant_range'}[suffix]]=dict(methods=vals,paired_n=len(valid),days=len(blocks),
            day_mean_improvement_pp=round(statistics.mean(blocks),4),sign_flip_one_sided=paired_sign(blocks))
    return out


def signature_test(rows,seed=24075029):
    """Pair speed/range signatures, without using aircraft or site identity.

    Distinguish the true times from a deliberate crowded-time stress case.
    Literature MI and MII estimates are supplied upstream, not blind fits here.
    """
    n=len(rows)
    rng=np.random.default_rng(seed)
    truth=np.log([[float(r['V_ADSB_median_kmh']),float(r['R_ADSB_m'])] for r in rows])
    timing=np.array([r['t'] for r in rows])
    q=timing+rng.uniform(-30,30,n)
    dt=abs(q[:,None]-timing[None,:])
    # A time proxy using the publisher's annotated windows, not all regional traffic.
    time_cost=np.where(dt<=30,0.,np.inf)
    # Within each ±30 s window, retain all alternatives, use a deterministic
    # pre-drawn order for the traffic-only tie, shared by all methods.
    tie=rng.uniform(size=(n,n))*1e-8
    donor=np.roll(np.arange(n),1)
    cost={}
    for m in PHASES:
        meas=np.log([[float(r[m+'_V_kmh']),float(r[m+'_Rmin_m'])] for r in rows])
        delta=(meas[:,None,:]-truth[None,:,:])/[.20,.35]
        cost[m]=np.sum(delta*delta,axis=2)
    # Fixed candidate sets of five assigned *the same time*. This is not a
    # claim that concurrent passages occurred or were audible.
    masks=[]
    for _ in range(512):
        mask=np.zeros((n,n),bool)
        for inds in rng.permutation(n).reshape(-1,5):
            mask[np.ix_(inds,inds)]=True
        masks.append(mask)
    masks=np.array(masks)
    report={}
    for method,C in [('traffic_time',np.zeros((n,n))),*cost.items()]:
        order=C+tie
        clock=np.argmin(time_cost+order,axis=1)
        predictions=np.argmin(np.where(masks,order,np.inf),axis=2)
        swapped=np.argmin(np.where(masks,C[donor]+tie,np.inf),axis=2)
        matched=predictions==np.arange(n)
        shuffled=swapped==np.arange(n)
        report[method]={"recorded_window_hits":int((clock==np.arange(n)).sum()),
            "tied_five_top1":round(float(matched.mean()),5),
            "tied_five_swapped_top1":round(float(shuffled.mean()),5),
            "tied_split_p05_p95":[round(float(v),4) for v in np.percentile(matched.mean(axis=1),[5,95])],
            "forty_top1":int((order.argmin(axis=1)==np.arange(n)).sum())}
    return dict(n=n,seed=seed,draws=len(masks),ambiguous_windows=int((np.isfinite(time_cost).sum(axis=1)>1).sum()),
                candidates=5,uniform=.2,methods=report)


def trajectory(data,r):
    """Read the KML gx:Track time/coordinate lists. Use MSL heights on both sides."""
    require(len(data)<6_000_000 and b'<!DOCTYPE' not in data and b'<!ENTITY' not in data,'unexpected KML')
    root=ET.fromstring(data)
    obs={}
    y0,x0,z0=(float(r[k]) for k in ('observer_lat','observer_lon','observer_elevation_m_EGM96'))
    for segment in root.findall('.//{*}Track'):
        times=segment.findall('{*}when')
        pos=segment.findall('{*}coord')
        require(len(times)==len(pos),'unaligned KML')
        for t,p in zip(times,pos):
            sec=stamp(t.text.strip())-r['t']
            lon,lat,z=map(float,p.text.strip().split())
            # Short local tangent-plane approximation, using WGS84 radii.
            phi=math.radians(y0)
            w=1-.00669437999014*math.sin(phi)**2
            x=math.radians(lon-x0)*math.cos(phi)*6378137/math.sqrt(w)
            y=math.radians(lat-y0)*6335439.327/w**1.5
            obs[sec]=[x,y,z-z0]
    return np.array([[t,*obs[t]] for t in sorted(obs)])


def available(rows):
    """Prefer original version-2 ZIP, otherwise the checked 12-track research subset."""
    path=Z/"raw_flight_data.zip"
    original=path.is_file()
    if original:
        with path.open('rb') as fp:
            require(hashlib.file_digest(fp,'md5').hexdigest()==ZIP_MD5,'wrong version-2 raw ZIP')
    else:
        path=SOURCES/'alt/pathak-alt.zip'
        require(filehash(path)==ALT_DIGEST,"Expected verified Pathak source subset")
    hashes={r['kml_sha256']:r['case'] for r in csv_rows(AW/'results/livermore/fit_passes.csv')}
    bycase={r['case']:r for r in rows}
    with zipfile.ZipFile(path) as f:
        groups={}
        for item in f.infolist():
            if item.is_dir() or '__MACOSX' in item.filename or Path(item.filename).name.startswith('.'): continue
            if not original and '/examples/pathak_' not in item.filename:continue
            name=Path(item.filename)
            groups.setdefault(name.parent,{})[name.name]=item
        inputs={}
        seen=set()
        for parent,entries in groups.items():
            if 'frequency_vs_time_used.csv' not in entries:continue
            key=next(k for k in entries if k.lower().endswith('.kml'))
            require(entries[key].file_size<6_000_000,'oversize KML')
            data=f.read(entries[key])
            pin=hashlib.sha256(data).hexdigest()
            if pin not in hashes:
                require(original and parent.name in bycase,"Unknown KML revision")
                case=parent.name
            else:case=hashes[pin]
            require(case not in seen,'duplicate passage')
            seen.add(case)
            r=bycase[case]
            tr=trajectory(data,r)
            series=list(csv.DictReader(io.StringIO(f.read(entries['frequency_vs_time_used.csv']).decode('utf-8-sig'))))
            require(len(series)==int(r['n_frequency_points']),'ridge count mismatch')
            elapsed=np.array([stamp(e['time_utc'])-r['t'] for e in series])
            fval=np.array([float(e['frequency_hz']) for e in series])
            wav=entries.get(r['audio_file'] if original else 'audio.wav')
            if original:require(wav is not None,'missing wave')
            require(wav is None or wav.file_size<90_000_000,'oversized WAV')
            inputs[case]=(tr,elapsed,fval,f.read(wav) if wav else None,pin in hashes,r['audio_start_utc'][:10])
        require(len(inputs)==(40 if original else 12),'incomplete input set')
        return [inputs[r['case']] for r in rows if r['case'] in inputs],original


def fit_matrix(rows):
    cases,original=available(rows)
    n=len(cases)
    # Address-bound site is supplied by the publisher, never inferred.
    costs=np.full((n,n),np.inf)
    matches=np.zeros((n,n),bool)
    clocks=np.zeros(n)
    spans=[]
    timed=[]
    per=[]
    controls=[]
    waves=[]
    for i,(track,t,hz,wav,verified,day) in enumerate(cases):
        begin=time.process_time()
        for j,(other,*_) in enumerate(cases):
            fit=curve_fit(other,t,hz)
            if fit:
                costs[i,j]=fit["loss"]
                matches[i,j]=fit["matched"]
            if i==j:
                if fit:
                    clocks[i]=fit['clock']
                    spans.append(fit["clock_span_s"])
                k=fit
        timed.append(time.process_time()-begin)
        wrong=curve_fit(track,t+7200.,hz)
        controls.append(wrong)
        nominal_fit=curve_fit(track,t,hz,offsets=[0],speeds=[340])
        per.append(dict(id=f"C{i+1:02d}",points=len(t),source_pin=verified,
            residual_pct=round(100*k["rms"],4) if k else None,
            penalized_loss_pct=round(100*k["loss"],4) if k else None,
            bracket_support=round(k["support"],5) if k else None,
            log_span=round(k["span"],5) if k else None,
            raw_below_3pct=bool(k and k['rms']<=.03),matched=bool(k and k['matched']),
            clock_s=k['clock'] if k else None,clock_span_s=k["clock_span_s"] if k else None,
            c_m_s=k['c'] if k else None,
            nominal_residual_pct=round(100*nominal_fit["loss"],4) if nominal_fit else None,
            wrong_time_support=wrong is not None,wrong_time_answer=bool(wrong and wrong['matched'])))
        if wav:
            y,rate=pcm(wav)
            sp=spectrum(y,rate)
            feature=detect(sp)
            # Nominal curves are fixed before reading spectral amplitudes. A
            # spectrogram match profiles source tone only, no true ridge seed.
            pred=retarded(track,sp.t)
            score=matched_spectrum(sp,pred)
            movie=matched_spectrum(sp,pred[::-1])
            ref=curve_fit(track,t,hz,offsets=[0],speeds=[340.])
            if ref:
                # Never ship a recorded spectrogram. Retain the aligned plot
                # for inspection on this machine only.
                folder=PRIVATE/'alignment'
                folder.mkdir(mode=0o700,exist_ok=True)
                np.savez_compressed(folder/f'pass-{i+1:02d}.npz',t=sp.t,f=sp.f,z=sp.z.astype('f'),
                                    ridge_time=t,ridge_hz=hz,overlay_hz=pred*ref["f0"])
            waves.append(dict(id=f"C{i+1:02d}",secs=round(len(y)/rate,2),
                              forward=score,reversed=movie,automatic_feature=feature is not None,
                              speed_m_s=round(feature.velocity,1) if feature else None,
                              range_m=round(feature.distance) if feature else None))
    ids=np.arange(n)
    true=costs.diagonal().copy()
    rank=1+(costs<true[:,None]).sum(axis=1)
    nominated=costs.argmin(axis=1)
    hits=matches[ids,nominated]&(nominated==ids)
    swapped=matches[np.roll(ids,1),ids]
    held=costs.copy()
    np.fill_diagonal(held,np.inf)
    miss=matches[ids,held.argmin(axis=1)] & np.isfinite(held.min(axis=1))
    for i,r in enumerate(per):
        r.update(rank=int(rank[i]) if np.isfinite(true[i]) else None,
                 identified=bool(hits[i]),swapped_answer=bool(swapped[i]),missing_answer=bool(miss[i]))
    # Conditional shape-only association, all candidates moved to the same
    # nominal start. Includes a row only when the solver accepts it.
    rr=np.random.default_rng(761)
    observed=int(hits.sum())
    answers=matches[ids,nominated]
    null=np.array([np.sum((rr.permutation(n)==nominated)&answers) for _ in range(9999)])
    # Exploratory leave-day-out rejection: train only on donor pairs
    # whose two recordings are outside the evaluated day. Require a lead
    # over the runner-up and a smaller loss than every such negative pair.
    days=np.array([x[5] for x in cases])
    strict=[]
    for i in ids:
        train=(days!=days[i])
        negatives=held[np.ix_(train,train)]
        finite=negatives[np.isfinite(negatives)]
        boundary=min(.03,float(finite.min())) if finite.size else 0.
        def decision(values):
            order=np.argsort(values)
            a,b=order[:2]
            return bool(values[a]<boundary and values[b]>values[a]*1.5 and matches[i,a])
        ok=decision(costs[i])
        null_ok=decision(held[i])
        strict.append((ok,ok and nominated[i]==i,null_ok))
        per[i].update(held_day_answer=ok,held_day_correct=bool(ok and nominated[i]==i),
                      held_day_missing_answer=null_ok)
    gate=dict(days=len(set(days)),answers=sum(int(v[0]) for v in strict),
        correct=sum(int(v[1]) for v in strict),missing_answers=sum(int(v[2]) for v in strict),
        status='exploratory, after initial failure')
    return dict(source="24075029" if original else "23424278 matched to 24075029 table",
        n=n,n_waveforms=len(waves),matched_track_pins=sum(x[4] for x in cases),held_day_gate=gate,
        supported=int(np.isfinite(true).sum()),median_residual_pct=med(r['residual_pct'] for r in per if r['residual_pct'] is not None),
        raw_below_3pct=sum(r['raw_below_3pct'] for r in per),
        median_abs_clock_s=med(abs(r['clock_s']) for r in per if r['clock_s'] is not None),
        median_clock_span_s=med(spans),matched_references=int(matches.diagonal().sum()),
        accepted=int(answers.sum()),association_hits=observed,expected_random=round(float(answers.mean()),4),
        permutation_p=round((1+int((null>=observed).sum()))/10000,5),
        wrong_time_support=sum(x is not None for x in controls),
        wrong_time_answers=sum(r["wrong_time_answer"] for r in per),
        swapped_answers=int(swapped.sum()),missing_track_answers=int(miss.sum()),
        median_matrix_row_cpu_s=med(timed),per_trial=per,waveforms=waves)


def run():
    rows=read_cases()
    windows=Counter(Counter(int(r['t']//2700) for r in rows).values())
    return dict(protocol=PROTOCOL,published=publisher(rows),signatures=signature_test(rows),
        cases=len(rows),days=len({r["audio_start_utc"][:10] for r in rows}),
        total_45min_windows=288,unobserved_45min_windows=288-sum(windows.values()),
        occupied_45min_windows={str(k):v for k,v in sorted(windows.items())},alignment=fit_matrix(rows))


if __name__=="__main__":
    with offline():
        report=run()
        store(RESULTS/'pathak.json',report)
        print(report['signatures'])
        print({k:v for k,v in report['alignment'].items() if k!='per_trial'})
