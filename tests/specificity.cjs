"use strict"
const assert=require("node:assert/strict")
const {S}=require("../tools/specificity.cjs")
const {M}=require("../tools/refinement.cjs")
const close=(a,b,eps=1e-9)=>assert(Math.abs(a-b)<eps)
function simple(vectors,y){
  const n=y.length
  return Math.log(vectors.reduce((v,q)=>v+Math.exp(-2*q.reduce((s,x,j)=>s+(x-y[j])**2,0)/(n*.022**2)),0)/vectors.length)
}
for(let n=1;n<=17;n++){
  const a=[Array.from({length:n},(_,k)=>Math.sin(k)*.05),Array.from({length:n},(_,k)=>k*.004)]
  const y=Array.from({length:n},(_,k)=>Math.sin(n+k)*.007)
  close(S.logSupport(a.flat(),y),simple(a,y))
  close(S.logSupport(a.flat(),y,1),simple(a,[...y.slice(1),y[0]]))
}
assert(Number.isFinite(S.logSupport([1000,-1000],[0,0])))
assert.throws(()=>S.logSupport([1],[1,2]))
const z=new Array(17).fill(0)
const o=z.map((_,j)=>-10+.3*j)
const signal=o.map(q=>Math.log1p(q/100))
const curves={traffic:z,both:signal}
assert.equal(S.score({curves},[1,2]),null)
assert.equal(S.score({curves},[...z.slice(1),null]),null)
const fav=S.score({curves},o)
assert(fav.measures[0].gain>0&&fav.ahead===0)
assert.equal(S.score({curves},{length:0}),null)
assert.equal(S.score({curves},z).ahead,16)
const shifted=[...o.slice(4),...o.slice(0,4)]
assert.equal(S.score({curves},shifted).other.offset,13)
const a=[.01,.05,.05,.01],b=[.01,.01,.05,.05]
assert(S.logSupport(a,[.01,.05])>S.logSupport(b,[.01,.05]))
// Same marginals, different predictions about the joint shape.
;(async()=>{
  const training=new Float32Array(64*64*9*61)
  training[99]=2;training[2048]=1
  const example=M.examplePass(1)
  const task={type:"transfer",samples:example.y.length,tracks:example.tracks,training}
  await assert.rejects(S.run({...task,y:example.y}),/other passes/)
  const forecast=await S.run(task)
  assert(forecast.curves&&forecast.models.both.kept>0)
  assert.equal(forecast.curves.both.length,17*forecast.models.both.kept)
  for(let j=0;j<17;j++){
    const drop=[]
    for(let i=j;i<forecast.curves.both.length;i+=17)drop.push(100*Math.expm1(forecast.curves.both[i]))
    assert.deepEqual(drop.sort((a,b)=>a-b),Array.from(forecast.models.both.columns[j]))
  }
  console.log("PASS · complete curves versus identical marginals, rotation direction, stable likelihood and withheld inputs")
})().catch(e=>{console.error(e);process.exitCode=1})
