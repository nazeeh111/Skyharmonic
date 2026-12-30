// Disjoint local locks. The diagnostic receives only position-clock grids.
"use strict"
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path")
const {generate}=require("./turning-scenes.cjs")
const {SkyMatch:M,SkyCompute:C}=require("./engine.cjs")()
const root=path.resolve(__dirname,".."),dir=path.join(root,".local","reach")
const read=f=>fs.readFileSync(path.join(root,f))
const hash=x=>require("node:crypto").createHash("sha256").update(x).digest("hex")
const encode=x=>JSON.stringify(x)+"\n"
const files=()=>Object.fromEntries(["docs/reach-design.md","tools/reach.cjs","tools/engine.cjs",
  "tools/turning-scenes.cjs","web/inference.js","web/map.js","web/library.js","web/compute.js",
  "web/scan.js","web/reach.js"].map(f=>[f,hash(read(f))]))
const pins=files()
const Reach=new Function("SkyMatch",read("web/reach.js")+";return SkyReach")(M)
const seeds=Array.from({length:24},(_,i)=>10201+i)
function scene(seed,donor){
  const {items:[a,b],removed}=generate(seed)
  const key=generate(seed,true),next=generate(seed+3000,true)
  const other=generate(seed+3000).items[0]
  const dt=key.offset-next.offset,dx=key.x-next.x,dy=key.y-next.y
  const c={y:other.y,tracks:other.tracks.map(path=>path.map(([t,x,y,z])=>[t+dt,x+dx,y+dy,z])),utc:a.utc+1200}
  const swapped={...b,y:generate(donor).items[1].y}
  const slip={...b,tracks:b.tracks.map(path=>path.map(([t,...p])=>[t+(seed%2?4:-4),...p]))}
  return {a,b,c,removed,swapped,slip}
}
const share=x=>Math.round(x*1e9)
function record(v){
  const {mask,offset,lines}=v
  return {mask,offset,weights:lines.map(l=>share(l.both))}
}
async function summarize(inputs){
  const passes=inputs.map(item=>item.result)
  const missing=passes.findIndex(p=>!p.joint)
  if(missing>=0)return {decision:"pass"+(missing+1)}
  const r=passes.length>1?M.combine(passes):passes[0]
  if(!r.all)return {decision:"conflict"}
  const {x,y,offset}=r.all.parts[0]
  const report=await Reach.run({type:"reach",passes:passes.map(p=>p.joint)})
  assert(!report.reason)
  return {decision:"answer",point:{x,y,offset},marginal:[share(report.place),share(report.time)],
    full:record(report.full),safe:report.robust?record(report.robust):null,missing:report.missing}
}
async function solve(seed,donor){
  const set=scene(seed,donor),comparisons={}
  const match=async p=>{await C.run({type:"match",items:[p]},()=>{});return p}
  const a=await match(set.a),c=await match(set.c)
  comparisons.one=await summarize([a])
  for(const name of ["b","removed","swapped","slip"]){
    const b=await match(set[name])
    M.validateSession([a,b,c])
    comparisons[name+"2"]=await summarize([a,b])
    comparisons[name+"3"]=await summarize([a,b,c])
  }
  return {seed,donor,comparisons}
}
function point(q){
  const [x,y,k]=q.mask,{u,v}=Reach.masks[k]
  return {x:(x+.5+u/25)*20000/192-10000,y:(y+.5+v/25)*20000/192-10000,offset:q.offset}
}
function grade(row){
  const key=generate(row.seed,true),comparisons={}
  function error(p){
    const d=Math.hypot(p.x-key.x,p.y-key.y),t=Math.abs(p.offset-key.offset)
    return [Math.ceil(d*100),Math.ceil(t*1000),d<=250&&t<=2]
  }
  for(const [name,r] of Object.entries(row.comparisons)){
    if(r.decision!=="answer"){comparisons[name]=r;continue}
    const {decision,point:p,marginal,full,safe,missing}=r
    const errors=["one","b2","b3"].includes(name)?
      [error(p),error(point(full)),safe?error(point(safe)):null]:null
    comparisons[name]={decision,marginal,full:full.weights,safe:safe?safe.weights:null,missing,errors}
  }
  return {seed:row.seed,donor:row.donor,comparisons}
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
    console.log(scoring?"Verifying":"Computed",i+1,"of",cases.length,"three-flight cases")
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
    else assert.deepEqual(result,JSON.parse(read("results/reach.json")))
  }
  console.log("PASS · original decisions, both centres, all omissions and faults")
}
module.exports={scene,solve,grade}
if(require.main===module)main().catch(e=>{
  console.error(e.name,String(e.message).slice(0,150),String(e.stack).split("\n").filter(s=>s.includes(".cjs:")).slice(0,3))
  process.exitCode=1
})
