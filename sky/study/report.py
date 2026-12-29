"""Prepare the public, coordinate-free app report and a compact trial ledger."""
from __future__ import annotations
import csv,math
from pathlib import Path
import numpy as np
from .common import read,store,med,require,offline,RESULTS,PRIVATE,ROOT
from .audio import spectrum
from .estimator import Belief,Forecast,Reading,GRID,region,terms,LABELS,CELL_AREA


def illustrative():
    # A wholly synthetic tone using an independent forward time transformation.
    fs=4096
    duration=60
    speed,radius,f0=85.,1350.,192.
    emission=np.arange(-50*fs,50*fs)/fs
    r=np.hypot(radius,speed*emission)
    t=np.arange(fs*duration)/fs-30
    # Interpolate on emission time; no resynthesis of archived recordings.
    u=np.interp(t,emission+r/340,emission)
    waveform=np.sin(2*np.pi*f0*u)*(.10+.17*radius/np.hypot(radius,speed*u))
    rng=np.random.default_rng(7735)
    sp=spectrum(waveform+rng.normal(0,.21,size=len(t)),fs)
    target=sp.t-30
    y=np.interp(target,emission+r/340,emission)
    curve=f0/(1+speed**2*y/(340*np.hypot(radius,speed*y)))
    lo,hi=100,300
    sel=(sp.f>=lo)&(sp.f<hi)
    z=sp.z[sel]
    img=np.clip((z+.45)*59,0,255).astype('uint8')
    truth=(-1200,750)
    belief=Belief()
    regions=[]
    for i,(theta,b) in enumerate([(0.,3850.),(1.1,-300.)]):
        f=Forecast(i,100.,90.,200.,620.,410.,math.cos(theta),math.sin(theta),b,1250.,90.)
        time_,r=terms(f,*truth)
        obs=Reading(float(time_+r/340+5.),90.,float(r))
        belief.add(f,obs)
        mask=region(belief.w)
        vals=np.where(mask,np.ceil(255*belief.w/belief.w.max()),0).astype('uint8')
        regions.append(dict(n=GRID,values=vals.tolist(),area=round(float(mask.sum()*CELL_AREA),2)))
    return dict(times=img.shape[1],bins=img.shape[0],low=lo,high=hi,z=img.ravel().tolist(),
                seconds=duration,curve=np.round(curve,2).tolist(),regions=regions,truth=[.5+v/20000 for v in truth])


def casebook(rows):
    """Only simulated session labels and decision outcomes reach the viewer."""
    sessions={}
    for row in rows:
        if (row['method'],row['control'],row['delay_s'])!=('curve','primary',6):
            continue
        key=row['id']
        entry=sessions.setdefault(key,dict(id=key,arms={}))
        arm=row['policy']
        require(arm in LABELS and arm not in entry['arms'],'duplicate policy')
        outcome={k:row[k] for k in ('inspections','discards','eligible','reason','used','answer','wait_s','cpu_ms','area_km2')}
        outcome.update(error_m=row['error_m'] if row['answer'] else None,
                       excluded=bool(row['answer'] and not row['covered']))
        entry['arms'][arm]=outcome
    require(all(set(x['arms'])==set(LABELS) for x in sessions.values()),'incomplete comparison')
    return sorted(sessions.values(),key=lambda r:r['id'])


