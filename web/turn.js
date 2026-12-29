/* Synthetic orientation experiment. Each alternative has its own
   unknown tone. Compare the shape of the curves at identical times. */
const SkyTurn=(()=>{
  "use strict"
  const T=SkyTwins,speeds=[333,340,347],frames=222
  let cache=null
  function profile(f,p,c){
    const v=Math.hypot(f.u,f.v),beta=v/c,k=1-beta*beta
    const near=24+(p.x*f.u+p.y*f.v)/(v*v)-p.offset
    const h2=f.h*f.h+((p.x*f.v-p.y*f.u)/v)**2
    return Float64Array.from({length:frames},(_,i)=>{
      const z=.375+i/4-near
      return (1-beta*z/Math.sqrt(z*z+k*h2/(v*v)))/k
    })
  }
  function pair(a,b){
    let high=-Infinity,low=Infinity,peak=0
    for(let j=0;j<frames;j++){
      const r=Math.log(a[j]/b[j])
      high=Math.max(high,r);low=Math.min(low,r)
      peak=Math.max(peak,Math.abs(a[j]-b[j]))
    }
    return {common:high-low<1e-12?0:Math.tanh((high-low)/4),peak}
  }
  function score(turn){
    const f=T.flights(turn)[2]
    const [a,b]=T.positions.map(p=>speeds.map(c=>profile(f,p,c)))
    const fixed=a.map((v,j)=>pair(v,b[j]))
    const flexible=Math.min(...a.flatMap(u=>b.map(v=>pair(u,v).common)))
    return {turn,flexible,nominal:fixed[1].common,peak:fixed[1].peak*f.hz,
      relevant:fixed.map(p=>p.common)}
  }
  function scan(){
    if(cache)return cache
    const rows=Array.from({length:181},(_,i)=>score(i))
    const max=f=>rows.reduce((best,r)=>f(r)>f(best)?r:best)
    cache={rows,nominal:max(r=>r.nominal),flexible:max(r=>r.flexible),peak:max(r=>r.peak),
      fixed:speeds.map((_,j)=>max(r=>r.relevant[j]))}
    return cache
  }
  return {profile,pair,score,scan}
})()
