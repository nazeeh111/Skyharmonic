// Regenerate fixed, simulated two-pass clips. No recording/file arguments.
// Keep all keys outside the fitting module. Separate the score and solve.
"use strict"
const fs=require("node:fs"),path=require("node:path"),assert=require("node:assert/strict")
const hash=data=>require("node:crypto").createHash("sha256").update(data).digest("hex")
const root=path.resolve(__dirname,"..")
const read=name=>fs.readFileSync(path.join(root,name))
const {SkyMatch:M,SkyCompute:C}=require("./engine.cjs")()
const Phase=new Function("SkyMatch",read("web/phase.js")+";return SkyPhase")(M)
const R=new Function("SkyMatch","SkyPhase",read("web/refine.js")+";return SkyRefine")(M,Phase)
const {generate}=require("./precision-scenes.cjs")
const inputs=()=>Object.fromEntries(["docs/refinement-design.md","tools/engine.cjs","tools/refinement.cjs",
  "tools/precision-scenes.cjs","web/inference.js","web/phase.js","web/compute.js","web/refine.js"].map(k=>[k,hash(read(k))]))
const files=inputs()
const labels=["both","removed","swapped","late"]
const seeds=Array.from({length:24},(_,i)=>4101+i)
const dev=[201,202,203,204]
const list=group=>group.flatMap(seed=>[false,true].map(stress=>({seed,stress,donor:group[(group.indexOf(seed)+1)%group.length]})))
function inputsFor(seed,stress,donor){
  const {items:[a,b],removed}=generate(seed,stress,false)
  const other=generate(donor,stress,false).items[1]
  assert.notEqual(seed,donor)
  const swapped={...b,y:other.y}
  const late={...b,tracks:b.tracks.map(t=>t.map(([u,...args])=>[u-7200,...args]))}
  assert.notDeepEqual(b.y,other.y)
  assert.equal(b.tracks[0][0][3],b.tracks[1][0][3])
  assert.equal(a.tracks[0][0][3],a.tracks[1][0][3])
  return {a,both:b,removed,swapped,late}
}
function grid(at,result){
  const point={x:at.x,y:at.y,offset:at.offset}
  const cells=[],shared=[]
  for(const [i,inside] of result.all.region.entries()){
    if(inside)cells.push(i)
    for(let d=-30;d<=30;d++)if(M.supports(result,i,d))shared.push(i*61+d+30)
  }
  assert(cells.length&&shared.length)
  const {lo,hi,area}=result.all
  return {point,lo,hi,area,cells,shared}
}
function analyze(a,b,full){
  M.validateSession([a,b])
  const items=[a,b],r=M.combine(items.map(i=>i.result))
  const passes=items.map(item=>({
    frames:item.trace.path.length,eligible:!item.trace.reason,
    matched:!!item.result.all,paths:item.result.matches?.map(m=>m.id)||[]}))
  if(r.reason)return {passes,reason:passes[0].matched?passes[1].matched?"conflict":"second":"first"}
  const start=r.all.parts[0]
  const fits=items.map(item=>R.assignment(item,start))
  const phase=R.polish(items,fits,start),ridge=R.polish(items,fits,start,false)
  const base=full?grid(start,r):{point:{x:start.x,y:start.y,offset:start.offset},area:r.all.area}
  return {passes,reason:null,base,phase,ridge,paths:fits.map(f=>f?.id??null),parts:r.all.parts.length}
}
async function scene(spec){
  const set=inputsFor(spec.seed,spec.stress,spec.donor)
  const solve=async item=>(await C.run({type:"match",items:[item]},()=>{}))[0]
  const a=await solve(set.a),runs={}
  for(const key of labels){
    const b=await solve(set[key])
    runs[key]=analyze(a,b,key==="both")
  }
  return {spec,runs}
}

