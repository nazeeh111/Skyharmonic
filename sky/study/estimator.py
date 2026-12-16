"""Grid likelihood for a declared 20 km square, with a shared uncertain clock.

All inputs are metric, local, independently prepared and identity-free. No
network, GPS, lookup, free text or arbitrary media interface is used here.
"""
from __future__ import annotations
from dataclasses import dataclass,asdict
import math
import numpy as np
from scipy import special, ndimage
from .common import require,num

MAX=10000.
GRID=160
STEP=2*MAX/GRID
CELL_AREA=(STEP/1000)**2
AXIS=(np.arange(GRID)+.5)*STEP-MAX
X,Y=(a.ravel() for a in np.meshgrid(AXIS,AXIS))
CLOCK=30.
SPEEDS=(333.,340.,347.)
LEVEL=.90
LABELS={'next':'Next pass','geometry':'Geometry','uncertainty':'Uncertainty','all':'All passes'}


@dataclass(frozen=True)
class Forecast:
    # Track crosses its nearest point to the box center at tc. Signed cross
    # offset b is measured along the normal (-uy,ux).
    tag: int
    received: float
    sent: float
    commit: float
    complete: float
    tc: float
    ux: float
    uy: float
    b: float
    height: float
    speed: float

    def __post_init__(self):
        require(all(num(a,-1e6,1e6) for a in asdict(self).values()),'non-finite flight prediction')
        require(self.received>=self.sent and self.commit<self.complete and self.commit<=self.tc<=self.complete,'arrival order')
        require(10<self.speed<315 and abs(self.ux**2+self.uy**2-1)<1e-4 and self.height>0,'invalid trajectory')


@dataclass(frozen=True)
class Reading:
    arrival: float
    speed: float
    slant: float
    valid: bool=True
    sigma_time: float=1.8

    def __post_init__(self):
        require(num(self.arrival,-1e5,1e5) and num(self.speed,1,600) and num(self.slant,1,200000)
                and num(self.sigma_time,.25,10) and type(self.valid)==bool,'bad observation')


def xy(k):
    return [float(X[k]),float(Y[k])]


