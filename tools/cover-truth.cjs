// Only generated signals have a key. No arbitrary files or coordinates.
"use strict"
const fs=require("node:fs"),path=require("node:path"),assert=require("node:assert/strict")
const {S}=require("./limits.cjs")
const read=name=>fs.readFileSync(path.resolve(__dirname,"../results",name+".json"))
const hash=blob=>require("node:crypto").createHash("sha256").update(blob).digest("hex")
const proofs=read("projection-proofs"),ledger=read("projection")
assert.equal(hash(proofs),"fbc1805277946166dfa1d5dc803720f5886859bd0a4e7574de5604d62f40ed59")
assert.equal(hash(ledger),"1d6ee4146069285a7f40478f1cb7acaf04b083b86ab5d858d81b4a3fcd35da8b")
const cases=JSON.parse(proofs).cases.filter(r=>r.proof.state==="bounded")
const results=JSON.parse(read("cover-truth")).rows
const unit=2n**32n
assert.equal(cases.length,results.length)
for(const [i,r] of cases.entries()){
  const {seed,key,budget,proof}=r,out=results[i]
  assert.deepEqual([out.seed,out.key,out.budget],[seed,key,budget])
  if(key==="swapped"){
    assert.deepEqual(out,{seed,key,budget,common:false})
    continue
  }
  assert(out.common)
  const p=S.generate(seed,key==="drift"?"drift":"normal").answer
  const [x,y,t]=proof.centre.map(v=>BigInt(v)*256n)
  const delta=v=>BigInt(v*2**32)
  const d=(x-delta(p.x))**2n+(y-delta(p.y))**2n
  const dt=(t-delta(p.offset))**2n
  assert.equal(out.space,d<=(250n*unit)**2n)
  assert.equal(out.time,dt<=(2n*unit)**2n)
  assert.equal(out.inside,out.space&&out.time)
  for(const [sq,upper] of [[d,out.metres],[1000000n*dt,out.milliseconds]]){
    const n=BigInt(upper)
    assert(n>=0n&&sq<=(unit*n)**2n&&(!n||sq>(unit*(n-1n))**2n))
  }
}
console.log("PASS · independent simulation keys and unrounded containment tests for",results.length,"proposed covers")
