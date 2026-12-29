"""A frequency-scale comparison from pairs of spectrogram frames.

Signal-only arithmetic. No network, identifiers, paths, fitting, acceptance
thresholds, archives or metadata are used here. See docs/spectrum-design.md.
"""
from dataclasses import dataclass
import numpy as np
from scipy import ndimage,signal

from .common import require

RATE=4096
FRAMES=94
BINS=256
OCTAVES=4
LAGS=(4,8,16,32,64)
FREQUENCIES=81.25*2.**(np.arange(OCTAVES*BINS)/BINS)


def frame_magnitudes(y):
    require(y.shape==(24*RATE,) and np.isfinite(y).all(),'a 24 s central clip is required')
    f,t,s=signal.stft(y.astype(float),fs=RATE,window='hann',nperseg=3072,noverlap=2048,
                      nfft=RATE,boundary=None,padded=False)
    require(np.array_equal(t,.375+np.arange(FRAMES)*.25) and np.array_equal(f,np.arange(2049)),
            'spectral timebase changed')
    magnitude=np.abs(s)
    floor=np.maximum(1e-12,1e-5*magnitude.max(axis=0))
    z=20*np.log10(np.maximum(floor,magnitude))
    db=np.asarray([np.interp(FREQUENCIES,f,row) for row in z.T])
    return db,20*np.log10(floor)


def whiten(db,floor=None):
    """Per-band normalization before frame selection. Silent residuals stay zero."""
    require(db.ndim==2 and len(db)==FRAMES and np.isfinite(db).all(),'invalid log spectrum')
    z=db-np.median(db,axis=0)
    z=np.clip((z-np.median(z,axis=1)[:,None])/6,0,4)
    z-=ndimage.gaussian_filter1d(z,sigma=12,axis=1,mode='reflect')
    norm=np.linalg.norm(z,axis=1,keepdims=True)
    active=norm>1e-12
    if floor is not None:active&=(db.max(axis=1)>floor+1e-10)[:,None]
    return np.divide(z,norm,out=np.zeros_like(z),where=active)


def pairs(size):
    require(24<=size<=FRAMES,'too few or too many retained frames')
    left,right=zip(*[(j,j+d) for d in LAGS for j in range(size-d)])
    return np.array(left),np.array(right)


def correlate(frames,left,right):
    """Column k in physical order corresponds to lag k - width + 1."""
    n=frames.shape[1]
    ft=np.fft.rfft(frames,n=2*n,axis=1)
    cross=np.fft.irfft(ft[left].conj()*ft[right],n=2*n,axis=1)
    return np.concatenate((cross[:,n+1:],cross[:,:n]),axis=1)


def at_lags(table,lag):
    """One lag per pair. Interpolate to zero outside the last sample."""
    width=(table.shape[1]+1)//2
    require(table.shape[1]==2*width-1 and lag.shape[-1]==len(table) and np.isfinite(lag).all(),
            'invalid spectral lag or shape')
    padded=np.pad(table,((0,0),(1,1)))
    where=np.clip(lag+width,0,2*width)
    ix=where.astype(np.int32)
    blend=where-ix
    ix=np.minimum(ix,2*width-1)
    rows=np.arange(len(table))
    out=padded[rows,ix]+blend*(padded[rows,ix+1]-padded[rows,ix])
    return np.where(where>=2*width,0.,out)


@dataclass(frozen=True)
class Comparisons:
    left: np.ndarray
    right: np.ndarray
    full: np.ndarray
    upper: np.ndarray

    @classmethod
    def from_clip(cls,y,indices):
        require(indices.ndim==1 and np.issubdtype(indices.dtype,np.integer) and
                len(indices)>=24 and indices[0]>=0 and indices[-1]<FRAMES and
                np.all(np.diff(indices)>0),'unordered retained frames')
        db,floor=frame_magnitudes(y)
        left,right=pairs(len(indices))
        def table(band):
            return correlate(whiten(band,floor)[indices],left,right)
        return cls(left,right,table(db),table(db[:,-BINS:]))

    def statistics(self,log2_factors):
        """Return the unsigned full correlation and two signed differences."""
        require(np.isfinite(log2_factors).all() and log2_factors.ndim==2 and
                log2_factors.shape[-1]==self.right.max()+1,'invalid motion profile')
        out=np.zeros((len(log2_factors),3))
        for j in range(0,len(out),128):
            p=log2_factors[j:j+128]
            delta=(p[:,self.right]-p[:,self.left])*BINS
            before=at_lags(self.full,delta)
            full=before-at_lags(self.full,-delta)
            high=at_lags(self.upper,delta)-at_lags(self.upper,-delta)
            out[j:j+len(p)]=np.column_stack([a.mean(axis=1) for a in (before,full,high)])
        require((np.abs(out)<=np.array([1,2,2])+1e-10).all(),'unnormalized scale correlation')
        return out


def comparison(table,doppler,pitch):
    """Preserve the exact support and pitch feature of the earlier daily fit."""
    require(doppler.ndim==3 and pitch.shape==(doppler.shape[2],) and
            np.isfinite(pitch).all() and np.all(pitch>0),'missing positive pitch')
    valid=(np.isfinite(doppler)&(doppler>.5)&(doppler<1.55)).all(axis=2)
    out=np.full((*valid.shape,4),np.nan)
    if not valid.any():return out
    d=doppler[valid]
    rms=np.std(np.log(pitch/d),axis=1)
    values=table.statistics(np.log2(d))
    out[valid]=np.column_stack((np.log1p(rms/.005),np.logaddexp(0.,-values/.02)))
    require(np.array_equal(np.isfinite(out).all(axis=2),valid) and
            np.abs(out[valid]).max()<1e3,'invalid features')
    return out
