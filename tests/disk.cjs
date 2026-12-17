// Reads the production .sky directory and compressed slices via File-compatible
// byte ranges. Use the local pilot or full archive. No identifiers are printed.
const vm=require("node:vm")
const fs=require("node:fs")
const assert=require("node:assert/strict")
const {performance}=require("node:perf_hooks")
const path=process.argv[2]
let read=0
const file={size:fs.statSync(path).size,slice(a,b){
  return {arrayBuffer:async()=>{
    const buf=new Uint8Array(b-a)
    const n=fs.readSync(fd,buf,0,buf.length,a);assert.equal(n,buf.length);read+=n
    return buf.buffer
  }}
}}
const fd=fs.openSync(path,"r")
const ctx=vm.createContext({console,TextDecoder,Blob,crypto:globalThis.crypto,DecompressionStream})
for(const name of ['map','library'])vm.runInContext(fs.readFileSync('web/'+name+'.js','utf8'),ctx)
const parser=vm.runInContext('SkyLibrary',ctx),geometry=vm.runInContext('SkyMap',ctx)
;(async()=>{
 const start=performance.now()
 const store=await parser.open(file)
 const meta=store.summary
 assert.equal(meta.histogram.reduce((n,r)=>n+r[1],0),meta.positions)
 const open_ms=performance.now()-start,open_bytes=read
 const timings=[],repeatMs=[],repeatBytes=[]
 let seen=0,points=0,prefix=0
 for(const [hour,region] of [[16.5,[-89,33,-60,49]],[10.5,[-6,48,6,55]],[2,[125,26,147,44]],[5,[157,-40,-158,30]]]){
    const t=86400*Math.floor(meta.t0/86400)+hour*3600
    const t0=performance.now()
    const frame=await store.windowAt(t,region.join(','))
    timings.push(Math.round(performance.now()-t0))
    const before=read,again=performance.now()
    const repeat=await store.windowAt(t,region.join(','))
    repeatMs.push(Math.round(performance.now()-again))
    repeatBytes.push(read-before)
    assert.deepEqual(repeat,frame)
    const f=frame.flights.find(f=>geometry.position(f.points,t)&&f.points.length>1)
    if(!f)continue
    seen++
    for(const q of [f.hex,f.reg,f.call].filter(Boolean)){
      const results=store.find(q)
      assert(results.some(x=>x.id===f.id));prefix++
    }
    const track=await store.track(f.id)
    assert.equal(track.points.length,track.n)
    points+=track.n
    const p=geometry.position(track.points,t),fromFrame=geometry.position(f.points,t)
    assert.deepEqual(p.p,fromFrame.p)
    for(let j=1;j<track.n;j++){
      const x=track.points[j-1],y=track.points[j]
      if(y[0]-x[0]>45)assert.equal(geometry.position(track.points,(x[0]+y[0])/2),null)
    }
 }
 assert(seen>=1)
 const bad=file.slice
 const corrupt={size:file.size,slice(a,b){const part=bad(a,b);return {arrayBuffer:async()=>{const x=new Uint8Array(await part.arrayBuffer());if(b===file.size)x[0]^=1;return x.buffer}}}}
 await assert.rejects(parser.open(corrupt),/checksum/)
 console.log(JSON.stringify({archive_bytes:file.size,positions:meta.positions,flights:meta.flights,opened_bytes:open_bytes,opened_ms:Math.round(open_ms),window_ms:timings,repeat_ms:repeatMs,repeat_bytes:repeatBytes,regional_tracks_verified:seen,prefix_hits:prefix,positions_in_selected_tracks:points,total_bytes_read:read,corrupt_rejected:true}))
})().catch(e=>{console.error(e);process.exitCode=1}).finally(()=>fs.closeSync(fd))
