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
 assert(r.matches.every(m=>m.best.check<=.015&&m.best.check<=.75*r.smooth))
 assert(!r.matches.some(m=>m.id===2))
 for(const p of r.all.parts)assert(p.lo>=-30&&p.hi<=30&&p.lo<=p.hi)
 const inside=(x,y)=>r.all.region[Math.floor((x+10000)/M.step)+M.G*Math.floor((y+10000)/M.step)]
 assert(inside(1240,1550)&&inside(1240,-1550))
 assert(r.all.lo<=7&&r.all.hi>=7&&r.all.parts.length>=2)
 assert(Math.abs(r.matches.reduce((a,b)=>a+b.weight,0)-1)<1e-6)
 console.log("PASS · PCM to pitch to joint region, both mirrors, source and time",r.all.area,r.all.lo,r.all.hi)
 // Compare the closed-form, within-segment travel time to a separate
 // bisection solver on approaching, receding and climbing trajectories.
 for(const c of [333,340,347])for(const v of [-290,-90,75,258]){
   const line=t=>[t,550+t*v,-234-23*t,624+5*t]
   const raw=[-20,20].map(line)
   M.prediction(M.prepare(raw),100,-80,c,curve)
   for(let t=5;t<=13;t+=.5){
     let l=-20,h=20
     const range=t=>Math.hypot(line(t)[1]-100,line(t)[2]+80,line(t)[3])
     for(let j=0;j<60;j++){
       const middle=(l+h)*.5
       if(middle+range(middle)/c<t)l=middle;else h=middle
     }
     const radial=(range(l+.0001)-range(l-.0001))/.0002
     assert(Math.abs(Math.exp(curve[(t+30)*2])-c/(c+radial))<1e-6)
   }
 }
 const accelerating=[[-20,1000,0,680],[0,3000,0,680],[20,5800,0,680]]
 M.prediction(M.prepare(accelerating),0,0,340,curve)
 let lower=-20,upper=0
 for(let i=0;i<60;i++){
   const t=(lower+upper)/2
   if(t+Math.hypot(3000+100*t,680)/340<8.5)lower=t;else upper=t
 }
 const x0=3000+100*lower
 assert(Math.abs(Math.exp(curve[77])-340/(340+100*x0/Math.hypot(x0,680)))<1e-7)
 const cases=[ex,M.examplePass(1),M.examplePass(2)]
 M.validateSession(cases)
 assert.throws(()=>M.validateSession([ex,{...ex,y:ex.y.slice(1),utc:ex.utc+480}]),/same audio/)
 assert.throws(()=>M.validateSession([ex,{...ex,utc:ex.utc+600}]),/same audio/)
 assert.throws(()=>M.validateSession([ex,{...cases[1],utc:ex.utc+30}]),/overlap/)
 assert.throws(()=>M.validateSession([ex,{...cases[1],utc:ex.utc+2700}]),/45 minutes/)
 const results=[r]
 const trueCell=Math.floor((1240+10000)/M.step)+M.G*Math.floor((1550+10000)/M.step)
 for(const clip of cases.slice(1)){
   results.push(await M.rank(read(clip.y),clip.tracks))
   const joint=M.combine(results)
   assert(!joint.reason,joint.reason)
   assert(joint.all.lo<=7&&joint.all.hi>=7)
   assert(joint.all.region[trueCell]&&M.supports(joint,trueCell,7))
   assert(joint.all.area<r.all.area)
   assert(M.atOffset(joint,7).region[trueCell])
   assert(!M.atOffset(joint,-30))
   console.log("PASS · shared site and clock",results.length,joint.all.area,joint.all.lo,joint.all.hi)
 }
 // The two clips are plausible separately. Shifting the second clock by
 // 11 seconds creates overlapping marginal tails with no shared full fit.
 const incomplete=[0,14,29].map(t=>[t,2000+120*t,0,1000])
 const coverage=await M.rank(f,[incomplete])
 assert(29*(1+120/333)<f.path.at(-1).t-f.path[0].t)
 assert.deepEqual(coverage.reject,{coverage:1,shape:0})
 assert(!coverage.all)
 console.log("PASS · a coarse travel bound cannot certify coverage of an entire pitch trace")
 const first=await M.rank(f,[ex.tracks[0]])
 const other=cases[1].tracks[0].map(([t,...xyz])=>[t-11,...xyz])
 const second=await M.rank(read(cases[1].y),[other])
 assert(first.all&&second.all)
 assert(!first.joint.some((w,i)=>w>0&&second.joint[i]>0))
 assert.match(M.combine([first,second]).reason,/disagree/)
 // Independently check the full pitch residual of every retained state,
 // including cells outside the displayed high-weight region.
 for(const [result,track,trace] of [[first,ex.tracks[0],f],[second,other,read(cases[1].y)]]){
   const {path}=trace
   for(let j=0;j<result.joint.length;j++){
     if(!result.joint[j])continue
     const k=Math.floor(j/61),offset=j%61-30
     const {x,y}=M.point(Math.floor(k/M.probes),k%M.probes)
     const valid=[333,340,347].some(c=>{
       const d=path.map(o=>Math.log(o.hz/M.soundAt(track,{x,y,offset,c},o.t)?.ratio))
       const mean=d.reduce((a,b)=>a+b,0)/d.length
       const rms=Math.sqrt(d.reduce((a,v)=>a+(v-mean)**2,0)/d.length)
       return rms<=result.limit+1e-10
     })
     assert(valid,"unsupported joint weight")
   }
   for(const p of result.matches[0].parts){
     const k=Math.floor((p.x+10000)/M.step)+M.G*Math.floor((p.y+10000)/M.step)
     assert(M.supports(result,k,p.offset))
   }
 }
 console.log("PASS · full pitch support at every kept cell and time, incompatible passes withheld")
 // Identical spatial and time marginals with disjoint joint support.
 const x=new Float64Array(M.G*M.G*M.probes*61),q=new Float64Array(x.length)
 x[0]=x[62]=q[1]=q[61]=1
 assert(M.combine([{joint:x},{joint:q}]).reason)
 // Each pass supports a different point in one displayed cell at one
 // clock second. Pooling before multiplication would give a false match.
 x.fill(0);q.fill(0);x[0]=q[61]=1
 assert(M.combine([{joint:x},{joint:q}]).reason)
 assert(M.combine([r,{reason:"absent"}]).reason)
 assert.throws(()=>M.atOffset(r,31))
 const early=M.atOffset(r,-20),late=M.atOffset(r,20)
 assert(early.parts[0].x<late.parts[0].x)
 console.log("PASS · contradictory joint states, failed pass, duplicate and timing guards")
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
 // A strong falling tone with curvature can defeat a straight sweep test.
 // Fit the same null on the measured frames, including any missing samples.
 for(const noise of [0,.03]){
   let phase=0,state=62698
   const bent=Float32Array.from(ex.y,(_,i)=>{
     const z=2*i/ex.y.length-1
     phase+=2*Math.PI*243*Math.exp(-.33*z+.08*z*z+.04*z*z*z)/M.rate
     state=(Math.imul(state,1664525)+1013904223)>>>0
     return .14*Math.sin(phase)+noise*(state/4294967296-.5)
   })
   const generic=read(bent)
   assert(!generic.reason&&M.drift(generic.path)>.01)
   if(noise)assert(M.bend(generic.path)<.002)
   const verdict=await M.rank(generic,[ex.tracks[0]])
   assert(verdict.reason&&!verdict.all)
   assert(verdict.limit<=.75*M.bend(generic.path))
 }
 console.log("PASS · smooth nonlinear sweep withheld")
 const shifted=ex.tracks.map(track=>track.map(([t,...p])=>[t+180,...p]))
 assert((await M.rank(f,shifted)).reason)
 assert((await M.rank(f,[])).reason)
 assert(read(new Float32Array(15*M.rate)).reason)
 assert.throws(()=>M.pcm(wav(ex.y).slice(0,211)))
 assert.throws(()=>M.pcm(wav(new Float32Array(8000))))
 console.log("PASS · time shift, empty tracks, silence, truncated and short files")
 if(process.argv[2])await archive(process.argv[2])
}
async function virtualReceiver(path){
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
   const cell=Math.floor((x+10000)/M.step)+M.G*Math.floor((y+10000)/M.step)
   return {audio,area,cell,f,tracks}
 }
 throw Error("No test geometry")
}
async function archive(path){
 const {f,tracks,cell}=await virtualReceiver(path)
 const result=await M.rank(f,tracks)
 console.log("Real traffic, generated sound, full candidate set",result.reason||[result.all.area,result.all.lo,result.all.hi])
 assert(!result.reason)
 assert(result.all.region[cell]&&result.all.lo<=4&&result.all.hi>=4)
 assert(M.supports(result,cell,4))
 console.log("PASS · virtual receiver in joint model projection")
}
module.exports={virtualReceiver}
if(require.main===module)run().catch(e=>{console.error(e);process.exitCode=1})
