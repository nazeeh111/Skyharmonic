// Validate the illustrative airport replay against an independent
// forward emission calculation. No location or audio input.
"use strict"
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path")
const source=n=>fs.readFileSync(path.join(__dirname,"../web",n+".js"),"utf8")
const a=new Function(source("map")+";"+source("arrival")+";return SkyArrival")()
const port=["TEST",null,null,null,null,0,0]
const base=1767225599
function point(t,v=120){
  return [base+t,0,(t*v/6371008.8)*180/Math.PI,1000/.3048,240,90,0,null,false]
}
const track=[-60,-30,0,30,60].map(t=>point(t))
const anchor=point(0),d=a.prepare(track,anchor,port)
assert.equal(d.duration,24)
assert.equal(d.marker,12)
assert.equal(a.carrier,219)
let worst=0
for(let i=0;i<1001;i++){
  const t=d.duration*i/1000,m=a.sample(d,t),r=Math.hypot(120*m.emission,1000)
  const f=a.carrier/(1+120*120*m.emission/(340*r))
  assert(Math.abs(m.range-r)<1e-7)
  assert(Math.abs(m.emission+r/340-m.arrival)<1e-9)
  worst=Math.max(worst,Math.abs(m.pitch-f))
}
assert(worst<1e-7)
const n=Math.floor(a.rate*d.duration)
const l=new Float32Array(n),r=l.slice()
a.render(d,l,r)
const energy=x=>x.reduce((v,k)=>v+k*k,0)
assert(energy(l.slice(0,n/3))>energy(r.slice(0,n/3)))
assert(energy(l.slice(-n/3))<energy(r.slice(-n/3)))
assert(Math.abs(l[0])+Math.abs(r[n-1])===0)
assert(l.every(x=>Number.isFinite(x)&&Math.abs(x)<.23))
function peak(t){
  const k=Math.round(t*a.rate),m=a.sample(d,t)
  const crossings=[]
  for(let i=k-800;i<k+800;i++){
    if(l[i]<0&&l[i+1]>=0)crossings.push(i-l[i]/(l[i+1]-l[i]))
  }
  assert(crossings.length>10)
  const f=(crossings.length-1)*a.rate/(crossings.at(-1)-crossings[0])
  assert(Math.abs(f-m.pitch)<.1)
  return Math.round(f)
}
const observed=[2,12,22].map(peak)
assert(observed[0]>observed[1]&&observed[1]>observed[2])
assert.deepEqual(a.choices(anchor,[port]),[port])
assert.equal(a.prepare([anchor],anchor,port).duration,0)
assert.equal(a.prepare([anchor,{...point(1),8:true}],anchor,port).duration,0)
assert.equal(a.prepare([point(-45),point(1)],anchor,port).duration,0)
assert.equal(a.prepare([point(-5,370),point(5,370)],anchor,port).duration,0)
assert.equal(a.prepare([anchor,point(1)],anchor,port).duration,0)
assert.equal(a.prepare([point(-3),point(1),point(49),point(52)],anchor,port).route.length,1)
assert.equal(a.prepare([anchor],{...anchor,8:true},port),null)
assert.equal(a.prepare([anchor],{...anchor,3:null},port),null)
assert.equal(a.prepare([anchor],{...anchor,2:80},port),null)
assert(!a.choices({...anchor,2:80},[port]).length)
assert(a.choices({...anchor,2:179.98},[[...port.slice(0,5),-179.99,0]]).length)
assert.throws(()=>a.render({duration:0},l,r))
console.log("PASS · 1,001 causal arrival samples, stereo, unsupported segments and measured frequencies",observed)
