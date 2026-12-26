// Independently rerun a full search with the tile-level shortcut disabled.
// Compare the entire weight grid, including rejected and low-weight states.
const fs=require("node:fs"),assert=require("node:assert/strict")
const src=fs.readFileSync("web/inference.js","utf8"),guard="const possible=eligible(obs,bound,low,high)"
assert.equal(src.split(guard).length,2)
const load=body=>new Function(body+";return SkyMatch")()
const M=load(src),exhaustive=load(src.replace(guard,"const possible=2"))
;(async()=>{
  for(const i of [0,2]){
    const ex=M.examplePass(i)
    const f=M.trace(M.spectrum(ex.y)),tracks=[ex.tracks[0]]
    const fast=await M.rank(f,tracks),slow=await exhaustive.rank(f,tracks)
    assert(slow.joint&&fast.joint)
    assert.deepEqual(fast.joint,slow.joint)
    assert.equal(fast.all.total,slow.all.total)
    console.log("PASS · complete search parity",i,slow.joint.length,"sample and clock states")
  }
})().catch(e=>{console.error(e.message.slice(0,200));process.exitCode=1})
