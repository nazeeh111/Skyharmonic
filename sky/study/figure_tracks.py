"""Fixed-reference comparison using only the two published vector documents.

Flight profiles are expressed relative to the supplied reference. There is
no location search. No arbitrary audio, position or trajectory argument.
"""
from __future__ import annotations
import csv
import hashlib
import math
import os
import zipfile
import numpy as np

from .common import ROOT,RESULTS,SOURCES,store,require,stamp,offline,filehash,med
from .pathak import AW,ALT_DIGEST,trajectory
from .figures import table,curves,panels,projection,reconstruct,DIGESTS
from .audio import curve_fit
from .refit import summarize


def verify_track_pairs(tracks,rows):
    """Check the interior knots against the 12 checksum-paired originals."""
    archive=SOURCES/'alt/pathak-alt.zip'
    require(filehash(archive)==ALT_DIGEST,'unrecognized validation file')
    pins={r['kml_sha256']:r['case'] for r in csv.DictReader((AW/'results/livermore/fit_passes.csv').read_text().splitlines())}
    keys={r['case']:k for k,r in rows.items()}
    dt=[];dr=[];dh=[];seen=set()
    with zipfile.ZipFile(archive) as z:
        for member in z.namelist():
            if '/examples/pathak_' not in member or not member.lower().endswith('.kml'):continue
            blob=z.read(member)
            key=keys[pins[hashlib.sha256(blob).hexdigest()]]
            require(key not in seen,'duplicate labeled profile')
            seen.add(key)
            row=rows[key]
            reference=trajectory(blob,dict(row,t=stamp(row['received_start_utc'])))
            mapped=[]
            for u,x,y,h in tracks[key][1:-1]:
                k=int(np.argmin(abs(reference[:,0]-u)))
                mapped.append(k)
                t0,east,north,height=reference[k]
                dt.append(abs(float(t0)-u))
                dr.append(abs(math.hypot(east,north)-math.hypot(x,y)))
                dh.append(abs(float(height)-h))
            require(sorted(set(mapped))==mapped,'profile does not align to monotone reference points')
    require(len(seen)==12,'expected 12 labeled validation files')
    require(len(dt)>0 and max(dt)<.25 and max(dr)<50 and max(dh)<1,'external profile validation failed')
    return dict(paired_files=len(seen),interior_knots=len(dt),max_time_s=round(max(dt),7),
                max_horizontal_range_m=round(max(dr),5),max_height_m=round(max(dh),5),
                median_time_s=med(dt),median_horizontal_range_m=med(dr),median_height_m=med(dh))


def build_profiles(rows,series,raw_panels):
    tracks={};vt=[];freq=[];dv=[];dt=[]
    for i,panel in enumerate(raw_panels):
        key=panel['ident']
        require(key in rows and key not in tracks,'unexpected plot label')
        plotted=projection(panel,series[key],rows[key])
        path,error_v,error_t=reconstruct(plotted)
        vt.append(plotted['dt']);freq.append(plotted['df'])
        dv.append(error_v);dt.append(error_t)
        tracks[key]=np.asarray(path,float)
        print('Verified profile',i+1,flush=True)
    require(len(tracks)==40,'incomplete chart profiles')
    validation=verify_track_pairs(tracks,rows)
    info=dict(panels=len(tracks),vertices=sum(len(x) for x in tracks.values()),
              max_marker_disagreement_s=round(max(vt),9),max_marker_disagreement_hz=round(max(freq),9),
              largest_median_chord_log_error=round(max(dv),8),largest_median_midpoint_s=round(max(dt),8),
              original_comparison=validation)
    return tracks,info


def gate(costs,matches,days):
    """Repeat the exploratory margin rule on candidates from all 40 panels."""
    outputs=[]
    for i,day in enumerate(days):
        train=np.asarray(days)!=day
        negatives=costs.copy()
        np.fill_diagonal(negatives,np.inf)
        segment=negatives[np.ix_(train,train)]
        values=segment[np.isfinite(segment)]
        boundary=min(.03,values.min()) if values.size else 0.
        def accept(row):
            a,b=np.argsort(row)[:2]
            ok=bool(row[a]<boundary and row[b]>row[a]*1.5 and matches[i,a])
            return ok,bool(ok and a==i)
        accepted,correct=accept(costs[i])
        omitted,_=accept(negatives[i])
        outputs.append(dict(strict_answer=accepted,strict_hit=correct,strict_omit=omitted))
    return outputs


