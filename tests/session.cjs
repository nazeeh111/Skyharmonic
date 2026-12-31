// Streaming, selection and clock tests. All audio is generated in memory.
// node tests/session.cjs [--long] also exercises a full 45-minute recording.
const fs=require("node:fs"),vm=require("node:vm"),assert=require("node:assert/strict")
const load=(file,symbol)=>vm.runInThisContext(fs.readFileSync("web/"+file+".js","utf8")+"\n;"+symbol)
const M=load("inference","SkyMatch"),S=load("scan","SkyScan")
const tag=Buffer.from("private-text-must-not-be-read")
function riff(rate,n,width=2,channels=1,kind=1){
 const align=width*channels,bytes=n*align
 const b=Buffer.alloc(12+8+64+8+16+8)
 b.write('RIFF');b.writeUInt32LE(bytes+b.length-8,4);b.write('WAVELIST',8)
 b.writeUInt32LE(64,16);tag.copy(b,20)
 b.write('fmt ',84);b.writeUInt32LE(16,88);b.writeUInt16LE(kind,92);b.writeUInt16LE(channels,94)
 b.writeUInt32LE(rate,96);b.writeUInt32LE(rate*align,100);b.writeUInt16LE(align,104);b.writeUInt16LE(width*8,106)
 b.write("data",108);b.writeUInt32LE(bytes,112)
 return b
}
function file(blob){
 return {size:blob.size,largest:0,
  slice(a,b){
   assert(a>=0&&b<=blob.size&&a<b)
   assert(a>=84||b<=20,"reader touched a non-audio chunk")
   this.largest=Math.max(this.largest,b-a)
   return blob.slice(a,b)
  }}
}
async function decode(){
 for(const [hz,w,channels,k] of [[44100,2,2,1],[48000,3,1,1],[4096,4,1,3],[8000,1,1,1],[4000,4,1,1]]){
   const count=hz*14+8,body=Buffer.alloc(count*w*channels)
   for(let i=0;i<count;i++){
     const value=Math.sin(2*Math.PI*171*i/hz)*.37
     for(let j=0;j<channels;j++){
       const off=(i*channels+j)*w
       if(k===3)body.writeFloatLE(value,off)
       else if(w===1)body.writeUInt8(Math.round(value*128+128),off)
       else body.writeIntLE(Math.round(value*(2**(8*w-1))),off,w)
     }
   }
   const blob=new Blob([riff(hz,count,w,channels,k),body]),input=file(blob)
   const msg=[]
   const stream=await M.readWave(input,z=>msg.push(z))
   const raw=M.pcm(await blob.arrayBuffer())
   assert.deepEqual(stream,raw)
   assert.equal(stream.length,Math.round(count*M.rate/hz))
   assert(msg.length>=3&&msg[0]===0&&msg.at(-1)===1)
   for(const i of [4001,12*M.rate-1,12*M.rate,12*M.rate+1])assert(Math.abs(stream[i]-.37*Math.sin(2*Math.PI*171*i/M.rate))<.01)
   await assert.rejects(M.readWave(input,progress=>{if(progress>0)throw Error("stopped")}),/stopped/)
   await assert.rejects(M.readWave(blob.slice(0,-10)))
 }
 const n=12*M.rate
 const bad=new Float32Array(n);bad[456]=NaN
 await assert.rejects(M.readWave(new Blob([riff(M.rate,n,4,1,3),bad])))
 await assert.rejects(M.readWave(new Blob([riff(M.rate,n,2,1,6),new Uint8Array(n*2)])))
 console.log("PASS · 8/16/24/32 bit and float WAV, chunk boundaries, header metadata skipped, cancellation, malformed files")
}
async function run(){
 await decode()
 const d=S.demo(),len=d.y.length/M.rate
 const windows=(await S.suggest(d.y)).sort((a,b)=>a.start-b.start)
 assert.equal(windows.length,3)
 const clips=S.cut(d.y,windows,d.utc)
 M.validateSession(clips)
 assert.deepEqual(clips.map(c=>c.elapsed),windows.map(w=>w.start))
 assert.deepEqual(clips.map(c=>c.utc),windows.map(w=>d.utc+w.start))
 assert(S.overview(d.y).length<=2400)
 const answers=[]
 for(const c of clips){
   const tracks=S.demoTracks(d.tracks,c.elapsed,c.y.length/M.rate)
   const r=await M.rank(M.trace(M.spectrum(c.y)),tracks)
   assert(!r.reason,r.reason)
   answers.push(r)
 }
 const result=M.combine(answers)
 const cell=Math.floor((1240+10000)/M.step)+M.G*Math.floor((1550+10000)/M.step)
 assert(!result.reason&&result.all.region[cell]&&M.supports(result,cell,7))
 assert(result.all.lo<=7&&result.all.hi>=7)
 assert(result.all.area<answers[0].all.area)
 console.log("PASS · one continuous recording, three detected windows, known virtual site and clock offset",result.all.area,result.all.lo,result.all.hi)
 for(const w of [[],[{start:-1,end:13}],[{start:0,end:10}],[{start:1,end:122}],
   [{start:0,end:15},{start:14,end:45}],Array(4).fill({start:0,end:30})])assert.throws(()=>S.check(w,len))
 assert.deepEqual(await S.suggest(new Float32Array(M.rate*100)),[])
 assert.deepEqual(await S.suggest(M.example("steady").y),[])
 assert.deepEqual(await S.suggest(M.example().y.slice().reverse()),[])
 assert.throws(()=>S.manual([{start:0,end:80}],87))
 await assert.rejects(S.suggest(d.y,n=>{if(n>.1)throw Error("stopped")}),/stopped/)
 console.log("PASS · overlapping, invalid, steady, reversed and silent selections, scan cancellation")
 if(process.argv.includes("--long"))await full()
}
async function full(){
 // Generate a virtual stereo 48 kHz file in small slices. It is never
 // necessary to put its complete 518 MB sample payload in memory or on disk.
 const rate=48000,n=2700*rate,header=riff(rate,n,2,2)
 const passes=[0,1,2].map(M.examplePass)
 const starts=[48,1248,2580]
 const f={size:n*4+header.length,largest:0,read:0,slice(a,b){
   this.largest=Math.max(this.largest,b-a);this.read+=b-a
   if(a<header.length)return new Blob([header.subarray(a,b)])
   const samples=new Int16Array((b-a)/2)
   const t=(a-header.length)/4
   for(const [index,s] of starts.entries()){
     const clip=passes[index].y
     const base=s*rate-t
     for(let j=Math.max(0,base);j<Math.min(samples.length/2,base+42*rate);j++){
       const i=(j-base)*M.rate/rate,k=Math.floor(i)
       samples[2*j]=samples[2*j+1]=Math.round((clip[k]*(1-i+k)+(clip[k+1]??clip[k])*(i-k))*32767)
     }
   }
   return new Blob([samples])
 }}
 load("compute","SkyCompute")
 const A=load("channels","SkyChannels")
 const start=performance.now(),{y,windows:w}=await A.run({type:"channels",scan:true,side:"auto",wave:f})
 assert.equal(y.length,M.rate*2700)
 assert(f.largest<9*1024*1024)
 assert(f.read<f.size*1.01,"The stereo check reread the full recording")
 assert(w.length===3&&starts.every(t=>w.some(({start,end})=>t+21>=start&&t+21<=end)))
 const clips=S.cut(y,w,passes[0].utc)
 M.validateSession(clips)
 const answers=[]
 for(const [i,c] of clips.entries()){
   const tracks=passes[i].tracks.map(t=>t.map(([s,...xyz])=>[s+starts[i]-c.elapsed,...xyz]))
   const r=await M.rank(M.trace(M.spectrum(c.y)),tracks)
   assert(!r.reason,r.reason)
   answers.push(r)
 }
 const combined=M.combine(answers)
 assert(!combined.reason,combined.reason)
 const cell=Math.floor((1240+10000)/M.step)+M.G*Math.floor((1550+10000)/M.step)
 assert(combined.all.region[cell]&&combined.all.lo<=7&&combined.all.hi>=7)
 assert(M.supports(combined,cell,7),"true clock and cell need shared support")
 console.log("PASS · 45 minute WAV, three distinct passes, shared position and clock",JSON.stringify({bytes:f.size,largest:f.largest,windows:w.length,elapsed_ms:Math.round(performance.now()-start)}))
}
run().catch(e=>{console.error(e);process.exitCode=1})
