/* Evaluate the original grid point without moving it. This is an
   independent read of the fit, kept separate from the sealed optimizer. */
const SkyFixedAnswer=(()=>{
  "use strict"
  const check=ok=>{if(!ok)throw Error("The fixed-answer checks disagree.")}
  const bound=x=>Math.max(0,Math.min(1,x))
  // Keep the response clock, position and disc fixed for the entire curve.
  // All discontinuities occur at integer biases for a supported grid time.
  function scores(grid,point){
    const {x,y,offset}=point
    check(grid instanceof Float32Array&&grid.length===192*192*61&&Number.isInteger(offset)&&
      Math.abs(offset)<=30&&Number.isFinite(x)&&Number.isFinite(y))
    const line=new Float64Array(61)
    let sum=0,centre=false
    for(let start=0;start<grid.length;start+=61){
      const k=start/61,p=SkyMatch.point(Math.floor(k/9),k%9)
      const d=Math.hypot(p.x-x,p.y-y)
      if(d===0)centre=grid[start+offset+30]>0
      for(let t=0;t<61;t++){
        const q=grid[start+t]
        sum+=q
        if(d<=250)line[t]+=q
      }
    }
    check(Number.isFinite(sum)&&sum>0)
    const fractions=[]
    // The proposed time is integral. Half-second shifts therefore sample
    // every discontinuity and one point in each intervening interval.
    for(let i=-12;i<=12;i++){
      let v=0
      for(let t=0;t<61;t++)if(Math.abs(t-30+i/2-offset)<=2)v+=line[t]
      fractions.push(bound(v/sum))
    }
    return {fractions,centre}
  }
  function evaluate(fields,point,curve){
    const {x,y,offset}=point
    const stats=fields.map(g=>scores(g,point))
    check(stats[0].centre)
    let full={value:Infinity},robust={value:Infinity}
    const series=[]
    for(let j=0;j<=12;j++){
      for(const i of j?[j,-j]:[0])for(let g=0;g<stats.length;g++){
        const w=stats[g].fractions[12+i]
        if(!g&&w<full.value)full={value:w,bias:i/2,drop:0}
        if(w<robust.value)robust={value:w,bias:i/2,drop:g}
      }
      check(full.value<=curve[j].full.value+2e-9)
      if(fields.length>1)check(robust.value<=curve[j].robust.value+2e-9)
      series.push({full,robust:fields.length===1?null:robust})
    }
    return {x,y,offset,series}
  }
  function prepare(passes,q){
    const rows=passes.map(joint=>({joint}))
    const fit=SkyMatch.combine(rows)
    check(fit.joint&&fit.all?.parts?.[0])
    const fields=[fit.joint]
    if(q.robust)for(let i=0;i<rows.length;i++){
      const reduced=rows.filter((_,j)=>i!==j)
      const field=reduced.length===1?reduced[0].joint:SkyMatch.combine(reduced).joint
      check(field)
      fields.push(field)
    }
    return {fields,point:fit.all.parts[0]}
  }
  async function run(task,progress=async()=>{}){
    const result=await SkyTolerance.run(task,(message,fraction)=>progress(message,.64*fraction))
    if(!result.reason){
      await progress("Checking the original grid point",.66)
      const {fields,point}=task.passes.length>1?prepare(task.passes,result):{fields:task.passes}
      if(point)result.grid=evaluate(fields,point,result.curve)
      result.starts=await SkyTimeOptions.profile(fields,v=>progress("Finding every possible start",.69+.3*v))
      SkyTimeOptions.verify(result.starts,result.curve)
    }
    await progress("Clock checks ready",1)
    return result
  }
  function worker(scope){
    scope.onmessage=async({data})=>{
      try{scope.postMessage({result:await run(data,(message,fraction)=>scope.postMessage({message,fraction}))})}
      catch(e){scope.postMessage({error:e.message})}
    }
  }
  return {run,worker,evaluate,prepare}
})()
