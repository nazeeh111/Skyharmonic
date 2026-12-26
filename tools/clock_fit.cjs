// Fit a correction relative to a supplied, public reference time. This
// module has no geographic search. All bin positions are relative seconds.
"use strict"
const order=(path,length)=>path.slice().reverse().map(p=>({...p,i:length-1-p.i}))
function fit(path,ratios,offsets){
  if(path.length<24)return null
  const tone=path.map(p=>Math.log(p.hz))
  let best=null
  for(const k of offsets){
    let n=0,mean=0,m2=0
    for(let j=0;j<path.length;j++){
      const ratio=ratios[k+path[j].i]
      if(!(ratio>.5&&ratio<1.55))continue
      const d=tone[j]-Math.log(ratio)-mean
      n++;mean+=d/n;m2+=d*d*(1-1/n)
    }
    if(n<24||5*n<4*path.length)continue
    const rms=Math.sqrt(m2/n)
    if(!best||rms<best.rms)best={rms,k}
  }
  return best
}
function compare(trace,profiles,offsets,length){
  const reversed=order(trace.path,length)
  return profiles.map(({ratios,late})=>{
    const source=fit(trace.path,ratios,offsets)
    const reverse=fit(reversed,ratios,offsets)
    const wrong=fit(trace.path,late,offsets)
    const score=a=>a?-a.rms:-1000
    return [score(source),score(reverse),score(wrong),source?Math.abs(source.k/4-60):-1]
  })
}
module.exports={fit,order,compare}