def summarize():
    p=read(RESULTS/'pathak.json');w=read(RESULTS/'witness.json')
    m=read(RESULTS/'replay.json')['cohorts']['virtual']
    # Serve aggregate metrics plus a deterministic, wholly simulated graphic.
    q={"signatures":p['signatures'],"alignment":{k:p['alignment'][k] for k in
         ('n','association_hits','missing_track_answers','swapped_answers','wrong_time_answers','n_waveforms','held_day_gate')}}
    report=dict(pathak=q,witness={"fresh":w["fresh"]},demo=illustrative(),
                paper=(ROOT/'output/pdf/Skyharmonic.pdf').exists(),replay=[],
                sessions=casebook(read(RESULTS/'trials.json')),
                comparison=m['matched_policies']['levels'][-1],
                rates=m['matched_policies']['levels'],
                controls={k:v['answers'] for k,v in m['controls'].items()})
    for key,label in LABELS.items():
        r=m["policy"][key]
        report['replay'].append(dict(key=key,label=label,answers=r['answers'],n=r['n'],area_km2=r['median_area_km2'],
            wait_min=r['median_wait_min'],coverage=r['coverage'],median_m=r['median_m'],p90_m=r['p90_m'],
            false_confident=r['false_confident'],empty=r['empty'],inspections=r['inspections'],discards=r['discards']))
    if (RESULTS/'figure-tracks.json').exists() and (RESULTS/'refit.json').exists():
        figures=read(RESULTS/'figure-tracks.json')
        fit=read(RESULTS/'refit.json')
        report['figures']=dict(n=fit['n'],points=fit['points'],held=fit['held_points'],
            validation=fit['extraction'],original=figures['validation']['original_comparison'],
            propagation=fit['propagation']['holdout_rms_hz']['median'],
            instantaneous=fit['instant']['holdout_rms_hz']['median'],
            constant=fit['constant_median_hz'],lower=fit['lower_rms_propagation'],
            controls={k:figures['comparison'][k] for k in ('correct','missing_answer','swapped_answer',
                'strict_answer','strict_hit','strict_omit','median_accepted_alternatives','wrong_time_answer')})
    if (RESULTS/'event.json').exists():
        data=read(RESULTS/'event.json')
        report['event']={clock:cohort['methods'] for clock,cohort in data['cohorts'].items()}
    if (RESULTS/'anonymous.json').exists():
        report['signals']=read(RESULTS/'anonymous.json')['arms']
    if (RESULTS/'waveforms.json').exists():
        direct=read(RESULTS/'waveforms.json')
        raw=direct['raw']
        report['recordings']=dict(n=direct['n'],signals=raw['signals'],
            counts={k:direct['shape'][k] for k in ('correct','missing_answer','wrong_time_answer','wrong_time_supported')},
            by_clock={k:v['summary'] for k,v in raw['cohorts'].items()})
    if (RESULTS/'prediction.json').exists():
        from tools.check_prediction import verify as verify_prediction
        report['prediction']=verify_prediction()
    if (RESULTS/'pairing.json').exists():
        from tools.check_pairs import verify as verify_pairs, illustration as pair_example
        report['pairing']=dict(groups=verify_pairs(),example=pair_example())
    if (RESULTS/'allowance.json').exists():
        from tools.check_allowance import verify as verify_allowance
        from tools.check_evidence import learning,limits
        report['allowance']=verify_allowance()
        report['learning']=learning()
        report['limits']=limits()
    if (RESULTS/'spectrum.json').exists():
        from tools.check_spectrum import verify as spectrum
        report['spectrum']=spectrum()
    if (RESULTS/'continuous.json').exists():
        from tools.check_continuous import verify as continuous
        report['continuous']=continuous()
    if (RESULTS/'radius.json').exists():
        from tools.check_radius import verify as radius
        report['radius']=radius()
    if (RESULTS/'projection.json').exists():
        from tools.check_projection import verify as projection
        from tools.check_covers import verify as covers
        report['projection']=projection()
        report['covers']=covers()
    if (RESULTS/'tournament.json').exists():
        from tools.check_tournament import verify as tournament
        from tools.check_performance import verify as performance, display as timing_table
        report['tournament']=tournament()
        report['performance']=timing_table(performance())
        from tools.check_refinement import verify as refinement
        report['refinement']=refinement()
        from tools.check_turning import verify as turning
        report['turning']=turning()
        from tools.check_unheard import verify as unheard
        from tools.check_specificity import verify as specificity
        report['unheard']=unheard()
        report['specificity']=specificity()
    if (RESULTS/'enclosure.json').exists():
        from tools.check_enclosure import verify as enclosure
        report['enclosure']=enclosure()
    if (RESULTS/'choice.json').exists():
        from tools.check_choice import verify as choice
        report['choice']=choice()
    if (RESULTS/'allocation.json').exists():
        from tools.check_allocation import verify as allocation
        report['allocation']=allocation()
    if (RESULTS/'traffic.json').exists():
        data=read(RESULTS/'traffic.json')
        require(data['source_complete'],'incomplete archive for display')
        ag=data['aggregate']
        report['archive_check']=dict(positions=ag['positions'],members=ag['members'],
                aircraft=ag['aircraft'],support=data['supported_fraction_by_duration'],
                bytes=data['disk']['archive_bytes'],opened=data['disk']['opened_bytes'],
                verified=data['disk']['regional_tracks_verified'])
    bg=RESULTS/'background.json'
    if bg.exists():
        extra=read(bg)
        require(not extra['pilot'],'cannot publish pilot as an independent full day')
        report['background']={k:extra[k] for k in ('n','forecasts','policy')}
        report['sessions'].extend(casebook(read(RESULTS/'background-trials.json')))
        if (RESULTS/'background-long.json').exists():
            prolonged=read(RESULTS/'background-long.json')
            require(not prolonged['pilot'] and prolonged['samples']==extra['samples'],'archive mismatch')
            report['long_forecast']={k:prolonged[k] for k in ('n','forecasts','policy')}
            report['long_sessions']=casebook(read(RESULTS/'background-long-trials.json'))
    store(RESULTS/'study.json',report)


def ledger():
    rows=read(RESULTS/'trials.json')
    fields=['cohort','id','site','day','opportunities','eligible','inspections','discards','used',
        'answer','reason','error_m','area_km2','covered','false_confident','modes','wait_s','cpu_ms']
    selected=[r for r in rows if r['method']=='curve' and r['control']=='primary' and
              r['policy']=='uncertainty' and r['delay_s']==6]
    require(len(selected)==57,'complete schedule and virtual trial ledger required')
    with (RESULTS/'ledger.csv').open('w',newline='') as fp:
        out=csv.DictWriter(fp,fields,extrasaction='ignore',lineterminator='\n')
        out.writeheader()
        for r in selected:
            out.writerow({**r,"error_m":r["error_m"] if r["answer"] else None})
    print(len(selected),"constructed sessions, zero field results")


if __name__=="__main__":
    with offline():
        ledger()
        summarize()