function score(solved){
  const {spec,runs}=solved
  const {truth}=generate(spec.seed,spec.stress)
  const x=truth.x,y=truth.y,b=truth.offset
  const cell=Math.floor((x+10000)/M.step)+M.G*Math.floor((y+10000)/M.step)
  const mark=Math.round(b)
  const actual=runs.both
  function error(p){
    const distance=Math.hypot(p.x-x,p.y-y),time=Math.abs(p.offset-b)
    return {centimetres:Math.ceil(distance*100),milliseconds:Math.ceil(time*1000),inside:distance<=250&&time<=2}
  }
  function diagnostic(d){
    if(!d)return {evaluated:false,kept:false}
    return {evaluated:true,kept:d.accepted,phase:d.used,steps:d.steps,edge:d.edge,checks:d.checks,clock_residual_permille:Math.round(1000*d.clockResidual),
      centimetres:Math.round(d.distance*100),shift_ms:Math.round(1000*Math.abs(d.shift)),
      ppm:[d.before,d.after,d.measuredBefore,d.measuredAfter].map(e=>Math.round(e*1e6))}
  }
  const row={...spec,first:actual.passes[0].matched,decision:actual.reason||"answer",
    motion:actual.passes.map((p,i)=>[p.frames,p.eligible,p.matched,p.paths.includes(truth.sources[i])]),
    controls:{}}
  if(actual.base){
    const base=actual.base
    row.area=base.area;row.span=base.hi-base.lo;row.parts=actual.parts
    row.support=[base.cells.includes(cell),base.lo<=mark&&mark<=base.hi,base.shared.includes(cell*61+mark+30)]
    row.assignment=actual.paths.every((q,j)=>q===truth.sources[j])
    row.grid=error(base.point)
    for(const k of ["ridge","phase"])row[k]={...diagnostic(actual[k]),error:error(actual[k]?.point||base.point)}
  }
  for(const key of labels.slice(1)){
    const a=runs[key]
    row.controls[key]={decision:a.reason||"answer",second:a.passes[1].matched,
      compared:!!a.phase,adjusted:!!a.phase?.accepted}
  }
  return row
}
const encode=obj=>JSON.stringify(obj)+"\n"
const id=q=>q.seed+"-"+Number(q.stress)
function persist(file,value){
  fs.writeFileSync(file,encode(value),{flag:"wx",mode:0o600})
  assert.deepEqual(JSON.parse(fs.readFileSync(file)),value)
}
const local=path.join(root,".local/refinement")
async function run(){
  const [mode,stamp]=process.argv.slice(2)
  if(mode==="--dev"){
    for(const spec of list(dev)){
      const result=score(await scene(spec))
      console.log(spec.seed,spec.stress,result.decision,result.grid?.centimetres,
        result.ridge?.error.centimetres,result.phase?.error.centimetres,result.phase?.phase,
        labels.slice(1).map(k=>result.controls[k].decision).join(","))
    }
    return
  }
  assert(process.argv.length<=4&&[undefined,"--lock","--resume","--score"].includes(mode))
  const saved=mode==="--score",repeat=mode===undefined
  assert(saved?typeof stamp==="string"&&/^[a-f0-9]{64}$/.test(stamp):stamp===undefined)
  const entries=[],summary=path.join(local,"lock.json")
  assert.equal(list(seeds).length,48)
  assert.deepEqual(list(seeds).filter(r=>r.stress).map(r=>r.donor).sort(),seeds)
  if(!repeat)fs.mkdirSync(local,{recursive:true,mode:0o700})
  if(saved)assert.equal(hash(fs.readFileSync(summary)),stamp)
  if(!repeat&&!saved)assert(!fs.existsSync(summary))
  for(const spec of list(seeds)){
    const file=path.join(local,id(spec)+".json")
    let row
    if(saved||mode==="--resume"&&fs.existsSync(file)){
      const kept=JSON.parse(fs.readFileSync(file))
      assert.deepEqual(kept.files,files);assert.deepEqual(kept.row.spec,spec);row=kept.row
    }else{
      row=await scene(spec)
      if(!repeat)persist(file,{files,row})
    }
    entries.push(row)
    console.log(saved?"Read lock":"Computed",entries.length,"of 48 two-pass scenarios")
  }
  assert.deepEqual(inputs(),files)
  const manifest={files,entries:entries.map(a=>[id(a.spec),hash(encode({files,row:a}))])}
  const expected=hash(encode(manifest))
  if(saved){assert.equal(expected,stamp);assert.deepEqual(JSON.parse(fs.readFileSync(summary)),manifest)}
  if(!repeat&&!saved){
    persist(summary,manifest)
    console.log("Frozen before reveal",expected)
    return
  }
  const result={files,seal:expected,rows:entries.map(score)}
  if(saved)persist(path.join(local,"summary.json"),result)
  else assert.deepEqual(result,JSON.parse(read("results/refinement.json")))
  console.log("PASS · all simulated outcomes and controls")
}
module.exports={R,M,C,Phase,analyze,scene,score,generate,inputsFor,list}
if(require.main===module)run().catch(e=>{console.error(e.message.slice(0,180),e.stack.split("\n").find(v=>v.includes("refinement.cjs:")));process.exitCode=1})