def cell(x,y):
    require(num(x,-MAX,MAX) and num(y,-MAX,MAX),'outside declared region')
    return min(GRID-1,int((y+MAX)//STEP))*GRID+min(GRID-1,int((x+MAX)//STEP))


def terms(f,x=X,y=Y):
    along=f.ux*x+f.uy*y
    across=-f.uy*x+f.ux*y-f.b
    return f.tc+along/f.speed, np.hypot(across,f.height)


def region(prob,level=LEVEL):
    # Sort in row order for deterministic resolution of numerical ties. Include
    # ties to avoid breaking mirror symmetry merely through the grid order.
    order=np.argsort(-prob,kind="stable")
    cutoff=prob[order[min(len(order)-1,np.searchsorted(prob[order].cumsum(),level))]]
    return prob>=cutoff*(1-1e-12)


def components(w,inside):
    labels,n=ndimage.label(inside.reshape(GRID,GRID),structure=np.ones((3,3),int))
    labels=labels.ravel()
    out=[]
    for j in range(1,n+1):
        idx=np.where(labels==j)[0]
        peak=int(idx[np.argmax(w[idx])])
        out.append(dict(mass=round(float(w[idx].sum()),6),peak_m=xy(peak),
                        area_km2=round(len(idx)*CELL_AREA,6)))
    return sorted(out,key=lambda q:-q['mass'])


def availability_audit(rows):
    """Adapted from Cascade availability_audit (MIT). No future reports."""
    for r in rows:
        require(0<=r['decision']<=r['complete']<=2700,'outside budget')
        require(r['sent']<=r['received']<=r['decision'],'report after cutoff')
        require(r['latest_input']<=r['decision'],'future report in selection')
        require(r['quality_known']>=r['decision'] and r['quality_known']==r['complete'],'premature audio inspection')


class Belief:
    """A joint location surface, integrating the nuisance clock analytically."""
    def __init__(self,method="curve"):
        require(method in ("traffic","time","endpoint","curve","chance"),"unknown observation model")
        self.method=method
        self.w=np.full(X.size,1/X.size)
        self.static=np.zeros_like(X)
        self.a=0.
        self.b=np.zeros((len(SPEEDS),X.size))
        self.d=np.zeros_like(self.b)
        self.delta=np.zeros_like(X)
        self.sigma_clock=CLOCK/math.sqrt(3.)
        self.used=0
        self.rejected=0
        self.bad=False
        self.log_evidence=0.
        self.reference=0.
        self.work=0

    def add(self,f,reading):
        # Inspection quality is charged before this function. The traffic
        # baseline deliberately ignores signal quality and event time.
        if self.method=="chance":
            self.used+=1
            return True
        if self.method=="traffic":
            _,r=terms(f)
            self.static-=.5*(r/3500)**2
            self.w=np.exp(self.static-special.logsumexp(self.static))
            self.used+=1
            self.work+=len(X)
            return True
        if not reading or not reading.valid:
            self.rejected+=1
            return False
        timed=self.method=="time"
        noise=.34 if self.method=="endpoint" else .195
        speed_error=math.log(reading.speed/f.speed)
        if not timed and abs(speed_error)>max(.45,2.1*noise):
            self.rejected+=1
            return False
        if abs(reading.arrival-f.tc)>math.sqrt(2)*MAX/f.speed+CLOCK+100:
            self.rejected+=1
            return False
        predicted,r=terms(f)
        self.work+=X.size*len(SPEEDS)
        # Timestamp-only is a strong oracle baseline given identical event times.
        if not timed:
            sigma=np.hypot(160,noise*r)
            self.static+=-.5*((reading.slant-r)/sigma)**2-np.log(sigma)
            self.reference+=math.log(8500.)
        var=reading.sigma_time**2+.75**2
        dt=reading.arrival-predicted[None,:]-r[None,:]/np.array(SPEEDS)[:,None]
        self.a+=1./var
        self.b+=dt/var
        self.d+=dt*dt/var
        self.reference+=math.log(420./math.sqrt(2*math.pi*var))
        mu=self.b/self.a
        sd=1/math.sqrt(self.a)
        # Complete the square and retain only integrals over [-30,30].
        # Subtract tails in the better-conditioned half of the normal CDF.
        abs_mu=np.abs(mu)
        z=special.ndtr((CLOCK-abs_mu)/sd)-special.ndtr((-CLOCK-abs_mu)/sd)
        lp=-.5*np.maximum(0,self.d-self.b*mu)+math.log(sd*math.sqrt(2*math.pi)/(2*CLOCK))
        lp+=np.log(np.maximum(z,1e-300))
        joint=self.static+special.logsumexp(lp,axis=0)-math.log(len(SPEEDS))
        norm=special.logsumexp(joint)
        self.log_evidence=float(norm-math.log(X.size)+self.reference)
        self.bad=bool(self.log_evidence<-2 or np.max(z)<1e-18)
        self.w=np.exp(joint-norm)
        self.delta=np.clip((mu*np.exp(lp-special.logsumexp(lp,axis=0))).sum(axis=0),-CLOCK,CLOCK)
        self.sigma_clock=sd
        self.used+=1
        return True

    def forecast_gain(self,f):
        """Information proxy from predictive variance, before admitting sound."""
        # Deterministic equal-mass quadrature over the current distribution.
        idx=np.searchsorted(np.cumsum(self.w),(np.arange(256)+.5)/256).clip(0,len(X)-1)
        t,r=terms(f,X[idx],Y[idx])
        a=t+r/340+self.delta[idx]
        b=np.log(r)
        a=(a-a.mean())/max(1.8,self.sigma_clock)
        b=(b-b.mean())/.22
        a2=np.mean(a*a)
        b2=np.mean(b*b)
        cross=np.mean(a*b)
        return .5*math.log(max(1,(1+a2)*(1+b2)-cross*cross))-.5*(f.height/5500)**2

    def result(self,area_limit=12.):
        if not self.used:
            return dict(answer=False,reason="no usable observation",used=0,area_km2=None,
                        score=-1e6,work=self.work,alternatives=[],point=None,clock_s=None)
        mask=region(self.w)
        alts=components(self.w,mask)
        area=float(mask.sum()*CELL_AREA)
        idx=int(self.w.argmax())
        # Posterior concentration in a 1 km disc is separate from region mass.
        local=(X-X[idx])**2+(Y-Y[idx])**2<=1000.**2
        concentration=float(self.w[local].sum())
        score=concentration-.001*area-.5*self.bad
        reason="accepted"
        if self.bad:reason="inconsistent observations"
        elif len(alts)>1 and alts[1]['mass']>=.15:reason="competing regions"
        elif area>area_limit or concentration<.5:reason="insufficient precision"
        return dict(answer=reason=="accepted",reason=reason,used=self.used,work=self.work,
                    alternatives=alts,area_km2=round(area,6),point=xy(idx),
                    clock_s=round(float(self.delta[idx]),3) if self.a else None,
                    concentration=round(concentration,5),score=round(float(score),8),
                    evidence=round(float(self.log_evidence),5))
