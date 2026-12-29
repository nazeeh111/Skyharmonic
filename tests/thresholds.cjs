// Exact and adjacent binary64 values at displayed band thresholds.
"use strict"
const assert=require("node:assert/strict")
const {L,M}=require("../tools/limits.cjs")
function bump(x,k){
  const buf=new DataView(new ArrayBuffer(8))
  buf.setFloat64(0,x)
  buf.setBigUint64(0,buf.getBigUint64(0)+BigInt(k))
  return buf.getFloat64(0)
}
const center=M.point(2015,4)
function passage(top,bottom){
  const points=Array.from({length:48},(_,i)=>({i,hz:i===0?top:i===47?bottom:(bottom+top)/2}))
  return {points,tracks:[[[-10,0,0,340],[20,0,0,340]]]}
}
async function check(){
  for(const [a,b,cost] of [[89.25,80.75,500],[100.5,99.5,50],[128.32,127.68,25],[90,90,0]]){
    for(let step=-1;step<=1;step++){
      const pass=passage(bump(a,step),b),p=L.witness(pass,{...center,offset:0})
      assert(p)
      assert.equal(p.cost,cost+(step>0||step<0&&cost===0?1:0),"Incorrect threshold "+[a,b,step,p.cost])
    }
  }
  console.log("PASS · exact binary64 0%, 0.5%, 5% and adjacent pitch values")
  const x=passage(89.25,80.75),y=passage(bump(89.25,1),80.75)
  for(const [q,expected] of [[x,500],[y,L.INF]]){
    const data=L.profile((await L.run({type:"limits",passes:[q]})).grid)
    assert.equal(data.grid[2015*61+30],expected)
  }
  console.log("PASS · 5% membership on both sides of the display boundary")
}
check().catch(e=>{console.error(e);process.exitCode=1})
