/* An independent fit on the two OUTSIDE sections of one selected pass.
   The fitter never receives the middle samples or the full-pass solution.
   The window choice can itself use the whole file. This is a diagnostic. */
const SkyForecast=(()=>{
  "use strict"
  const M=SkyMatch, hop=M.rate/4
  const requireFit=(ok,msg)=>{if(!ok)throw Error(msg)}
  function split(y){
    requireFit(y instanceof Float32Array&&y.length>=18*M.rate&&y.length<=120.001*M.rate,
      "Choose a pass lasting 18 to 120 seconds for this check.")
    const a=Math.floor(y.length/(3*hop)),b=Math.ceil(y.length*2/(3*hop))
    // Separate copies with empty 250 ms guards. No straddling STFT frame,
    // resampler transition, audio tag or reference prediction is supplied.
    return {outside:{left:y.slice(0,(a-1)*hop),right:y.slice((b+1)*hop),start:a/4,end:b/4},
      hidden:y.slice(a*hop,b*hop)}
  }
  function training(outside){
    const {left,right,start,end}=outside
    requireFit(Number.isInteger(start*4)&&Number.isInteger(end*4)&&left.length===(start*4-1)*hop&&
      start>=5&&start<end&&end<=81&&right.length<=41*M.rate&&right.length>=5*M.rate,"Invalid test cuts.")
    const first=M.powers(left),last=M.powers(right)
    const rightIndex=end*4+1
    M.whiten(first.concat(last))
    const blank=new Float32Array(first[0].length)
    const frames=first.concat(Array(rightIndex-first.length).fill(blank),last)
    const trace=M.trace(frames)
    const n=trace.path.filter(p=>p.t<start).length
    if(n<8||trace.path.length-n<8)trace.reason="Too little pitch on one side of the hidden section."
    return {start,end,trace,leftCount:n,rightCount:trace.path.length-n,
      times:Array.from({length:4*(end-start)-2},(_,i)=>start+.375+i/4)}
  }
  // Orthogonalize monomials on the observed timestamps. Evaluate the
  // resulting basis at the missing times, without fitting the hidden signal.
  function smooth(path,times,degree=3){
    const t0=path[0].t,span=path.at(-1).t-t0
    const t=path.map(p=>p.t).concat(times).map(x=>2*(x-t0)/span-1)
    const residual=path.map(p=>Math.log(p.hz)),f=times.map(()=>0),basis=[]
    const n=path.length
    function project(u,v){
      let a=0,b=0
      for(let i=0;i<n;i++){a+=u[i]*v[i];b+=v[i]*v[i]}
      return a/b
    }
    for(let k=0;k<=degree;k++){
      const col=t.map(x=>x**k)
      for(const v of basis){
        const r=project(col,v)
        for(let j=0;j<t.length;j++)col[j]-=v[j]*r
      }
      basis.push(col)
      const r=project(residual,col)
      for(let i=0;i<n;i++)residual[i]-=col[i]*r
      for(let i=0;i<f.length;i++)f[i]+=col[n+i]*r
    }
    return f.map(Math.exp)
  }
  function range(hz){
    const center=Math.round(hz),w=Math.max(2,Math.round(.015*hz))
    return {center,w,valid:hz>=55&&center-5*w>0&&center+5*w<1350}
  }
  // Raw spectral evidence in a narrow band, compared with equal-width
  // sidebands. No unobserved or out-of-band frame counts as a hit.
  function measure(row,hz){
    const {center,w,valid}=range(hz)
    if(!valid)return null
    function peak(k){
      let v=-Infinity
      for(let j=k-w;j<=k+w;j++)v=Math.max(v,row[j])
      return v
    }
    const lift=peak(center)-.5*(peak(center-4*w)+peak(center+4*w))
    return {lift,hit:lift>=6}
  }
  function score(frames,curve){
    requireFit(frames.length===curve.length,"Test timing mismatch.")
    const points=frames.map((row,i)=>measure(row,curve[i]))
    const hits=points.reduce((s,x)=>s+Number(!!x?.hit),0)
    return {valid:points.filter(Boolean).length,hits,total:points.length,
      fraction:hits/points.length,mask:points.map(x=>x===null?-1:Number(x.hit))}
  }
  function verdict(hits,smooth,total){
    return hits*2<total?"weak":20*(hits-smooth)>=3*total?"ahead":"ambiguous"
  }
  function evaluate(model,hidden){
    if(model.reason)return model
    const frames=M.powers(hidden)
    const test=score(frames,model.flight),control=score(frames,model.bend)
    const valid=Math.min(test.valid,control.valid)>=.9*frames.length
    // The 15 percentage point threshold is inclusive. Integer counts
    // avoid rounding a difference such as (23/40 - 17/40) below .15.
    const state=!valid?"range":verdict(test.hits,control.hits,test.total)
    return {test,control,state}
  }
  async function fit(outside,tracks,progress=async()=>{}){
    const {start,end,trace,times,leftCount,rightCount}=training(outside)
    const base={start,end,leftCount,rightCount}
    if(trace.reason)return {...base,reason:trace.reason}
    if(!tracks?.length)return {...base,reason:"No candidate tracks for the selected window."}
    const result=await M.rank(trace,tracks,progress)
    if(result.reason)return {...base,reason:result.reason}
    const {id,best}=result.matches[0]
    const flight=times.map(t=>M.soundAt(tracks[id],best,t)?.hz)
    if(!flight.every(hz=>Number.isFinite(hz)&&hz>0))return {...base,reason:"A gap in the flight path crosses the hidden section."}
    // Reuse the frozen fit for a secondary multi-peak comparison. These
    // ratios never enter the single-curve grade or the location search.
    const n=Math.floor(outside.right.length/hop)+end*4-1
    const shift=4*(best.offset+30),curve=new Float64Array(n+240)
    M.prediction(M.prepare(tracks[id]),best.x,best.y,best.c,curve,4,.375)
    const ratios=Array.from(curve.subarray(shift,shift+n),v=>Number.isFinite(v)?Math.exp(v):0)
    return {...base,id,times,flight,bend:smooth(trace.path,times),area:result.all.area,ratios}
  }
  return {split,training,smooth,fit,measure,score,evaluate,verdict}
})()
