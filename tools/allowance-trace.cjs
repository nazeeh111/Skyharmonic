// Read the forty pinned, nameless central clips on the offline study pipe.
// There is no clock, flight, recording identifier or site input here.
"use strict"
const assert=require("node:assert/strict"),fs=require("node:fs")
const {SkyMatch:M}=require("./engine.cjs")()
assert.equal(process.argv.length,2)
const bytes=fs.readFileSync(0),length=24*M.rate
assert.equal(bytes.length,40*length*4)
const values=new Float32Array(new Uint8Array(bytes).buffer)
const rows=[]
for(let i=0;i<40;i++){
  const wave=values.subarray(i*length,(i+1)*length)
  const frames=M.spectrum(wave)
  assert.equal(frames.length,94)
  const {path,reason}=M.trace(frames)
  rows.push({screen:!reason,points:path.map(p=>[p.i,p.hz])})
}
process.stdout.write(JSON.stringify(rows))
