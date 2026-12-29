// Local benchmark. No queries, input filenames, coordinates or identities
// are written to the report. See docs/runtime-design.md.
"use strict"
const fs=require("node:fs"),path=require("node:path"),os=require("node:os")
const assert=require("node:assert/strict"),crypto=require("node:crypto")
const {inflateSync}=require("node:zlib")
const root=path.resolve(__dirname,"..")
const {SkyLibrary,SkyMap,SkyMatch:M}=require("./engine.cjs")()
const names=["docs/runtime-design.md","tools/engine.cjs","tools/benchmark.cjs","web/library.js","web/map.js",
  "web/inference.js","web/scan.js","web/compute.js"]
const files=()=>Object.fromEntries(names.map(n=>[n,crypto.createHash("sha256").update(fs.readFileSync(path.join(root,n))).digest("hex")]))
const wrap=(name,body)=>{
  const start=process.hrtime.bigint(),cpu=process.cpuUsage()
  const finish=value=>{
    const elapsed=Number(process.hrtime.bigint()-start),used=process.cpuUsage(cpu)
    assert(Number.isSafeInteger(elapsed)&&elapsed>0)
    return {name,wall_ns:elapsed,cpu_us:used.user+used.system,value}
  }
  const out=body()
  return out&&typeof out.then==="function"?out.then(finish):finish(out)
}
const timing=({wall_ns,cpu_us})=>[wall_ns,cpu_us]

// Pre-change search in web/library.js from 65f50b8216955d92b966b87692f44e972bf53bbb.
function reference(lookup,q){
  const out=[]
  for(const f of lookup.values())if([f.call,f.hex,f.reg,f.model].some(x=>x.startsWith(q)))out.push(f)
  out.sort((a,b)=>Number(b.call===q)-Number(a.call===q)||Number(b.hex===q)-Number(a.hex===q)||b.n-a.n||a.id-b.id)
  return out.slice(0,40)
}