def comparison(rows,series,tracks):
    ordered=sorted(rows,key=lambda k:stamp(rows[k]['audio_start_utc']))
    days=[rows[k]['audio_start_utc'][:10] for k in ordered]
    # The full lengths differ. Use a common central interval, aligned by
    # midpoint and independent of the published closest-approach time.
    windows=[]
    for key in ordered:
        t,hz=np.asarray(series[key],float)
        t0=.5*(t[0]+t[-1])
        relative=t-t0
        selected=np.abs(relative)<=12
        candidate=tracks[key].copy()
        candidate[:,0]-=t0
        require(np.ptp(t)>=24 and selected.sum()>=15,'insufficient central interval')
        windows.append((relative[selected],hz[selected],candidate))
    n=len(windows)
    loss=np.full((n,n),np.inf)
    match=np.zeros((n,n),bool)
    rng=np.random.default_rng(24075029)
    shifts=rng.integers(-30,31,n)
    ledger=[]
    for i,(t,hz,profile) in enumerate(windows):
        paired=None
        for j,(_,_,candidate) in enumerate(windows):
            result=curve_fit(candidate,t,hz)
            if result:
                loss[i,j]=result['loss']
                match[i,j]=result['matched']
            if i==j:paired=result
        late=curve_fit(profile,t+7200,hz)
        jittered=curve_fit(profile,t+shifts[i],hz)
        ledger.append(dict(id=f'Z{i+1:02d}',points=len(t),supported=paired is not None,
            paired_match=bool(paired and paired['matched']),
            loss_pct=round(100*paired['loss'],5) if paired else None,
            residual_pct=round(100*paired['rms'],5) if paired else None,
            coverage=round(paired['support'],5) if paired else None,
            clock_band_s=paired['clock_span_s'] if paired else None,
            wrong_time_supported=late is not None,wrong_time_answer=bool(late and late['matched']),
            jitter_match=bool(jittered and jittered['matched']),
            jitter_error_s=abs(float(shifts[i])+jittered['clock']) if jittered else None))
        print('Completed shape row',i+1,flush=True)
    ids=np.arange(n)
    best=np.argmin(loss,axis=1)
    answers=match[ids,best]
    correct=answers&(best==ids)
    masked=loss.copy()
    np.fill_diagonal(masked,np.inf)
    omission=match[ids,np.argmin(masked,axis=1)]&np.isfinite(masked.min(axis=1))
    # Keep the same cyclic pairs, but group every outcome by its signal.
    swap=match[ids,np.roll(ids,-1)]
    strict=gate(loss,match,days)
    for i,item in enumerate(ledger):
        item.update(strict[i],answer=bool(answers[i]),correct=bool(correct[i]),
                    rank=int(1+sum(loss[i]<loss[i,i])) if item['supported'] else None,
                    accepted_rivals=int(sum(match[i]))-int(match[i,i]),
                    swapped_answer=bool(swap[i]),missing_answer=bool(omission[i]))
    hits=int(sum(correct))
    perm=np.random.default_rng(77129)
    counts=np.asarray([np.sum((perm.permutation(n)==best)&answers) for _ in range(9999)])
    def tally(items):
        return dict(n=len(items),**{name:sum(r[name] for r in items) for name in
                    ('supported','answer','correct','paired_match','wrong_time_supported','wrong_time_answer',
                     'swapped_answer','missing_answer','strict_answer','strict_hit','strict_omit','jitter_match')})
    result=tally(ledger)
    result.update(cases=ledger,half_window_s=12,clock_bound_s=30,
                  expected_chance_hits=round(float(answers.mean()),5),
                  permutation_p=round(float(1+sum(counts>=hits))/10000,5),
                  median_penalized_pct=med(r['loss_pct'] for r in ledger if r['supported']),
                  median_raw_pct=med(r['residual_pct'] for r in ledger if r['supported']),
                  median_clock_band_s=med(r['clock_band_s'] for r in ledger if r['supported']),
                  median_accepted_alternatives=med(r['accepted_rivals'] for r in ledger),
                  jitter_median_s=med(r['jitter_error_s'] for r in ledger if r['jitter_error_s'] is not None),
                  jitter_within_2s=sum(r['jitter_error_s'] is not None and r['jitter_error_s']<=2 for r in ledger),
                  by_day={f'B{k+1}':tally([x for x,d0 in zip(ledger,days) if d0==d]) for k,d in enumerate(sorted(set(days)))})
    return result


def run():
    rows=table()
    series=curves()
    fitted=summarize(series,rows)
    tracks,validation=build_profiles(rows,series,panels())
    comparison_results=comparison(rows,series,tracks)
    results=dict(source='Zenodo 24075029, reconstructed published panels at fixed references',
                 design=filehash(ROOT/'docs/figure-design.md'),digests=DIGESTS,validation=validation,
                 comparison=comparison_results)
    store(RESULTS/'refit.json',fitted)
    store(RESULTS/'figure-tracks.json',results)
    print('Validation',validation)
    print('Profile analysis',{k:v for k,v in comparison_results.items() if k not in ('cases','by_day')})


if __name__=='__main__':
    os.umask(0o077)
    with offline():run()
