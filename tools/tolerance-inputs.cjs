// Generate new synthetic waveforms in memory. The estimator only receives
// anonymous trajectories, relative times and sample values.
"use strict"
const {scene}=require("./reach.cjs")
const {SkyMatch:M,SkyCompute:Compute}=require("./engine.cjs")()
const seeds=Array.from({length:64},(_,i)=>31201+i)
const variants={two:["a","b"],three:["a","b","c"],absent:["a","removed","c"],
  exchange:["a","swapped","c"],fault:["a","slip","c"]}
function channel(samples){
  const result=new Float32Array(samples.length)
  let filter=0
  for(let j=0;j<samples.length;j++){
    const t=j/4096,gain=.94+.24*Math.sin(1.3*t)
    const echo=samples[j]+.34*(samples[j-29]||0)-.19*(samples[j-182]||0)
    filter=.36*echo+.64*filter
    const u=gain*filter+.013*Math.sin(2*Math.PI*147*t)
    result[j]=(j+1701)%32768<820?0:Math.round(1023*Math.tanh(2.1*u))/1024
  }
  return result
}
async function measure(seed,donor){
  const set=scene(seed,donor),grids={}
  for(const name of Object.keys(set)){
    const {y,tracks,utc}=set[name]
    const item={y:channel(y),tracks,utc}
    await Compute.run({type:"match",items:[item]},()=>{})
    grids[name]=item.result.joint||null
  }
  for(const names of Object.values(variants))M.validateSession(names.map(k=>set[k]))
  return grids
}
module.exports={seeds,variants,channel,measure}
