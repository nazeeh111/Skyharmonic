// Run with node tests/sound.cjs. No microphone, network or external packages.
const vm=require("node:vm"), fs=require("node:fs"), assert=require("node:assert/strict")
const ctx=vm.createContext({})
vm.runInContext(fs.readFileSync("web/sound.js","utf8"),ctx)
const api=vm.runInContext("SkySound",ctx)
const fake=(heading=90,knots=375,alt=3600)=>[0,0,-.2,alt,knots,heading,0,null,false]
const airport=["TST",null,null,null,null,0,0]
const k=api.parameters(fake())
assert.equal(api.parameters(null),null)
assert.equal(api.parameters(fake(90,0)),null)
assert.equal(api.parameters(fake(90,620)),null)
assert.equal(api.parameters(fake(90,300,null)),null)
assert.equal(api.parameters([...fake().slice(0,8),true]),null)
assert(api.motion(k,1).pitch>api.motion(k,5).pitch)
assert(api.motion(k,5).pitch>api.motion(k,9).pitch)
assert(Math.abs(api.motion(k,5).pitch-k.base)<1e-6)
const west=api.atAirport(k,fake(),airport)
const right=fake();right[2]=.2
const east=api.atAirport(k,right,airport)
assert(west.pan<0&&east.pan>0&&west.pitch>east.pitch)
assert(west.direction==="Approaching"&&east.direction==="Departing")
assert.equal(api.atAirport(k,fake(null),airport),null)
const nearDateLine=[...airport];nearDateLine[5]=179.95
right[2]=-179.95
assert(api.atAirport(k,right,nearDateLine).seconds<40)
const count=api.length*api.sampleRate
const a=new Float32Array(count),b=new Float32Array(count)
api.render(k,a,b)
function power(x,t,seconds=.15){
 const start=Math.round(t*api.sampleRate)
 return x.slice(start,start+Math.round(seconds*api.sampleRate)).reduce((s,v)=>s+v*v,0)
}
function detect(t){
 const center=Math.floor(api.sampleRate*t)
 const expected=api.motion(k,t).pitch
 const measure=f=>{
   let x=0,y=0
   for(let i=-1200;i<=1200;i++){
     const angle=2*Math.PI*f*i/api.sampleRate
     const level=(a[center+i]+b[center+i])*(.5+.5*Math.cos(Math.PI*i/1200))
     x+=Math.sin(angle)*level;y+=Math.cos(angle)*level
   }
   return x*x+y*y
 }
 const search=Array.from({length:101},(_,i)=>Math.round(expected)+i-50)
 const peak=search.map(f=>[f,measure(f)]).sort((x,y)=>y[1]-x[1])[0][0]
 assert(Math.abs(peak-expected)<7)
 return peak
}
const frequencies=[1,5,9].map(detect)
assert(frequencies[0]>frequencies[1]&&frequencies[1]>frequencies[2])
assert(a.every(x=>Number.isFinite(x)&&Math.abs(x)<.56)&&b.every(x=>Number.isFinite(x)&&Math.abs(x)<.56))
assert(power(a,2)>power(b,2)&&power(b,8)>power(a,8))
assert(power(a,5)+power(b,5)>power(a,1)+power(b,1))
assert(Math.abs(a[0])<.0001&&Math.abs(b.at(-1))<.0001)
console.log("PASS · stereo power, onset, release, measured peaks in Hz",frequencies)
