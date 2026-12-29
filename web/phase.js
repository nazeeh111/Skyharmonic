/* Frequency reassignment for a local, isolated line. Gaussian windows
   and their derivatives estimate phase speed at fixed observation times.
   This module has no trajectory, timing hint, or answer input. */
const SkyPhase=(()=>{
  "use strict"
  const rate=SkyMatch.rate,tau=2*Math.PI
  function gaussian(seconds){
    const sigma=seconds*rate,n=Math.ceil(5*sigma)
    const w=Float64Array.from({length:n*2+1},(_,j)=>Math.exp(-.5*((j-n)/sigma)**2))
    return {w,n,total:w.reduce((a,b)=>a+b,0),scale:rate/(tau*sigma*sigma)}
  }
  const first=gaussian(.014),fine=gaussian(.032)
  function measure(y,center,hz,{n,w,total,scale}){
    const omega=tau*hz/rate,x=Math.cos(omega),z=-Math.sin(omega)
    let re=0,im=0,tr=0,ti=0,energy=0,cr=Math.cos(n*omega),ci=Math.sin(n*omega)
    for(let i=0;i<w.length;i++){
      const k=i-n,sample=y[center+k],v=sample*w[i]
      re+=v*cr;im+=v*ci;tr+=k*v*cr;ti+=k*v*ci;energy+=v*sample
      const a=cr*x-ci*z
      ci=cr*z+ci*x;cr=a
    }
    const power=re*re+im*im
    const share=energy>0?Math.max(0,Math.min(1,2*power/(total*energy))):0
    return {hz:power>0?hz+scale*(ti*re-tr*im)/power:hz,share,
      amplitude:2*Math.sqrt(power)/total,rms:Math.sqrt(energy/total)}
  }
  function probe(y,p){
    const center=p.i*1024+1536
    if(!Number.isInteger(p.i)||p.i<0||center+fine.n>=y.length||
       !Number.isFinite(p.hz)||p.hz<=0||p.hz>=rate/2)throw Error("Pitch sample outside recording.")
    // The first Gaussian's Fourier standard deviation is 1/(2πσ).
    // Stay within two such widths, and avoid an octave jump at low pitch.
    const limit=Math.min(2/(tau*.014),.16*p.hz)
    const allowed=f=>Number.isFinite(f)&&Math.abs(f-p.hz)<=limit&&f>0&&f<rate/2
    let f=p.hz
    for(const window of [first,fine,fine]){
      const m=measure(y,center,f,window)
      if(!allowed(m.hz)||!m.share){
        const raw=measure(y,center,p.hz,fine)
        return {...raw,hz:p.hz,accepted:false}
      }
      f=m.hz
    }
    const m=measure(y,center,f,fine)
    return {...m,hz:f,accepted:true}
  }
  function refine(y,points){
    const estimates=points.map(p=>probe(y,p))
    const clean=estimates.filter(p=>p.accepted&&p.share>=.9).length
    const usable=points.length>=24&&clean>=.9*points.length
    return {estimates,clean,usable,points:points.map((p,j)=>{
      const m=estimates[j]
      return {i:p.i,hz:usable&&m.accepted&&m.share>=.8?m.hz:p.hz}
    })}
  }
  return {probe,refine}
})()
