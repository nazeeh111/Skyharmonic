"""Offline independent fits on checksum-pinned, publisher-selected points."""
from __future__ import annotations
import csv
import hashlib
import io
import math
import os
import zipfile
import numpy as np
from scipy.optimize import least_squares
from .common import RESULTS,SOURCES,require,filehash,stamp,med,quantile,store,offline
from .figures import table,curves,DIGESTS,GRAPHS
from .pathak import ALT_DIGEST,AW

CS=340.


def validate(overlap,rows):
    """Compare all available original UTC series, never just the first row."""
    path=SOURCES/'alt/pathak-alt.zip'
    require(filehash(path)==ALT_DIGEST,'unexpected validation subset')
    pins={r['kml_sha256']:r['case'] for r in csv.DictReader((AW/'results/livermore/fit_passes.csv').read_text().splitlines())}
    keys={r['case']:k for k,r in rows.items()}
    sec=[];hz=[];seen=set()
    with zipfile.ZipFile(path) as archive:
        for member in archive.namelist():
            if '/examples/pathak_' not in member or not member.endswith('/frequency_vs_time_used.csv'):continue
            folder=member.rsplit('/',1)[0]
            tracks=[s for s in archive.namelist() if s.startswith(folder+'/') and s.lower().endswith('.kml')]
            require(len(tracks)==1,'ambiguous reference')
            key=keys[pins[hashlib.sha256(archive.read(tracks[0])).hexdigest()]]
            require(key not in seen,'duplicate validation file')
            seen.add(key)
            t,f=overlap[key]
            s=stamp(rows[key]['received_start_utc'])
            points=csv.DictReader(io.StringIO(archive.read(member).decode('utf-8-sig')))
            for tt,ff,row in zip(t,f,points,strict=True):
                sec.append(abs(tt-(stamp(row['time_utc'])-s)))
                hz.append(abs(ff-float(row['frequency_hz'])))
    require(len(seen)==12 and len(sec)==len(hz)==3763,'incomplete validation')
    require(max(sec)<.001 and max(hz)<.001,'figure data not consistent with the original measurements')
    return dict(curves=len(seen),points=len(sec),max_s=round(max(sec),9),max_hz=round(max(hz),9),
                median_s=round(float(np.median(sec)),9),median_hz=round(float(np.median(hz)),9))


def predict(t,f0,v,r,tc,*,travel=True):
    """tc is reception of the tone emitted at closest approach.

    Use the subsonic solution of the arrival-time quadratic.
    Instantaneous ablation sets emission = arrival.
    """
    t=np.asarray(t,dtype=float)
    if travel:
        tau=(t-tc)+r/CS
        beta=v/CS
        u=(tau-np.hypot(beta*tau,math.sqrt(1-beta*beta)*r/CS))/(1-beta*beta)
    else:u=t-tc
    return f0/(1+(v**2/CS)*u/np.hypot(r,v*u))


def refit(t,hz,*,travel=True):
    """No flight or researcher-fitted input is accepted in this optimizer."""
    t=np.asarray(t,dtype=float)
    hz=np.asarray(hz,dtype=float)
    require(len(t)>=24 and len(t)==len(hz) and np.isfinite(hz).all() and np.all(hz>0)
            and np.all(np.diff(t)>0),'invalid frequency panel')
    n=max(3,round(.05*len(t)))
    hi,lo=np.median(hz[:n]),np.median(hz[-n:])
    if hi<=lo:return None
    center=2*hi*lo/(hi+lo)
    velocity=np.clip(CS*(hi-lo)/(hi+lo),18,220)
    length=float(t[-1]-t[0])
    anchor=t[np.argmin(abs(hz-center))]
    # Identical initial conditions in the instantaneous and retarded models.
    candidates=[]
    for k in (.12,.42):
        start=[center,velocity,np.clip(velocity*length*k,80,18000),anchor]
        def residual(par):
            return predict(t,*par,travel=travel)-hz
        out=least_squares(residual,start,bounds=([10,5,20,t[0]-length],[3000,295,40000,t[-1]+length]),
                          x_scale='jac',max_nfev=160,ftol=1e-10,gtol=1e-10,xtol=1e-10)
        if out.success and np.isfinite(out.x).all():candidates.append(out)
    if not candidates:return None
    best=min(candidates,key=lambda it:it.cost)
    return dict(par=best.x.tolist(),rms_hz=float(np.sqrt(np.mean(best.fun**2))),
                bounded=bool(np.any(best.active_mask)))


