// Constructed counterexample. This program accepts only the two built-in
// synthetic passes, with no data, sound, clock or location from the user.
"use strict"
const fs=require("node:fs"),path=require("node:path"),assert=require("node:assert/strict")
const {SkyMatch:M,SkyCompute:C}=require("./engine.cjs")()
const source=fs.readFileSync(path.resolve(__dirname,"../web/examples.js"),"utf8")
const examples=new Function("SkyMatch",source+";return SkyExamples")(M)

async function main(){
  assert.equal(process.argv.length,2)
  const items=examples.mirrored()
  const origin={x:1240,y:1550,offset:7,c:340}
  const opposite={...origin,x:-origin.x,y:-origin.y}
  const cells=[origin,opposite].map(p=>Math.floor((p.x+10000)/M.step)+M.G*Math.floor((p.y+10000)/M.step))
  let samples=0
  for(const [i,item] of items.entries()){
    const original=M.examplePass(i+1)
    assert.deepEqual(item.y,original.y)
    assert.deepEqual(item.tracks[i],original.tracks[0])
    for(let t=0;t<=42;t+=.25){
      const a=M.soundAt(item.tracks[i],origin,t)
      const b=M.soundAt(item.tracks[1-i],opposite,t)
      assert(a&&b&&a.delay===b.delay&&a.ratio===b.ratio)
      samples++
    }
  }
  const [first,second]=await C.run({type:"match",items},()=>{})
  const combined=M.combine([first.result,second.result])
  assert(!combined.reason,"Expected a supported comparison")
  const fit=combined.all
  let error=0
  for(let k=0;k<combined.joint.length;k++){
    const oppositeIndex=combined.joint.length-61-61*Math.floor(k/61)+k%61
    error=Math.max(error,Math.abs(combined.joint[k]-combined.joint[oppositeIndex]))
  }
  const summary=r=>r.reason?{declined:true}:{
    area:r.all.area,span:r.all.hi-r.all.lo,parts:r.all.parts.length,
    support:cells.map(k=>M.supports(r,k,origin.offset)),shaded:cells.map(k=>!!r.all.region[k])}
  console.log("Generated passes and delay comparisons",samples)
  console.log("Both alternatives",JSON.stringify(summary(combined)))
  console.log("Maximum paired weight difference",error)
  assert(error<1e-5)
  assert(fit.parts.length>=2&&cells.every(k=>fit.region[k]&&M.supports(combined,k,origin.offset)))
  const clip=examples.mirrored(true)[1]
  assert.deepEqual(clip.y,second.y)
  assert.deepEqual(clip.tracks,[second.tracks[0]])
  const [missing]=await C.run({type:"match",items:[clip]},()=>{})
  const dropped=M.combine([first.result,missing.result])
  console.log("Original flight omitted on second pass",JSON.stringify(summary(dropped)))
  assert.deepEqual(summary(combined),{area:.9765625,span:12,parts:4,support:[true,true],shaded:[true,true]})
  assert.deepEqual(summary(dropped),{area:.48828125,span:12,parts:2,support:[false,true],shaded:[false,true]})
  console.log("PASS · identical travel times and Doppler ratios, two supported places at one second")
}
main().catch(e=>{console.error(e);process.exitCode=1})
