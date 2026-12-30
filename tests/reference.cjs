"use strict"
const fs=require("node:fs"),path=require("node:path"),assert=require("node:assert/strict")
const R=new Function(fs.readFileSync(path.join(__dirname,"../web/reference.js"),"utf8")+";return SkyReference")()
const eq=(a,b)=>assert(Math.abs(a-b)<1e-11,a+" != "+b)
function reference(hist,t,d){
  const lo=t-d,hi=t+d
  const xs=[lo,hi]
  for(let x=Math.ceil(lo);x<hi;x++)xs.push(x)
  xs.sort((a,b)=>a-b)
  // Explicit closed inequalities at every endpoint and midpoint.
  let floor=1
  function test(x){
    let sum=0
    for(let k=0;k<61;k++)if(Math.abs(k-30-x)<=2)sum+=hist[k]
    floor=Math.min(floor,sum)
  }
  xs.forEach((x,i)=>{test(x);if(i)test((x+xs[i-1])/2)})
  return floor
}
function brute(a,d){
  const events=[-30,30]
  for(let x=-36;x<=36;x++)for(const t of [x+d,x-d])if(Math.abs(t)<=30)events.push(t)
  events.sort((a,b)=>a-b)
  let value=0
  for(const [i,t] of events.entries()){
    value=Math.max(value,reference(a,t,d))
    if(i)value=Math.max(value,reference(a,(events[i-1]+t)/2,d))
  }
  return value
}
const a=Array(61).fill(0)
a[30]=1
eq(R.best(a,2,0).value,1)
eq(R.best(a,2.00001,0).value,0)
a[30]=a[34]=.5
eq(R.best(a,0,0).value,1)
eq(R.best(a,.00001,0).value,.5)
eq(R.best(a,4,0).value,.5)
eq(R.best(a,4.00001,0).value,0)
a[30]=a[34]=a[38]=1/3
eq(R.best(a,6,0).value,1/3)
let state=17,count=0
const rand=()=>((state=(Math.imul(state,1664525)+1013904223)>>>0)&127)
for(let trial=0;trial<16;trial++){
  const h=Array(61).fill(0)
  for(let i=0;i<20;i++)h[rand()%61]+=rand()
  if(trial===0)h[0]+=5000
  if(trial===1)h[60]+=5000
  const s=h.reduce((s,x)=>s+x,0)
  for(let j=0;j<61;j++)h[j]/=s
  const inner=h.map((v,j)=>v*(j%3)/2)
  for(let k=0;k<=24;k++){
    const d=k/4,t=rand()%61-30
    const x=R.evaluate(h,inner,d,t)
    eq(x.here.value,brute(inner,d))
    eq(x.any.value,brute(h,d))
    eq(x.original,reference(inner,t,d))
    eq(reference(inner,x.here.offset,d),x.here.value)
    count++
  }
}
assert.throws(()=>R.evaluate(a,Array(61).fill(.5),1,0))
assert.throws(()=>R.best(a,-1,0))
assert.throws(()=>R.best(a,NaN,0))
assert.throws(()=>R.best([],1,0))
console.log("PASS ·",count,"independent clock searches, boundary cases, half-second optima and a shared timing fault")
