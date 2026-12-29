/* Interactive version of the independent turning-flight comparison.
   The builder includes the unchanged trajectory and interpolation functions. */
const SkyTurning=(()=>{
  "use strict"
  const M=SkyMatch
  const assert=ok=>{if(!ok)throw Error("Could not reconstruct the simulated flight.")}
  const cases=/* simulated turns */[]
  /* generated arcs */
  function smoothFit(items,fits,phase){
    if(!phase||!fits.every(Boolean))return null
    let details=null
    // Preserve the experiment's complete decision, retaining the numerical
    // details for display only if the unchanged proposal passes its checks.
    const R={assignment:SkyRefine.assignment,polish(...args){details=SkyRefine.polish(...args);return details}}
    /* smoother comparison */
    if(!proposal(items,{phase,base:{point:phase.start},paths:fits.map(v=>v.id)}))return null
    return details
  }
  function unpack(entries,n,Type){
    const a=new Type(n)
    for(let j=0;j<entries.length;j+=2)a[entries[j]]=entries[j+1]
    return a
  }
  function summary(q){
    const n=M.G*M.G
    return {...q,mass:unpack(q.mass,n,Float64Array),region:unpack(q.region,n,Float64Array),
      time:Float64Array.from(q.time)}
  }
  function read(item,r){
    const frames=M.spectrum(item.y),trace=M.trace(frames)
    if(r.reason)return {...item,frames,trace,result:{...r}}
    return {...item,frames,trace,result:{...r,all:summary(r.all),matches:r.matches.map(summary),
      joint:unpack(r.joint,M.G*M.G*M.probes*61,Float32Array)}}
  }
  function example(seed,shifted,rebuild=false){
    const {items}=generate(seed)
    const slip=shifted?(seed%2?4:-4):0
    if(slip)items[1].tracks=items[1].tracks.map(t=>t.map(([s,...q])=>[s+slip,...q]))
    const cached=!rebuild&&cases.find(r=>r.seed===seed)
    const list=cached?[read(items[0],cached.results[0]),read(items[1],cached.results[shifted?2:1])]:items
    return {items:list,answer:generate(seed,true),cached:!!cached,slip}
  }
  return {smoothFit,example}
})()
