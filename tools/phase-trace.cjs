// Same anonymous, deterministic central clips and frame mask as the
// fixed-reference study. No timing hint or trajectory is read here.
"use strict"
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path")
const {SkyMatch:M}=require("./engine.cjs")()
const P=new Function("SkyMatch",fs.readFileSync(path.resolve(__dirname,"../web/phase.js"))+";return SkyPhase")(M)
const bytes=fs.readFileSync(0),length=M.rate*24
assert.equal(process.argv.length,2)
assert.equal(bytes.length,40*length*4)
const data=new Float32Array(new Uint8Array(bytes).buffer),out=[]
for(let i=0;i<40;i++){
  const y=data.subarray(i*length,(i+1)*length)
  const trace=M.trace(M.spectrum(y)),q=P.refine(y,trace.path)
  const points=trace.path.map(({i,hz},j)=>{
    const pitch=q.estimates[j]
    return [i,hz,pitch.hz,pitch.rms,pitch.amplitude]
  })
  out.push({points,screen:!trace.reason,clean:q.clean,usable:q.usable,accepted:q.estimates.filter(p=>p.accepted).length})
}
process.stdout.write(JSON.stringify(out))
