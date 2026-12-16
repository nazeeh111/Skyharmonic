"""Signal-only operations. Receives PCM, never a filename, identifier or GPS."""
from __future__ import annotations
import io, math, wave
from dataclasses import dataclass
import numpy as np
from scipy import signal, ndimage, optimize

from .common import require


def pcm(raw):
    """Decode bounded integer PCM using the SoundMap decoder (MIT). Discard tags."""
    with wave.open(io.BytesIO(raw),'rb') as w:
        n,width,channels,rate=w.getnframes(),w.getsampwidth(),w.getnchannels(),w.getframerate()
        require(1<=channels<=8 and 4000<=rate<=192000 and 0<n<=rate*300 and width in (1,2,3,4),
                'Expected a short PCM pass, up to five minutes.')
        require(n*channels*max(width,4)<=128*1024**2,"PCM exceeds the 128 MiB selection bound")
        samples=np.empty(n,dtype=np.float32)
        for start in range(0,n,8192):
            batch=samples[start:start+8192]
            buf=w.readframes(len(batch))
            require(len(buf)==len(batch)*channels*width,"Truncated PCM")
            if width==3:
                triplets=np.frombuffer(buf,dtype=np.uint8).reshape(-1,3).astype(np.int32)
                words=triplets[:,0] | (triplets[:,1]<<8) | (triplets[:,2]<<16)
                counts=(words^0x800000)-0x800000
            elif width==1:
                counts=np.frombuffer(buf,dtype=np.uint8).astype(np.int16)-128
            else:
                counts=np.frombuffer(buf,dtype=f'<i{width}')
            batch[:]=counts.reshape(-1,channels).mean(axis=1)/(2.**(8*width-1))
    return samples,rate