def score_one(t,hz,reference):
    t=np.asarray(t)
    hz=np.asarray(hz)
    valid=(t>=t[0]+.4*np.ptp(t))&(t<=t[0]+.6*np.ptp(t))
    require(valid.sum()>0 and (~valid).sum()>=24,'empty middle block')
    def rmse(y):
        return round(float(np.sqrt(np.mean((hz[valid]-y)**2))),6)
    summary={'points':len(t),'held_points':int(valid.sum()),'constant_hz':rmse(hz[~valid].mean())}
    for name,travel in [('propagation',True),('instant',False)]:
        fit=refit(t,hz,travel=travel)
        train=refit(t[~valid],hz[~valid],travel=travel)
        item={'fit':fit is not None,'holdout_fit':train is not None}
        if fit:
            _,velocity,slant,_=fit['par']
            item.update(on_bound=fit['bounded'],rms_hz=round(fit['rms_hz'],6),
                       speed_ape=round(100*abs(velocity*3.6/float(reference['V_ADSB_median_kmh'])-1),5),
                       slant_ape=round(100*abs(slant/float(reference['R_ADSB_m'])-1),5))
            if travel:
                item.update(speed_difference_kmh=round(abs(3.6*velocity-float(reference['MII_V_kmh'])),6),
                            slant_difference_m=round(abs(slant-float(reference['MII_Rmin_m'])),6),
                            rms_difference_hz=round(abs(fit['rms_hz']-float(reference['MII_RMSE_Hz'])),6))
        if train:
            item['holdout_rms_hz']=rmse(predict(t[valid],*train['par'],travel=travel))
            item['holdout_bound']=train['bounded']
        summary[name]=item
    return summary


def summarize(series,source):
    report=dict(digest=DIGESTS[GRAPHS],source='Zenodo 24075029, vector plots of selected frequency points',
                extraction=validate(series,source),cases=[],sound_speed_m_s=CS,
                holdout='Middle 20 percent of elapsed time in each plot, inclusive. No waveform redetection.')
    for i,key in enumerate(sorted(source,key=lambda k:stamp(source[k]['audio_start_utc']))):
        a=score_one(*series[key],source[key])
        a['id']=f'Z{i+1:02d}'
        report['cases'].append(a)
        print('Refit',i+1,flush=True)
    data=report['cases']
    report.update(n=len(data),points=sum(x['points'] for x in data),held_points=sum(x['held_points'] for x in data),
                  constant_median_hz=med(x['constant_hz'] for x in data))
    for key in ('instant','propagation'):
        arms=[r[key] for r in data]
        info=dict(fit=sum(x['fit'] for x in arms),holdout_fit=sum(x['holdout_fit'] for x in arms),
                  bounded=sum(x.get('on_bound',False) for x in arms),
                  holdout_bounded=sum(x.get('holdout_bound',False) for x in arms))
        cols=['speed_ape','slant_ape','rms_hz','holdout_rms_hz']
        if key=='propagation':cols+=['speed_difference_kmh','slant_difference_m','rms_difference_hz']
        for col in cols:
            xs=[x[col] for x in arms if col in x]
            info[col]=dict(n=len(xs),median=med(xs),p90=quantile(xs,.9),maximum=max(xs) if xs else None)
        report[key]=info
    pairs=[x for x in data if all(x[k]['holdout_fit'] for k in ('instant','propagation'))]
    report.update(n_paired=len(pairs),lower_rms_propagation=sum(x['propagation']['holdout_rms_hz']<x['instant']['holdout_rms_hz'] for x in pairs),
                  lower_than_constant=sum(x['propagation']['holdout_rms_hz']<x['constant_hz'] for x in pairs))
    return report


def run():
    data=summarize(curves(),table())
    store(RESULTS/'refit.json',data)
    print({k:v for k,v in data.items() if k!='cases'})


if __name__=='__main__':
    os.umask(0o077)
    with offline():run()
