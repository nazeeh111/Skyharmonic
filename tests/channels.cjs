// Paired stereo stress test, with independently synthesized curved flights.
// No saved signal or site metadata. A proposal is not a location match.
"use strict"
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path")
const {generate}=require("../tools/turning-scenes.cjs")
const engine=require("../tools/engine.cjs")()
const {SkyMatch:M,SkyCompute:C}=engine
const A=new Function("SkyMatch","SkyCompute",fs.readFileSync(path.join(__dirname,"../web/channels.js"),"utf8")+";return SkyChannels")(M,C)
function stereo(y,sign=-1,hz=4096,w=2,floating=false){
  const n=y.length,align=w*2
  const out=Buffer.alloc(116+n*align)
  out.write("RIFF");out.writeUInt32LE(out.length-8,4);out.write("WAVELIST",8)
  out.writeUInt32LE(64,16);out.fill(99,20,84)
  out.write("fmt ",84);out.writeUInt32LE(16,88);out.writeUInt16LE(floating?3:1,92);out.writeUInt16LE(2,94)
  out.writeUInt32LE(hz,96);out.writeUInt32LE(align*hz,100);out.writeUInt16LE(align,104);out.writeUInt16LE(w*8,106)
  out.write("data",108);out.writeUInt32LE(n*align,112)
  for(let i=0;i<n;i++)for(let c=0;c<2;c++){
    const offset=116+i*align+c*w
    const v=y[i]*(c?sign:1)
    if(floating)out.writeFloatLE(v,offset)
    else if(w===1)out[offset]=128+Math.round(120*v)
    else out.writeIntLE(Math.round((2**(8*w-1)-1)*v),offset,w)
  }
  return new Blob([out])
}
function protect(blob){
  return {size:blob.size,slice(a,b){
    assert(a>=84||b<=20,"Read a descriptive WAV chunk")
    assert(b-a<9*1024*1024&&b>a&&a>=0&&b<=blob.size)
    return blob.slice(a,b)
  }}
}
const run=(wave,side="auto",scan=false)=>A.run({type:"channels",wave,side,scan})
async function stress(){
  const rows=[]
  for(let seed=41001;seed<=41012;seed++){
    const {items:[{y}]}=generate(seed)
    const good=stereo(y,1),bad=stereo(y)
    const old=await C.run({type:"scan",wave:good},()=>{})
    const lost=await C.run({type:"scan",wave:bad},()=>{})
    assert.equal(lost.windows.length,0)
    assert(!lost.y.some(Boolean))
    const ordinary=await run(good,"auto",true)
    assert.deepEqual(ordinary,old)
    assert.deepEqual(await run(bad,"auto",true),{cancellation:true})
    const selected=await run(bad,"left",true)
    assert.deepEqual(selected,old)
    const right=await run(bad,"right",true)
    assert.deepEqual(right.windows.map(p=>[p.start,p.end]),old.windows.map(p=>[p.start,p.end]))
    assert.equal(old.windows.length,1)
    rows.push({seed,ordinary:old.windows.length,inverted:lost.windows.length,left:selected.windows.length,right:right.windows.length})
    console.log("Simulation",seed,"·",old.windows.length,lost.windows.length,selected.windows.length,right.windows.length)
  }
  const count=key=>rows.reduce((a,r)=>a+r[key],0)
  console.log("PASS · 12 synthetic stereo flyovers. Suggested in ordinary, inverted, left and right channels",
    count("ordinary"),count("inverted"),count("left"),count("right"))
}
// The offline driver sends only length-prefixed mono float samples at
// 4096 Hz. No clock, site or flight information enters this comparison.
async function archive(){
  const data=fs.readFileSync(0)
  let offset=0
  for(let i=0;i<40;i++){
    const n=data.readUInt32LE(offset)
    offset+=4
    assert(n>=12*M.rate&&n<=36*M.rate&&offset+4*n<=data.length)
    const y=new Float32Array(n)
    for(let j=0;j<n;j++,offset+=4)y[j]=data.readFloatLE(offset)
    const ordinary=stereo(y,1,M.rate,4,true),inverted=stereo(y,-1,M.rate,4,true)
    const reference=await M.readWave(ordinary)
    assert.deepEqual((await run(ordinary)).y,reference)
    assert.deepEqual(await run(inverted),{cancellation:true})
    assert.deepEqual((await run(inverted,"left")).y,reference)
    const right=(await run(inverted,"right")).y
    assert.equal(right.length,reference.length)
    assert(right.every((x,j)=>x===-reference[j])) // signed zeros represent the same signal
  }
  assert.equal(offset,data.length)
  console.log("PASS · 40 reference excerpts, artificial stereo, ordinary samples unchanged and both sides recovered")
}
async function check(){
  for(const [hz,width,f] of [[4000,1,false],[4096,2,false],[44100,3,false],[8000,4,false],[48000,4,true]]){
    const n=hz*12+137
    const y=Float32Array.from({length:n},(_,i)=>.25*Math.sin(2*Math.PI*180*i/hz))
    const raw=stereo(y,-1,hz,width,f)
    const input=protect(raw),before=Buffer.from(await raw.arrayBuffer())
    assert.deepEqual(await run(input),{cancellation:true})
    const good=protect(stereo(y,1,hz,width,f)),normal=await M.readWave(good)
    assert.deepEqual((await run(good)).y,normal)
    assert.deepEqual((await run(input,"left")).y,normal)
    assert.deepEqual((await run(input,"mix")).y,await M.readWave(input))
    assert.deepEqual(Buffer.from(await raw.arrayBuffer()),before)
    const right=await run(input,"right")
    for(let j=0;j<normal.length;j++)assert(Math.abs(right.y[j]+normal[j])<1e-6)
  }
  const y=M.examplePass(0).y
  assert.deepEqual(await run(stereo(y,-.92)),{cancellation:true})
  // Similar partial cancellation just above and below the 20 dB boundary.
  assert.deepEqual(await run(stereo(y,-.82)),{cancellation:true})
  for(const g of [0,.001,-.6,-.81,.5,1]){
    const blob=stereo(y,g)
    assert.deepEqual((await run(blob)).y,await M.readWave(blob))
  }
  const silent=stereo(new Float32Array(12*M.rate))
  assert(!(await run(silent)).y.some(Boolean))
  const dc=stereo(new Float32Array(12*M.rate).fill(.3),-1,M.rate,4,true)
  assert(!(await run(dc)).y.some(Boolean))
  const right=y.map(v=>-v)
  const audio={length:y.length,sampleRate:M.rate,numberOfChannels:2,getChannelData:k=>[y,right][k]}
  assert.equal(A.decoded(audio,"auto"),null)
  assert.deepEqual(A.decoded(audio,"left"),y)
  assert.deepEqual(A.decoded(audio,"right"),right)
  assert(!A.decoded(audio,"mix").some(Boolean))
  await assert.rejects(A.run({type:"channels",scan:true,wave:silent,side:"auto",name:"discard"}))
  await assert.rejects(run(silent,"unknown"))
  await assert.rejects(run(silent.slice(0,-1)))
  await assert.rejects(A.run({type:"channels",scan:true,wave:stereo(y),side:"auto"},
    f=>{throw Error("stopped")}),/stopped/)
  console.log("PASS · 5 PCM formats, metadata exclusion, cancellation, identical ordinary samples, silence and unbalanced channels")
}
module.exports={stereo}
if(require.main===module)(async()=>{
  if(process.argv.includes("--archive"))await archive()
  else if(process.argv.includes("--stress"))await stress()
  else await check()
})().catch(e=>{console.error(e.name,e.message.slice(0,160),e.stack.split("\n").filter(v=>v.includes(".cjs:")).slice(-3));process.exitCode=1})
