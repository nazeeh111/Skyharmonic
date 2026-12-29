"use strict"
// Test the moving-window count against every possible subset on small
// integer examples. Compare a separate spectral measurement before/after.
const fs=require("node:fs"),vm=require("node:vm"),assert=require("node:assert/strict")
const source=n=>fs.readFileSync("web/"+n+".js","utf8")
const [M,A]=vm.runInThisContext(["inference","limits","listening","moments"].map(source).join(";\n")+";[SkyMatch,SkyMoments]")
let seed=1335
function draw(n){seed=(1664525*seed+1013904223)>>>0;return Math.floor(seed*n/4294967296)}
const samples=a=>a.map((hz,i)=>({hz,i,t:.375+.25*i}))
let tests=0
for(let trial=0;trial<180;trial++){
  const n=3+draw(7),target=[0,1,25,50,100,200,500][draw(7)]
  const f=Array.from({length:n},()=>200+draw(20))
  let best=1,omit=Infinity,limit=Infinity
  for(let mask=1;mask<2**n;mask++){
    const chosen=f.filter((_,i)=>mask&1<<i)
    const lo=Math.min(...chosen),hi=Math.max(...chosen)
    if((10000-target)*hi<=(10000+target)*lo)best=Math.max(best,chosen.length)
    const required=Math.ceil((hi-lo)*10000/(hi+lo))
    if(chosen.length===n-1)omit=Math.min(omit,required)
    if(chosen.length===n)limit=required
    tests++
  }
  const q=A.inspect(samples(f),target)
  assert.equal(q.edits,n-best)
  assert.equal(q.omit,omit)
  assert.equal(q.limit,limit)
  assert(q.pair[0].i<q.pair[1].i)
  assert.deepEqual(q.pair.map(v=>v.hz).sort((a,b)=>a-b),[Math.min(...f),Math.max(...f)])
}
assert.equal(A.inspect(samples([99,101,100]),100).edits,0)
assert.equal(A.inspect(samples([99,101,100]),99).edits,1)
assert.equal(A.inspect(samples([99,101,101,99]),100).omit,100)
assert.throws(()=>A.inspect(samples([0,201,199]),0))
const ex=M.example(),y=ex.y,original=y.slice()
const fit={x:1240,y:1550,c:340,offset:7,hz:237,track:ex.tracks[0]}
const pair=[{t:1.375},{t:40.625}]
const raw=A.audio(y,pair,null),changed=A.audio(y,pair,fit)
assert.equal(raw.length,Math.round(M.rate*1.8))
assert(changed&&changed.length>1.5*M.rate)
assert(!A.audio(y,pair,{...fit,offset:500}))
assert(!A.audio(y,[{t:.1},pair[1]],null))
function peaks(q){
  // Direct sinusoid comparison over the two excerpts. No application FFT.
  const n=Math.floor(.4*M.rate)
  return [64,q.length-n-64].map(offset=>{
    let power=0,peak=0
    for(let freq=165;freq<400;freq++){
      let a=0,b=0
      for(let j=0;j<n;j++){
        const rad=2*Math.PI*j*freq/M.rate
        a+=q[offset+j]*Math.cos(rad);b+=q[offset+j]*Math.sin(rad)
      }
      if(a*a+b*b>power){power=a*a+b*b;peak=freq}
    }
    return peak
  })
}
const first=peaks(raw),last=peaks(changed)
assert(first[0]-first[1]>110)
assert(last.every(x=>Math.abs(x-fit.hz)<=1))
assert(raw[0]===0)
assert(raw.subarray(.75*M.rate,.75*M.rate+Math.round(.3*M.rate)).every(x=>!x))
assert.deepEqual(original,y)
console.log("PASS ·",tests,"exhaustive subsets, ties, hard cuts, isolated peaks",first,"→",last,"Hz")
