/* A coherent curve, before any grading. Preserve which predicted pitch
   changes came from the very same probe, flight and speed throughout. */
const SkySignature=(()=>{
  "use strict"
  const M=SkyMatch,X=SkyTransfer,keys=["traffic","both"]
  const ensure=ok=>{if(!ok)throw Error("Inconsistent motion comparison.")}
  async function run(task,report=async()=>{}){
    const forecast=await X.lock(task,(m,v)=>report(m,.64*v))
    if(!forecast.reason)forecast.curves=await rebuild(task,forecast,report)
    await report("Motion curves fixed",1)
    return forecast
  }
  async function rebuild(task,forecast,report){
    const options=X.designs(task.training)
    const {pairs,n}=forecast,paths=task.tracks.map(M.prepare)
    const width=pairs.length,curve=new Float64Array(n),result={}
    for(const [j,key] of keys.entries()){
      const columns=forecast.models[key].columns
      const count=columns[0].length
      const retained=new Float64Array(count*width)
      let pos=0
      for(const [k,path] of paths.entries()){
        await report("Following complete motion curves",.64+.17*(j+k/paths.length))
        for(const {x,y,offset} of options[key])for(const c of M.speeds){
          if(M.prediction(path,x,y,c,curve,4,30.375+offset)!==n)continue
          for(let q=0;q<width;q++){
            const [a,b]=pairs[q]
            retained[pos++]=curve[b]-curve[a]
          }
        }
      }
      ensure(pos===retained.length)
      const sorted=new Float64Array(count)
      for(let i=0;i<width;i++){
        for(let k=0;k<count;k++)sorted[k]=100*Math.expm1(retained[k*width+i])
        sorted.sort()
        for(let k=0;k<count;k++)ensure(sorted[k]===columns[i][k])
      }
      result[key]=retained
    }
    return result
  }
  function logSupport(curves,observed,offset=0){
    const n=observed.length
    ensure(curves.length>0&&n>0&&curves.length%n===0)
    const scale=-2/(n*.022**2)
    let largest=-Infinity,total=0
    for(let i=0;i<curves.length;i+=n){
      let ss=0
      for(let j=0;j<n;j++){
        const d=curves[i+j]-observed[(j+offset)%n]
        ss+=d*d
      }
      const value=ss*scale
      if(value>largest){total=total*Math.exp(largest-value)+1;largest=value}
      else total+=Math.exp(value-largest)
    }
    const answer=largest+Math.log(total/(curves.length/n))
    ensure(Number.isFinite(answer))
    return answer
  }
  function score(forecast,changes){
    if(!forecast.curves||changes?.length!==17||!changes.every(x=>Number.isFinite(x)&&x> -100))return null
    const values=changes.map(x=>Math.log1p(x/100))
    const measures=[]
    for(let offset=0;offset<values.length;offset++){
      const a=logSupport(forecast.curves.traffic,values,offset)
      const b=logSupport(forecast.curves.both,values,offset)
      measures.push({offset,traffic:a,both:b,gain:b-a})
    }
    const [first,...rest]=measures
    const other=rest.reduce((a,b)=>b.gain>a.gain?b:a)
    return {measures,other,ahead:rest.filter(q=>q.gain>=first.gain).length}
  }
  function worker(scope){
    scope.onmessage=async({data})=>{
      try{
        const result=await run(data,(message,fraction)=>scope.postMessage({message,fraction}))
        const list=result.models?X.keys.flatMap(k=>result.models[k].columns.map(c=>c.buffer)):[]
        if(result.curves)list.push(...keys.map(k=>result.curves[k].buffer))
        scope.postMessage({result},list)
      }catch(e){scope.postMessage({error:e.message})}
    }
  }
  return {run,logSupport,score,worker}
})()
