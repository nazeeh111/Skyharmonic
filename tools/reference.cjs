// An unseen set of simulated clocks and recording channels.
"use strict"
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path")
const {generate}=require("./turning-scenes.cjs"),{scene}=require("./reach.cjs")
const {SkyMatch:M,SkyCompute:C}=require("./engine.cjs")()
const root=path.resolve(__dirname,".."),dir=path.join(root,".local","reference")
const read=f=>fs.readFileSync(path.join(root,f))
const hash=x=>require("node:crypto").createHash("sha256").update(x).digest("hex")
const encode=x=>JSON.stringify(x)+"\n"
const files=()=>Object.fromEntries(["docs/reference-design.md","docs/reach-design.md","tools/reference.cjs",
  "tools/reach.cjs","tools/engine.cjs","tools/turning-scenes.cjs","web/inference.js","web/map.js",
  "web/library.js","web/compute.js","web/scan.js","web/reach.js","web/reference.js"].map(f=>[f,hash(read(f))]))
const pins=files()
const Reach=new Function("SkyMatch",read("web/reach.js")+";return SkyReach")(M)
const Bound=new Function(read("web/reference.js")+";return SkyReference")()
const seeds=Array.from({length:48},(_,i)=>20201+i)
const errors=[0,.5,1,2,2.5,3,5]
function alter(y){
  const out=new Float32Array(y.length)
  let state=0
  for(let j=0;j<y.length;j++){
    const x=y[j]+.45*(y[j-37]||0)-.24*(y[j-139]||0)
    state=.73*state+.27*x
    out[j]=Math.round(2047*Math.tanh(3*state))/2048
  }
  return out
}
function share(x){return Math.round(1e9*x)}
async function measure(group){
  const passes=group.map(p=>p.result)
  const j=passes.findIndex(r=>!r.joint)
  if(j>=0)return {decision:"pass"+(j+1)}
  const r=M.combine(passes)
  if(!r.all)return {decision:"conflict"}
  const report=await Reach.run({type:"reach",passes:passes.map(p=>p.joint)})
  assert(!report.reason)
  const trim=p=>[p.x,p.y,p.offset]
  const full=report.full,robust=report.robust
  const clock=errors.map(d=>{
    const q=Bound.evaluate(report.times,full.inside,d,full.offset)
    return [share(q.original),share(q.here.value),share(q.any.value)]
  })
  assert.equal(clock[0][0],clock[0][1])
  assert.equal(clock[0][0],share(full.lines[0].both))
  return {decision:"answer",base:trim(r.all.parts[0]),full:trim(full),robust:robust?trim(robust):null,
    floor:robust?share(robust.minimum):null,clock}
}
async function solve(seed,donor){
  const {a,b,c}=scene(seed,donor),out={}
  for(const key of ["plain","echo"]){
    const samples=[a,b,c].map(({y,tracks,utc})=>({y:key==="plain"?y:alter(y),tracks,utc}))
    const items=await C.run({type:"match",items:samples},()=>{})
    out[key+"2"]=await measure(items.slice(0,2))
    out[key+"3"]=await measure(items)
  }
  return {seed,donor,out}
}
function grade({seed,donor,out}){
  const key=generate(seed,true)
  assert(Math.abs(key.offset)<=27)
  function score(p){
    if(p===null)return null
    const [x,y,t]=p,dx=Math.hypot(x-key.x,y-key.y)
    const dt=t-key.offset
    const hits=[-3,0,3].map(v=>dx<=250&&Math.abs(dt-v)<=2)
    assert(!(hits[0]&&hits[2]))
    return [Math.ceil(dx*100),Math.ceil(Math.abs(dt)*1000),...hits]
  }
  const rows={}
  for(const [name,q] of Object.entries(out)){
    const {decision,base,full,robust,floor,clock}=q
    rows[name]=decision==="answer"?{decision,floor,clock,errors:[score(base),score(full),score(robust)]}:{decision}
  }
  return {seed,donor,rows}
}
function lock(name,data){
  const file=path.join(dir,name)
  fs.writeFileSync(file,encode(data),{flag:"wx",mode:0o600})
  assert.equal(hash(fs.readFileSync(file)),hash(encode(data)))
}
async function main(){
  const [mode,seal]=process.argv.slice(2)
  const dev=mode==="--dev",scoring=mode==="--score",keep=!!mode&&!dev
  assert([undefined,"--lock","--resume","--score","--dev"].includes(mode))
  assert(process.argv.length<=4&&(scoring?/^[0-9a-f]{64}$/.test(seal):seal===undefined))
  const manifest=path.join(dir,"lock.json")
  if(keep){
    fs.mkdirSync(dir,{recursive:true,mode:0o700})
    if(mode==="--lock")assert.equal(fs.readdirSync(dir).length,0)
    if(scoring)assert.equal(hash(fs.readFileSync(manifest)),seal)
    else assert(!fs.existsSync(manifest))
  }
  const cases=dev?[301,302]:seeds,answers=[],entries=[]
  for(const [i,seed] of cases.entries()){
    const donor=cases[(i+1)%cases.length],name=seed+".json",p=path.join(dir,name)
    let row
    if(scoring||mode==="--resume"&&fs.existsSync(p)){
      const previous=JSON.parse(fs.readFileSync(p))
      assert.deepEqual(previous.files,pins)
      row=previous.row
      assert(row.seed===seed&&row.donor===donor)
      assert.equal(hash(fs.readFileSync(p)),hash(encode(previous)))
    }else{
      row=await solve(seed,donor)
      if(keep)lock(name,{files:pins,row})
    }
    entries.push([seed,hash(encode({files:pins,row}))])
    answers.push(row)
    console.log(scoring?"Verifying":"Computed",i+1,"of",cases.length,"paired channels")
  }
  assert.deepEqual(pins,files())
  const data={files:pins,entries},stamp=hash(encode(data))
  if(keep&&!scoring){
    lock("lock.json",data)
    console.log("All centres frozen",stamp)
    return
  }
  if(scoring){
    assert.equal(stamp,seal)
    assert.deepEqual(data,JSON.parse(fs.readFileSync(manifest)))
  }
  const result={files:pins,seal:stamp,entries,rows:answers.map(grade)}
  if(!dev){
    if(scoring)lock("summary.json",result)
    else assert.deepEqual(result,JSON.parse(read("results/reference.json")))
  }
  console.log("PASS · paired channels, clock bounds, every outcome and alternate time")
}
module.exports={alter,solve,grade}
if(require.main===module)main().catch(e=>{
  console.error(e.name,String(e.message).slice(0,150),String(e.stack).split("\n").filter(s=>s.includes(".cjs:")).slice(0,3))
  process.exitCode=1
})
