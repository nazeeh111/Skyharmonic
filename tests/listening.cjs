// The time warp is only for audition. Compare spectral peaks in the first
// and last seconds without relying on the app's fitted pitch trace.
const fs=require("node:fs"),vm=require("node:vm"),assert=require("node:assert/strict")
const M=vm.runInThisContext(fs.readFileSync('web/inference.js','utf8')+';SkyMatch')
const L=vm.runInThisContext(fs.readFileSync('web/listening.js','utf8')+';SkyListening')
const ex=M.example(),y=ex.y,original=y.slice()
const fit={x:1240,y:1550,c:340,offset:7,hz:237,track:ex.tracks[0]}
const model=L.correction(fit,42)
assert(model)
for(const t of [0,13.75,2.2,41.99,30,42,0])assert(Math.abs(model.cursor(model.from(t))-t)<1e-6)
assert(!L.correction({...fit,offset:500},42))
assert(!L.correction({...fit,track:[ex.tracks[0][0],ex.tracks[0].at(-1)]},42))
assert(!L.correction(null,42))
function edges(audio){
 const result=[]
 for(const i of [L.rate,audio.length-L.rate*2]){
   const one=Float32Array.from({length:M.rate},(_,j)=>audio[i+2*j])
   const p=M.powers(one)[0]
   result.push(p.indexOf(Math.max(...p)))
 }
 return result
}
const normal=L.render(y,null),compensated=L.render(y,model)
assert.equal(normal.length,L.rate*42)
const a=edges(normal),b=edges(compensated)
assert(a[0]-a[1]>120)
assert(b.every(f=>Math.abs(f-fit.hz)<=1))
assert.deepEqual(y,original)
console.log("PASS · independent initial and final spectral peaks in Hz",a,"→",b,"and reversible cursor")
