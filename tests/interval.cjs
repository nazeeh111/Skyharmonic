"use strict"
const fs=require("node:fs"),assert=require("node:assert/strict")
const M=require("../tools/engine.cjs")().SkyMatch
const I=new Function("SkyMatch",fs.readFileSync("web/interval.js","utf8")+";return SkyInterval")(M)
assert.equal(I.render(-100),null)
assert.equal(I.render(NaN),null)
assert.equal(I.render(0,Infinity),null)
assert.equal(I.render(-25).length,M.rate)
const demo=I.render(-25,25)
assert.equal(demo.length,M.rate*2+I.gap)
assert(demo.slice(M.rate,M.rate+I.gap).every(z=>!z))
function estimate(v,offset){
  const crossing=[]
  for(let i=offset;i<offset+400;i++)if(v[i]<=0&&v[i+1]>0){
    crossing.push(i-v[i]/(v[i+1]-v[i]))
  }
  return M.rate*(crossing.length-1)/(crossing.at(-1)-crossing[0])
}
for(const [i,p] of [-.25,.25].entries()){
  const begin=i*(M.rate+I.gap)
  assert.equal(Math.abs(demo[begin]),0)
  assert.equal(Math.abs(demo[begin+M.rate-1]),0)
  for(const at of [120,1850,3570]){
    const hz=estimate(demo,begin+at)
    const expected=240*Math.pow(1+p,(at+200)/M.rate)
    assert(Math.abs(hz-expected)<1.25)
  }
}
assert.deepEqual(demo.slice(0,M.rate),I.render(-25))
assert(demo.every(x=>Math.abs(x)<.221))
console.log("PASS · phase-integrated pitch comparison, frequency recovery, silence, fades, bounds and pre-reveal isolation")