def canonical_pcm(samples,rate,output_rate=4096):
    """Band-limit and strip all possibly location-bearing RIFF chunks."""
    g=math.gcd(output_rate,rate)
    y=signal.resample_poly(samples,output_rate//g,rate//g) if rate!=output_rate else samples
    return np.asarray(y,np.float32)


def strip_wave(data):
    values,hz=pcm(data)
    y=canonical_pcm(values,hz)
    out=io.BytesIO()
    with wave.open(out,"wb") as w:
        w.setparams((1,2,4096,0,"NONE","NONE"))
        w.writeframes(np.clip(y*32768,-32768,32767).astype("<i2").tobytes())
    return out.getvalue()


@dataclass
class Spectrum:
    t: np.ndarray
    f: np.ndarray
    z: np.ndarray


def spectrum(y,rate=4096):
    y=canonical_pcm(y,rate)
    require(len(y)>=4096*4 and np.isfinite(y).all(),"No usable PCM")
    f,t,s=signal.stft(y,4096,window='hann',nperseg=3072,noverlap=2048,nfft=4096,boundary=None,padded=False)
    which=(f>=35)&(f<=1300)
    db=20*np.log10(1e-8+np.abs(s[which]))
    # Remove steady tones per bin and broadband gain per frame. A relative
    # score is useful for tracing frequency, never an absolute sound level.
    db-=np.median(db,axis=1,keepdims=True)
    db-=np.median(db,axis=0,keepdims=True)
    return Spectrum(t,f[which],np.clip(db/6,-4,8))


def matched_spectrum(sp,tone,limit=(70,980)):
    """Profile a constant source tone from dimensionless Doppler prediction."""
    ratio=np.asarray(tone,float)
    good=np.isfinite(ratio)&(ratio>.50)&(ratio<1.55)
    if good.mean()<.8:
        return None
    rows=sp.z[:,good]
    trial=np.arange(*limit,1.)
    grid=trial[:,None]*ratio[good][None,:]-sp.f[0]
    ii=np.rint(grid).astype(int)
    col=np.arange(good.sum())
    band=ndimage.maximum_filter1d(rows,size=5,axis=0)
    valid=(ii>=0)&(ii<band.shape[0])
    sample=np.where(valid,band[ii.clip(0,len(band)-1),col],0)
    flank=np.maximum(0.,(band[(ii-12).clip(0,len(band)-1),col]+band[(ii+12).clip(0,len(band)-1),col])*.5)
    scores=(sample-flank).mean(axis=1)
    i=int(np.argmax(scores))
    return dict(f0=float(trial[i]),score=round(float(scores[i]),5),
                support=round(float(np.mean(sample[i]>2)),4))


def retarded(track,times,c=340.,max_gap=40.):
    """Observed time = emission + range / c. Positions are local ENU metres."""
    track=np.asarray(track,float)
    t=track[:,0]
    require(len(t)>=3 and np.all(np.diff(t)>0),"Unordered track")
    xyz=track[:,1:]
    # Resample on short segments before differentiating the radial distance.
    # Taking a derivative of only the endpoint distances biases closest approach.
    velocity=np.zeros_like(xyz)
    # A distant point on the other side of an outage cannot change a
    # supported endpoint's radial velocity.
    for segment in np.split(np.arange(len(t)),np.flatnonzero(np.diff(t)>max_gap)+1):
        if len(segment)>1:
            velocity[segment]=np.gradient(xyz[segment],t[segment],axis=0)
    arrival=t+np.linalg.norm(xyz,axis=1)/c
    if np.any(np.diff(arrival)<=0):
        return np.full_like(times,np.nan,dtype=float)
    flat=np.asarray(times).ravel()
    idx=np.searchsorted(arrival,flat,side="right").clip(1,len(t)-1)
    a,b=idx-1,idx
    dt=t[b]-t[a]
    fraction=(flat-arrival[a])/(arrival[b]-arrival[a])
    for _ in range(3):
        pos=xyz[a]+(xyz[b]-xyz[a])*fraction[:,None]
        dist=np.maximum(1,np.linalg.norm(pos,axis=1))
        residual=t[a]+dt*fraction+dist/c-flat
        dydf=dt+np.sum((xyz[b]-xyz[a])*pos,axis=1)/(c*dist)
        fraction-=residual/np.maximum(dydf,dt*.15)
    vel=velocity[a]+(velocity[b]-velocity[a])*fraction[:,None]
    pos=xyz[a]+(xyz[b]-xyz[a])*fraction[:,None]
    dist=np.maximum(1,np.linalg.norm(pos,axis=1))
    radial=np.sum(vel*pos,axis=1)/dist
    ok=(fraction>=-1e-5)&(fraction<=1.00001)&(dt<=max_gap)&(np.abs(radial)<.92*c)
    return np.where(ok,c/(c+radial),np.nan).reshape(np.shape(times))


def curve_fit(track,t,f,offsets=None,speeds=(333.,340.,347.)):
    """Retain a clock profile and compare shapes after profiling out source tone."""
    if len(track)<3 or len(t)<15:
        return None
    offsets=np.arange(-30.,31.) if offsets is None else np.asarray(offsets)
    idx=np.round(np.linspace(0,len(t)-1,min(96,len(t)))).astype(int)
    times=np.asarray(t)[idx]
    logfreq=np.log(np.asarray(f)[idx])
    if not np.isfinite(logfreq).all():
        return None
    scores,tones,raw,coverage=[],[],[],[]
    for c in speeds:
        ratio=retarded(track,times[None,:]+offsets[:,None],c)
        mask=np.isfinite(ratio)
        count=mask.sum(axis=1)
        resid=logfreq[None,:]-np.log(ratio)
        mu=np.nansum(resid,axis=1)/np.maximum(1,count)
        error=np.nansum((resid-mu[:,None])**2,axis=1)/np.maximum(1,count)
        raw.append(np.sqrt(error))
        coverage.append(count/len(idx))
        scores.append(np.where(count>=.85*len(idx),np.sqrt(error)+.05*(1-count/len(idx)),np.inf))
        tones.append(np.exp(mu))
    scores=np.asarray(scores)
    row,col=np.unravel_index(np.argmin(scores),scores.shape)
    if not np.isfinite(scores[row,col]):return None
    err=float(scores[row,col])
    support=offsets[np.any(scores<=err+.005,axis=0)]
    return dict(loss=err,rms=float(raw[row][col]),support=float(coverage[row][col]),span=float(np.ptp(logfreq)),
                f0=float(tones[row][col]),clock=float(offsets[col]),c=float(speeds[row]),
                clock_span_s=float(support[-1]-support[0]),matched=bool(err<=.03 and np.ptp(logfreq)>.06))


@dataclass(frozen=True)
class Feature:
    lo: float
    hi: float
    center: float
    width: float
    velocity: float
    distance: float
    quality: float
    residual: float
    n: int


def detect(sp):
    """Trace a downward tonal ridge using only the spectrogram. No track input."""
    # Generous per-frame slopes, with a mild penalty for jumping bins. Track
    # in linear frequency for short, elevated propeller passes.
    z=sp.z[(sp.f>=55)&(sp.f<=950)]
    bins=sp.f[(sp.f>=55)&(sp.f<=950)]
    if len(sp.t)<48:return None
    z=np.maximum(z-.6,-1)
    prev=z[:,0].copy()
    parents=np.empty_like(z,dtype=np.int16)
    ix=np.arange(len(z))
    for j in range(1,len(sp.t)):
        shifts=np.arange(-2,11)
        prior=ix[None,:]+shifts[:,None]
        candidates=prev[prior.clip(0,len(z)-1)]-.14*np.abs(shifts[:,None])-.09*(shifts<0)[:,None]
        candidates[(prior<0)|(prior>=len(z))]=-np.inf
        best=prior[np.argmax(candidates,axis=0),ix]
        parents[:,j]=best
        prev=candidates.max(axis=0)+z[:,j]
    path=[int(np.argmax(prev))]
    for j in range(len(sp.t)-1,0,-1):
        path.append(int(parents[path[-1],j]))
    path=np.array(path[::-1])
    weights=z[path,np.arange(len(path))]
    good=weights>1.3
    if good.mean()<.23 or good.sum()<18:return None
    t=sp.t[good]
    hz=bins[path[good]]
    hi,lo=np.percentile(hz,[90,10])
    if hi<1.055*lo:return None
    # A subsonic constant-speed pass expressed in arrival time. t0 is the
    # emission time at closest approach, R is slant range at that time.
    def model(par):
        f0,v,r,t0=par
        b=v/340
        tau=t-t0
        u=(tau-np.sqrt((b*tau)**2+(1-b*b)*(r/340)**2))/(1-b*b)
        return f0/(1+(v*v*u)/(340*np.hypot(r,v*u)))
    mid=2*hi*lo/(hi+lo)
    start=[mid,np.clip(340*(hi-lo)/(hi+lo),35,205),1300,float(t[np.argmin(abs(hz-mid))])-4]
    solution=optimize.least_squares(lambda p:np.log(model(p)/hz)*100,start,
        bounds=([40,20,80,t.min()-15],[1200,260,12000,t.max()+5]),loss='soft_l1',f_scale=.7,max_nfev=80)
    f0,v,r,t0=solution.x
    err=float(np.median(np.abs(solution.fun)))
    if (not solution.success or err>2.5 or t0+r/340<t.min()+1 or
        t0+r/340>t.max()-1 or r<100 or r>11500 or v>=259):return None
    return Feature(float(lo),float(hi),float(t0+r/340),float(r/v),float(v),float(r),
                   float(good.mean()),err,int(good.sum()))
