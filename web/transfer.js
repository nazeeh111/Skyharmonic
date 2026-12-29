/* Hold an entire pass aside. Prediction and observation use different
   interfaces. No flight identity, GPS, absolute time or filenames are inputs. */
const SkyTransfer=(()=>{
  "use strict"
  const M=SkyMatch,nSpace=M.G*M.G*M.probes,H=61,count=256
  const keys=["traffic","place","clock","both"]
  const guard=(ok,s)=>{if(!ok)throw Error(s)}
  const sum=a=>a.reduce((z,v)=>z+v,0)
  function schedule(samples){
    guard(Number.isInteger(samples)&&samples>=12*M.rate&&samples<=120.001*M.rate,"Invalid duration.")
    const n=Math.floor(samples/(M.rate/4))-2
    const lag=Math.max(12,Math.min(24,Math.round(.8*samples/M.rate)))
    const pairs=Array.from({length:17},(_,i)=>{
      const t=Math.round(i*(n-1-lag)/16)
      return [t,t+lag]
    })
    return {n,lag,pairs}
  }
  function inverse(n,base){
    let f=1,x=0
    while(n){f/=base;x+=(n%base)*f;n=Math.floor(n/base)}
    return x
  }
  function uniform(j){
    const i=j+1
    return {x:(Math.floor(192*inverse(i,2))+.5)*M.step/3-10000,
      y:(Math.floor(192*inverse(i,3))+.5)*M.step/3-10000,
      offset:Math.floor(H*inverse(i,5))-30}
  }
  function distribution(grid){
    guard(grid instanceof Float32Array&&grid.length===nSpace*H,"Missing training grid.")
    let total=0
    for(let j=0;j<grid.length;j++){
      const z=grid[j]
      if(!(z>=0&&Number.isFinite(z)))throw Error("Invalid training weight.")
      total+=z
    }
    if(!total)return []
    const points=[]
    let mass=0
    for(let j=0;j<grid.length&&points.length<count;j++){
      if(!grid[j])continue
      mass+=grid[j]
      while(points.length<count&&mass>=(points.length+.5)*total/count){
        const k=Math.floor(j/H)
        points.push({...M.point(Math.floor(k/M.probes),k%M.probes),offset:j%H-30})
      }
    }
    guard(points.length===count,"Incomplete training distribution.")
    let state=0x35a7c24d
    for(let j=count-1;j>0;j--){
      state=(Math.imul(state,1664525)+1013904223)>>>0
      const pick=Math.floor(state/4294967296*(j+1)),temp=points[j]
      points[j]=points[pick];points[pick]=temp
    }
    return points
  }
  function designs(grid){
    const both=distribution(grid)
    if(!both.length)return null
    const traffic=both.map((_,j)=>uniform(j))
    const place=both.map(({x,y},j)=>({x,y,offset:traffic[j].offset}))
    const clock=traffic.map(({x,y},j)=>({x,y,offset:both[j].offset}))
    return {traffic,place,clock,both}
  }
  // No observation, source pitch or post-fit path shortlist from the held
  // passage can be sent to this function.
  async function lock(task,progress=async()=>{}){
    guard(task?.type==="transfer"&&Object.keys(task).sort().join()==="samples,tracks,training,type",
      "Use only other passes, duration and available tracks.")
    const {samples,tracks,training}=task
    const {n,lag,pairs}=schedule(samples)
    guard(Array.isArray(tracks)&&tracks.length<=120,"Invalid flight count.")
    if(!tracks.length)return {reason:"No flight paths are available for the withheld pass."}
    const paths=tracks.map(track=>{
      guard(Array.isArray(track)&&track.length<=10000&&track.every((p,i)=>p.length===4&&p.every(Number.isFinite)&&
        (!i||p[0]>track[i-1][0])),"Invalid reported flight path.")
      return M.prepare(track)
    })
    const options=designs(training)
    if(!options)return {reason:"The other passes have no usable place and time distribution."}
    const capacity=tracks.length*count*M.speeds.length
    const models={},curve=new Float64Array(n)
    for(const [index,key] of keys.entries()){
      const values=pairs.map(()=>new Float64Array(capacity))
      let kept=0
      for(const [j,path] of paths.entries()){
        await progress("Predicting pitch changes",(index+j/paths.length)/4)
        for(const {x,y,offset} of options[key])for(const c of M.speeds){
          if(M.prediction(path,x,y,c,curve,4,30.375+offset)!==n)continue
          for(let k=0;k<pairs.length;k++){
            const [a,b]=pairs[k]
            values[k][kept]=100*Math.expm1(curve[b]-curve[a])
          }
          kept++
        }
      }
      // Require the identical frame support rule for every design.
      models[key]={kept,columns:values.map(a=>a.slice(0,kept).sort())}
    }
    await progress("Predictions fixed",1)
    const reason=keys.some(k=>!models[k].kept)?"At least one comparison lacks a continuous flight path.":""
    return {n,lag,pairs,models,capacity,reason}
  }
  function quantile(sorted,p){
    return sorted[Math.max(0,Math.ceil(sorted.length*p)-1)]
  }
  // Empirical continuous ranked probability score. Accumulate the unordered
  // pairwise differences in one pass over each previously sorted ensemble.
  function crps(sorted,observed){
    guard(sorted.length>0&&Number.isFinite(observed),"Missing observation or prediction.")
    let error=0,spread=0,prefix=0
    for(let j=0;j<sorted.length;j++){
      const v=sorted[j]
      if(!Number.isFinite(v)||j&&sorted[j-1]>v)throw Error("Invalid ensemble.")
      error+=Math.abs(v-observed);spread+=j*v-prefix;prefix+=v
    }
    const n=sorted.length
    return Math.max(0,(error-spread/n)/n)
  }
  function grade(model,held){
    if(model.reason)return {reason:model.reason,coverage:model.models?keys.map(k=>model.models[k].kept):null}
    const readings=new Map()
    if(held&&!held.reason)for(const {i,hz} of held.path){
      guard(Number.isInteger(i)&&i>=0&&i<model.n&&Number.isFinite(hz)&&hz>0&&!readings.has(i),
        "Invalid measurement time.")
      readings.set(i,hz)
    }
    const values=model.pairs.map(([a,b])=>readings.has(a)&&readings.has(b)?100*(readings.get(b)/readings.get(a)-1):null)
    const obs=values.filter(x=>x!==null),n=obs.length
    const reason=n<9?"Fewer than nine pitch changes could be checked.":""
    const scores={}
    for(const key of keys){
      const {kept,columns}=model.models[key]
      let inside=0,loss=0
      const bands=columns.map((sorted,i)=>{
        const interval=[.1,.5,.9].map(p=>quantile(sorted,p))
        if(values[i]!==null){
          if(values[i]>=interval[0]&&values[i]<=interval[2])inside++
          loss+=crps(sorted,values[i])
        }
        return interval
      })
      scores[key]={kept,inside,score:reason?null:loss/n,bands}
    }
    return {reason,capacity:model.capacity,n,lag:model.lag,pairs:model.pairs,scores,values,
      flat:reason?null:sum(obs.map(Math.abs))/n}
  }
  // The two separate fits have already happened when this is called.
  // Sum over identical probes, without collapsing to map cells, clipping to
  // an interval of clock differences or wrapping either clock around.
  function offsets(a,b){
    guard(a?.length>0&&a.length===b?.length&&a.length%H===0,"Two comparable grids are required.")
    const times=new Float64Array(2*H-1)
    let place=0,sa=0,sb=0
    for(let start=0;start<a.length;start+=H){
      let u=0,v=0
      for(let j=start;j<start+H;j++){
        const x=a[j],y=b[j]
        if(!(x>=0&&y>=0&&Number.isFinite(x)&&Number.isFinite(y)))throw Error("Invalid clock weights.")
        u+=x;v+=y
      }
      sa+=u;sb+=v
      if(!(u&&v))continue
      place+=u*v
      for(let i=start;i<start+H;i++)if(a[i]){
        for(let j=start;j<start+H;j++)if(b[j])times[60+j-i]+=a[i]*b[j]
      }
    }
    if(!place)return {reason:sa&&sb?"The two maps have no shared spatial sample, even with separate clocks.":
      "One pass has no individual fit. Its clock cannot be compared."}
    const total=sum(times)
    guard(Number.isFinite(total)&&Math.abs(place-total)<1e-8*place,"Clock overlap failed the independent spatial sum.")
    const mass=Array.from(times,x=>x/total)
    const order=mass.map((v,i)=>i).sort((u,v)=>mass[v]-mass[u]||Math.abs(u-60)-Math.abs(v-60)||u-v)
    let limit=0,s=0
    for(const j of order){s+=mass[j];limit=mass[j];if(s>=.9)break}
    const retained=mass.map(v=>v>=limit*(1-1e-12))
    return {mass,retained,mode:order[0]-60,zero:retained[60],same:mass[60],
      share:mass.reduce((r,v,i)=>r+(retained[i]?v:0),0),count:retained.filter(Boolean).length}
  }
  function worker(scope){
    scope.onmessage=async({data})=>{
      try{
        const result=await lock(data,(message,fraction)=>scope.postMessage({message,fraction}))
        const buffers=result.models?keys.flatMap(k=>result.models[k].columns.map(c=>c.buffer)):[]
        scope.postMessage({result},buffers)
      }catch(e){scope.postMessage({error:e.message})}
    }
  }
  return {keys,schedule,distribution,designs,lock,run:lock,grade,crps,offsets,worker}
})()
