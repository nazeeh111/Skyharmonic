/* A common clock offset is shared by all samples. Search the exact
   breakpoints of the closed two-second tolerance on the one-second grid. */
const SkyReference=(()=>{
  "use strict"
  const check=ok=>{if(!ok)throw Error("Invalid clock-weight comparison.")}
  const bounded=x=>Math.min(1,Math.max(0,x))
  function validate(a,d){
    check(a.length===61&&a.every(x=>Number.isFinite(x)&&x>=0)&&
      a.reduce((t,v)=>t+v,0)<=1+1e-8&&Number.isFinite(d)&&d>=0&&d<=6)
  }
  function cover(hist,low,high){
    let w=0
    for(let k=Math.max(-30,low);k<=Math.min(30,high);k++)w+=hist[k+30]
    return bounded(w)
  }
  function fixed(hist,t,d){
    // For d>0 and u in (j,j+1), exactly j-1,...,j+2 are in range.
    // Integer u covers both adjacent cells. Only open cells can bind.
    if(!d)return cover(hist,Math.ceil(t-2),Math.floor(t+2))
    const first=Math.floor(t-d),last=Math.ceil(t+d)-1
    let common=1
    for(let j=first;j<=last;j++)common=Math.min(common,cover(hist,j-1,j+2))
    return common
  }
  function best(hist,d,anchor){
    validate(hist,d)
    check(Number.isFinite(anchor)&&Math.abs(anchor)<=30)
    const length=Math.ceil(2*d)
    let value=-1,offset=null
    // A segment of length 2d crosses at least ceil(2d) adjacent open
    // cells. Their midpoint attains the same bound or a higher one.
    for(let j=Math.ceil(-30-length/2);j<=Math.floor(30-length/2);j++){
      const t=j+length/2
      const w=fixed(hist,t,d)
      if(w>value||w===value&&Math.abs(t-anchor)<Math.abs(offset-anchor)){
        value=w;offset=t
      }
    }
    return {value,offset}
  }
  function evaluate(times,inside,d,anchor){
    const here=best(inside,d,anchor),any=best(times,d,anchor)
    check(inside.every((v,i)=>v<=times[i]+1e-9))
    const ceiling=1/Math.max(1,Math.ceil(d/2))
    check(here.value<=any.value+1e-8&&any.value<=ceiling+1e-8)
    return {here,any,ceiling,original:fixed(inside,anchor,d)}
  }
  return {evaluate,best,fixed}
})()
