// No network or hardware. Run with node tests/match.cjs [private-index.sky].
const vm=require("node:vm"),fs=require("node:fs"),assert=require("node:assert/strict")
function load(path,name){return vm.runInThisContext(fs.readFileSync("web/"+path+".js","utf8")+"\n;"+name)}
load("map","SkyMap")
const Library=load("library","SkyLibrary"),M=load("inference","SkyMatch")
function wav(y,rate=M.rate){
 const b=Buffer.alloc(44+2*y.length)
 b.write("RIFF");b.writeUInt32LE(b.length-8,4);b.write("WAVEfmt ",8);b.writeUInt32LE(16,16)
 b.writeUInt16LE(1,20);b.writeUInt16LE(1,22);b.writeUInt32LE(rate,24);b.writeUInt32LE(rate*2,28)
 b.writeUInt16LE(2,32);b.writeUInt16LE(16,34);b.write("data",36);b.writeUInt32LE(y.length*2,40)
 y.forEach((v,i)=>b.writeInt16LE(Math.round(v*32767),44+2*i))
 return b.buffer.slice(b.byteOffset,b.byteOffset+b.length)
}
const read=y=>M.trace(M.spectrum(M.pcm(wav(y))))
const run=async()=>{
 // Propagation inversion must be stable at a 40 s report gap.
 const curve=new Float64Array(130)
 const b=220/340,t=1.5,u=(t-Math.hypot(t*b,800*Math.sqrt(1-b*b)/340))/(1-b*b)
 const ratio=1/(1+220*220*u/(340*Math.hypot(800,u*220)))
 for(const gap of [4,40]){
   const raw=Array.from({length:40/gap+1},(_,i)=>-20+i*gap).map(t=>[t,t*220,0,800])
   M.prediction(M.prepare(raw),0,0,340,curve)
   assert(Math.abs(Math.exp(curve[63])-ratio)<1e-5)
 }
 const ex=M.example(),f=read(ex.y)
 assert(!f.reason&&f.path.length>125)
 const r=await M.rank(f,ex.tracks)
 assert(!r.reason&&r.matches[0].id===0)
 assert(r.matches.every(m=>m.best.check<=.015))
 assert(!r.matches.some(m=>m.id===2))
 for(const p of r.all.parts)assert(p.lo>=-30&&p.hi<=30&&p.lo<=p.hi)
 const inside=(x,y)=>r.all.region[Math.floor((x+10000)/M.step)+M.G*Math.floor((y+10000)/M.step)]
 assert(inside(1240,1550)&&inside(1240,-1550))
 assert(r.all.lo<=7&&r.all.hi>=7&&r.all.parts.length>=2)
 assert(Math.abs(r.matches.reduce((a,b)=>a+b.weight,0)-1)<1e-6)
 console.log("PASS · PCM to pitch to joint region, both mirrors, source and time",r.all.area,r.all.lo,r.all.hi)
 for(const mode of ["missing","steady"]){
   const {y,tracks}=M.example(mode)
   const verdict=await M.rank(read(y),tracks)
   assert(verdict.reason&&!verdict.all)
   console.log("PASS · no match",mode)
 }
 const chirp=Float32Array.from(ex.y,(_,j)=>{
   const t=j/M.rate
   return .14*Math.sin(2*Math.PI*(260-.8*t)*t)+.003*Math.sin(3100*t*t)
 })
 const reject=await M.rank(read(chirp),ex.tracks)
 assert(reject.reason&&!reject.all)
 console.log("PASS · linear sweep rejected")
 const shifted=ex.tracks.map(track=>track.map(([t,...p])=>[t+180,...p]))
 assert((await M.rank(f,shifted)).reason)
 assert((await M.rank(f,[])).reason)
 assert(read(new Float32Array(15*M.rate)).reason)
 assert.throws(()=>M.pcm(wav(ex.y).slice(0,211)))
 assert.throws(()=>M.pcm(wav(new Float32Array(8000))))
 console.log("PASS · time shift, empty tracks, silence, truncated and short files")
 if(process.argv[2])await archive(process.argv[2])
}
async function archive(path){
 const fd=fs.openSync(path,"r")
 let bytes=0
 const index=await Library.open({size:fs.statSync(path).size,slice(a,b){return {arrayBuffer:async()=>{
   const buf=new Uint8Array(b-a)
   assert.equal(fs.readSync(fd,buf,0,buf.length,a),buf.length)
   bytes+=b-a;return buf.buffer
 }}}})
 const day=Math.floor(index.summary.t0/86400)*86400
 const area={utc:day+16*3600,lat:40.64,lon:-73.78,height:5}
 const tracks=await M.nearby(index,area,42)
 fs.closeSync(fd)
 assert(tracks.length&&tracks.every(t=>t.length>=3))
 assert(bytes<.15*fs.statSync(path).size)
 console.log("PASS · indexed archive eligible fragments",tracks.length,"bytes",bytes)
 // Simulate a stationary receiver under an archive path. Do not inspect the
 // position of any real observer. Use a densely sampled independent phase
 // integral, not prediction() or the demo waveform.
 let success=false
 for(const track of tracks){
   const k=track.findIndex(q=>q[0]>=15)
   if(k<1||track[0][0]>-45||track.at(-1)[0]<55)continue
   const [,x,y,h]=track[k]
   if(Math.max(Math.abs(x),Math.abs(y))>8000||h>4000||h<400)continue
   const audio=new Float32Array(M.rate*42)
   let i=1,phase=0
   const dist=p=>Math.hypot(p[1]-x,p[2]-y,p[3])
   const arrival=p=>p[0]+dist(p)/340
   for(let j=0;j<audio.length;j++){
     const t=j/M.rate+4
     while(i<track.length-1&&arrival(track[i])<t)i++
     const a=track[i-1],b=track[i]
     let l=0,r=1
     for(let z=0;z<17;z++){
       const m=(l+r)/2
       if(arrival(a.map((v,u)=>v+(b[u]-v)*m))<t)l=m
       else r=m
     }
     phase=2*Math.PI*191*(a[0]+(b[0]-a[0])*(l+r)/2)
     audio[j]=.18*Math.sin(phase)+.01*Math.sin(1829*t*t)
   }
   const f=read(audio)
   if(f.reason)continue
   const result=await M.rank(f,tracks)
   console.log("Real traffic, generated sound, full candidate set",result.reason||[result.all.area,result.all.lo,result.all.hi])
   assert(!result.reason)
   const cell=Math.floor((x+10000)/M.step)+M.G*Math.floor((y+10000)/M.step)
   assert(result.all.region[cell]&&result.all.lo<=4&&result.all.hi>=4)
   console.log("PASS · virtual receiver in joint model projection")
   success=true;break
 }
 assert(success,"No test geometry")
}
run().catch(e=>{console.error(e);process.exitCode=1})