function lookupFrom(file){
  const trailer=file.read(file.size-44,44)
  const n=trailer.readUInt32LE(32)
  assert(n>0&&n<=32*1024*1024)
  const data=file.read(file.size-44-n,n)
  assert(crypto.createHash("sha256").update(data).digest().equals(trailer.subarray(0,32)))
  const rows=JSON.parse(inflateSync(data,{maxOutputLength:128*1024*1024}))
  const lookup=new Map()
  for(const [id,hex,reg,model,name,call,t0,t1,n,covered,gaps,max_gap,start,len] of rows.flights)
    lookup.set(id,{id,hex,reg,model,name,call,t0,t1,n,covered,gaps,max_gap,start,len})
  return lookup
}
function search(db,file){
  // Load a completely separate copy of the directory for the old scan.
  const lookup=lookupFrom(file)
  assert.equal(lookup.size,db.summary.flights)
  const fields=["call","hex","reg","model"],rows=Array.from(lookup.values())
  let seed=10729
  const draw=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return Math.floor(seed*rows.length/4294967296)}
  const cases=[]
  for(let j=0;j<160;j++){
    const field=fields[j%4],length=[2,3,Infinity][Math.floor(j/4)%3]
    let q="",tries=0
    do{q=rows[draw()][field];assert(tries++<rows.length)}while(q.length<3)
    cases.push({q:q.slice(0,length),kind:field,width:Number.isFinite(length)?String(length):"full"})
  }
  const check=(a,b)=>{
    const same=(x,y)=>x.id===y.id&&x.n===y.n&&x.hex===y.hex&&x.reg===y.reg&&x.call===y.call&&x.model===y.model
    assert(a.length===b.length&&a.every((v,j)=>same(v,b[j])),"Lookup results differ")
    return a.length
  }
  const first=wrap("build",()=>db.find("ZZZZ-BENCHMARK"))
  check(first.value,reference(lookup,"ZZZZ-BENCHMARK"))
  for(const q of ["","K","ZZZZ-NOMATCH","a3","00","A3","AB","ZX-","AA1","B77","S7","F7","9A","UA","B3","Z00"])
    check(db.find(q),reference(lookup,q))
  const observations=[]
  for(let round=0;round<2;round++){
    // The same probe runs in opposite method order on the reverse pass.
    const order=round?[...cases].reverse():cases
    for(const [k,{q,kind,width}] of order.entries()){
      const scan=()=>wrap("scan",()=>reference(lookup,q))
      const index=()=>wrap("indexed",()=>db.find(q))
      const indexedFirst=k%2===0
      const [a,b]=indexedFirst?[index(),scan()]:[scan(),index()]
      const hits=check(a.value,b.value)
      assert(hits>0&&hits<=40)
      observations.push({kind,width,hits,indexedFirst,indexed:timing(indexedFirst?a:b),scan:timing(indexedFirst?b:a)})
    }
    console.error("Compared",observations.length,"ordered searches.")
  }
  return {first:timing(first),segments:lookup.size,unique:new Set(cases.map(r=>r.q)).size,
    typed_bytes:4*(2*(128+16384+65536)+lookup.size*12),observations}
}
function reader(source){
  const fd=fs.openSync(source,"r"),size=fs.fstatSync(fd).size
  let bytes=0,calls=0
  function read(a,n){
    assert(a>=0&&n>0&&a+n<=size)
    const buf=Buffer.alloc(n)
    assert.equal(fs.readSync(fd,buf,0,n,a),n)
    bytes+=n;calls++
    return buf
  }
  return {size,read,stamps:()=>[bytes,calls],close:()=>fs.closeSync(fd),
    slice(a,b){return {arrayBuffer:async()=>read(a,b-a).buffer}}}
}
async function disk(source){
  const file=reader(source)
  try{
    assert.equal(file.size,935569270,"Use the complete December 15 benchmark day")
    const start=await wrap("directory",()=>SkyLibrary.open(file))
    const db=start.value,opened=file.stamps()
    const {positions,flights,histogram,t0}=db.summary
    assert.equal(positions,46716427)
    assert.equal(flights,105551)
    assert.equal(histogram.reduce((a,b)=>a+b[1],0),positions)
    const lookups=search(db,file)
    const frames=[]
    for(const [hour,box] of [[16.5,[-89,33,-60,49]],[10.5,[-6,48,6,55]],[2,[125,26,147,44]],[5,[157,-40,-158,30]]]){
      const clock=86400*Math.floor(t0/86400)+hour*3600
      const read=()=>db.windowAt(clock,box.join(","))
      const before=file.stamps()
      const first=await wrap("viewport",read)
      const middle=file.stamps()
      const again=await wrap("repeat",read)
      const after=file.stamps()
      assert.deepEqual(middle,after)
      const frame=first.value
      assert.deepEqual(again.value,frame)
      const choice=frame.flights.find(f=>f.points.length>1&&SkyMap.position(f.points,clock))
      assert(choice,"Missing indexed airborne sample")
      const track=await db.track(choice.id)
      const z=SkyMap.position(track.points,clock),v=SkyMap.position(choice.points,clock)
      assert(z&&v&&z.p.every((a,i)=>a===v.p[i]),"Track and window disagree")
      let breaks=0,brackets=0
      for(let j=1;j<track.points.length;j++){
        const a=track.points[j-1],b=track.points[j]
        const ok=SkyMap.canJoin(a,b)
        assert.equal(!!SkyMap.position(track.points,(a[0]+b[0])/2),ok)
        if(ok)brackets++;else breaks++
      }
      frames.push({first:timing(first),repeat:timing(again),bytes:middle[0]-before[0],reads:middle[1]-before[1],
        extra:after[0]-middle[0],segments:frame.flights.length,sampled:frame.capped,brackets,breaks})
      console.error("Checked real region",frames.length)
    }
    const corrupt={size:file.size,slice(a,b){return {arrayBuffer:async()=>{
      const x=await file.slice(a,b).arrayBuffer()
      if(b===file.size)new Uint8Array(x)[0]^=1
      return x
    }}}}
    await assert.rejects(SkyLibrary.open(corrupt),/checksum/)
    return {archive_bytes:file.size,positions,flights,open:timing(start),directory_bytes:opened[0],
      directory_reads:opened[1],frames,lookups,corrupt_rejected:true}
  }finally{file.close()}
}
async function match(){
  const test=M.examplePass(0),second=M.examplePass(1),steady=M.example("steady")
  const trace=y=>M.trace(M.spectrum(y))
  const other=trace(second.y)
  assert(!other.reason&&trace(steady.y).reason)
  const k=Math.floor((1240+10000)/M.step)+M.G*Math.floor((1550+10000)/M.step)
  let expected
  const samples=[]
  for(let j=0;j<=5;j++){
    const one=wrap("pitch",()=>trace(test.y))
    const a=await wrap("rank",()=>M.rank(one.value,test.tracks))
    const b=await wrap("crossing",()=>M.rank(other,second.tracks))
    const c=wrap("combine",()=>M.combine([a.value,b.value]))
    const first=a.value.all,both=c.value.all
    assert(first.parts.length===2&&both.parts.length===1&&M.supports(c.value,k,7))
    const values=[first.area,first.lo,first.hi,both.area,both.lo,both.hi,one.value.path.length]
    if(!j)expected=values
    else{
      assert.deepEqual(values,expected)
      samples.push({extract:timing(one),first:timing(a),second:timing(b),combine:timing(c)})
    }
    console.error(j?"Timed solve "+j:"Warm-up solve")
  }
  return {seconds:42,passes:2,steady_declined:true,observed:expected,samples}
}
async function run(source){
  const hardware=()=>({runtime:process.version,cpu:os.cpus()[0].model,processors:os.cpus().length,
       ramGiB:Math.round(os.totalmem()/2**30),arch:os.arch(),system:os.platform(),kernel:os.release().split(".")[0]})
  const observation=()=>({day:new Date().toISOString().slice(0,10),load:os.loadavg().map(x=>Math.round(x))})
  const input=files(),machine=hardware(),begin=observation()
  const archive=source?await disk(source):null
  const solver=await match()
  assert.deepEqual(files(),input)
  return {files:input,machine,begin,end:observation(),archive,solver}
}
module.exports={reference,search,match,reader,disk,run}
if(require.main===module){
  if(process.argv.length>3)throw Error("Use node tools/benchmark.cjs [complete-day.sky]")
  run(process.argv[2]).then(r=>console.log(JSON.stringify(r))).catch(e=>{
    console.error("Benchmark stopped.",e.name,e.code||"",String(e.stack).split("\n").filter(l=>l.includes("benchmark.cjs")&&l.trim().startsWith("at")).map(l=>l.split("benchmark.cjs:").pop()).join(" "))
    process.exitCode=1
  })
}
