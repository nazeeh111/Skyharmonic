// Score synthetic curved and climbing flights. Never accepts real recordings.
"use strict"
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path")
const {analyze,C}=require("./refinement.cjs"),{proposal}=require("./turning-fit.cjs")
const {generate}=require("./turning-scenes.cjs")
const root=path.resolve(__dirname,".."),dir=path.join(root,".local","turning")
const read=name=>fs.readFileSync(path.join(root,name))
const hash=v=>require("node:crypto").createHash("sha256").update(v).digest("hex")
const encode=x=>JSON.stringify(x)+"\n"
const files=()=>Object.fromEntries(["docs/turning-design.md","tools/turning.cjs","tools/turning-scenes.cjs",
  "tools/turning-fit.cjs","tools/refinement.cjs","tools/engine.cjs","web/inference.js","web/refine.js",
  "web/phase.js","web/compute.js","web/scan.js","web/library.js","web/map.js"].map(k=>[k,hash(read(k))]))
const controls=["removed","swapped","slip"]
const seeds=Array.from({length:24},(_,i)=>8201+i)
function inputs(seed,donor){
  const {items:[a,b],removed}=generate(seed)
  const swapped={...b,y:generate(donor).items[1].y}
  const slip={...b,tracks:b.tracks.map(t=>t.map(([s,...q])=>[s+(seed%2?4:-4),...q]))}
  assert.notDeepEqual(b.y,swapped.y)
  for(const d of [a,b])assert.deepEqual(...d.tracks.map(t=>t.map(p=>[p[0],p[3]])))
  return {a,b,removed,swapped,slip}
}
async function solve(seed,donor){
  const set=inputs(seed,donor)
  const match=async d=>(await C.run({type:"match",items:[d]},()=>{}))[0]
  const a=await match(set.a)
  const runs={}
  for(const name of ["b",...controls]){
    const b=await match(set[name])
    const r=analyze(a,b,false)
    r.curve=proposal([a,b],r)
    runs[name]=r
  }
  return {seed,donor,runs}
}
function score({seed,donor,runs}){
  const truth=generate(seed,true),r=runs.b
  function error(q){
    const dx=Math.hypot(q.x-truth.x,q.y-truth.y),dt=Math.abs(q.offset-truth.offset)
    return {centimetres:Math.ceil(dx*100),milliseconds:Math.ceil(dt*1000),inside:dx<=250&&dt<=2}
  }
  const row={seed,donor,decision:r.reason||"answer",motion:r.passes.map((p,i)=>
    [p.frames,p.eligible,p.matched,p.paths.includes(truth.sources[i])]),controls:{}}
  if(r.base){
    const grid=r.base.point,phase=r.phase?.point||grid,curve=r.curve||phase
    row.area=r.base.area
    row.parts=r.parts
    row.assignment=r.paths.every((v,i)=>v===truth.sources[i])
    row.errors={grid:error(grid),ridge:error(r.ridge?.point||grid),phase:error(phase),curve:error(curve)}
    row.kept=[!!r.ridge?.accepted,!!r.phase?.accepted,!!r.curve]
    row.used=r.phase?.used||0
    row.edge=r.phase?.edge??null
    row.movement=[Math.round(100*Math.hypot(curve.x-phase.x,curve.y-phase.y)),Math.round(1000*Math.abs(curve.offset-phase.offset))]
  }
  for(const key of controls){
    const q=runs[key]
    row.controls[key]={decision:q.reason||"answer",second:q.passes[1].matched,
      kept:[!!q.ridge?.accepted,!!q.phase?.accepted,!!q.curve]}
  }
  return row
}
function save(name,value){
  const dst=path.join(dir,name)
  fs.writeFileSync(dst,encode(value),{flag:"wx",mode:0o600})
  assert.deepEqual(JSON.parse(fs.readFileSync(dst)),value)
}
async function run(){
  const [mode,stamp]=process.argv.slice(2)
  assert(process.argv.length<=4&&[undefined,"--dev","--lock","--resume","--score"].includes(mode))
  const dev=mode==="--dev",local=mode&&!dev,scoring=mode==="--score"
  assert(scoring?typeof stamp==="string"&&/^[0-9a-f]{64}$/.test(stamp):stamp===undefined)
  const file=path.join(dir,"lock.json"),pins=files()
  if(local)fs.mkdirSync(dir,{recursive:true,mode:0o700})
  if(scoring)assert.equal(hash(fs.readFileSync(file)),stamp)
  if(local&&!scoring)assert(!fs.existsSync(file))
  const group=dev?[301,302]:seeds,items=[],digests=[]
  for(const [i,seed] of group.entries()){
    const donor=group[(i+1)%group.length],name=seed+".json"
    const target=path.join(dir,name)
    let row
    if(scoring||mode==="--resume"&&fs.existsSync(target)){
      const raw=fs.readFileSync(target),frozen=JSON.parse(raw)
      assert.equal(hash(raw),hash(encode(frozen)))
      assert.deepEqual(frozen.files,pins)
      row=frozen.row
      assert(row.seed===seed&&row.donor===donor)
    }else{
      row=await solve(seed,donor)
      if(local)save(name,{files:pins,row})
    }
    digests.push([seed,hash(encode({files:pins,row}))])
    items.push(row)
    console.log(scoring?"Reading":"Computed",i+1,"of",group.length,"turning scenarios")
  }
  assert.deepEqual(files(),pins)
  const manifest={files:pins,entries:digests},seal=hash(encode(manifest))
  if(local&&!scoring){
    save("lock.json",manifest)
    console.log("Frozen before reveal",seal)
    return
  }
  if(scoring){
    assert.equal(seal,stamp)
    assert.deepEqual(manifest,JSON.parse(fs.readFileSync(file)))
  }
  const result={files:pins,seal,rows:items.map(score)}
  if(dev){console.log(JSON.stringify(result.rows));return}
  if(scoring)save("summary.json",result)
  else assert.deepEqual(result,JSON.parse(read("results/turning.json")))
  console.log("PASS · turning and climbing trials, every control and forecast digest")
}
module.exports={inputs,solve,score}
if(require.main===module)run().catch(e=>{
  console.error(e.name,e.code||"",String(e.stack).split("\n").filter(v=>v.includes("turning.cjs:")).map(v=>v.split("turning.cjs:").pop()))
  process.exitCode=1
})
