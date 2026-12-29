/* Retain the last complete enclosure for inspection. All triples are
   dimensionless lattice addresses inside the declared study window.
   The innermost depth has coordinates at odd multiples of 1/4096.
   No point leaves the local page. See docs/continuous-design.md. */
const SkyCover=(()=>{
  "use strict"
  const C=SkyContinuous,D=4096
  function pack(values){
    const out=new Uint16Array(3*values.length)
    for(let j=0;j<values.length;j++){
      const p=values[j]
      const a=(10000+p.x)*D/20000,b=(10000+p.y)*D/20000,c=(30+p.t)*D/60
      if(![a,b,c].every(x=>x>0&&x<D&&Number.isInteger(x)))throw Error("Unrecognized search point.")
      out.set([a,b,c],3*j)
    }
    return out
  }
  function unpack(triples,i){
    const index=3*i
    return {x:20000*triples[index]/D-10000,y:20000*triples[index+1]/D-10000,t:60*triples[index+2]/D-30}
  }
  async function run(task,progress){
    let outer,examples
    const r=await C.run(task,progress,(boxes,points)=>{outer=boxes;examples=points})
    examples.sort((a,b)=>a.t-b.t||a.x-b.x||a.y-b.y)
    return {...r,boxes:pack(outer),points:pack(examples)}
  }
  function worker(scope){
    scope.onmessage=async ({data})=>{
      try{
        const result=await run(data,(message,fraction)=>scope.postMessage({message,fraction}))
        scope.postMessage({result},[result.boxes.buffer,result.points.buffer])
      }catch{scope.postMessage({error:"The continuous comparison could not finish."})}
    }
  }
  return {worker,run,pack,unpack}
})()
