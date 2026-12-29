/* Recreate the original grids. Commit complete predictive distributions
   before exposing the second pitch to the evaluator. Synthetic data only. */
"use strict"
const path=require("node:path"),fs=require("node:fs"),crypto=require("node:crypto")
const assert=require("node:assert/strict")
const R=require("./refinement.cjs"),T=require("./turning.cjs")
const {proposal}=require("./turning-fit.cjs")
const root=path.resolve(__dirname,"..")
const read=s=>fs.readFileSync(path.join(root,s))
const X=new Function("SkyMatch",read("web/transfer.js")+";return SkyTransfer")(R.M)
const hash=v=>crypto.createHash("sha256").update(v).digest("hex")
const encode=v=>JSON.stringify(v)+"\n"
const panels=["refinement","turning"]
const pins=()=>Object.fromEntries(["docs/unheard-design.md","web/transfer.js","tools/unheard.cjs",...[
  "tools/refinement.cjs","tools/turning.cjs","tools/turning-scenes.cjs","tools/turning-fit.cjs",
  "tools/precision-scenes.cjs","tools/engine.cjs","web/inference.js","web/phase.js","web/refine.js",
  "web/compute.js","web/scan.js","web/library.js","web/map.js"]].map(name=>[name,hash(read(name))]))
const files=pins()
function mark(result){
  if(!result.models)return hash(encode(result.reason))
  const fields={...result,models:{}}
  for(const [key,q] of Object.entries(result.models)){
    fields.models[key]={kept:q.kept,columns:q.columns.map(v=>hash(Buffer.from(v.buffer,v.byteOffset,v.byteLength)))}
  }
  return hash(encode(fields))
}
function save(target,data){
  const content=encode(data)
  if(!fs.existsSync(target))fs.writeFileSync(target,content,{flag:"wx",mode:0o600})
  assert.equal(hash(fs.readFileSync(target)),hash(content))
}
const scale=v=>Math.round(1e6*v)
function score(model,a,b,target){
  if(!a.result.joint)return {status:"anchor"}
  const q=X.grade(model,b.trace)
  const status=!model.models||model.reason?"paths":q.reason?"trace":"graded"
  const clock=b.result.joint?X.offsets(a.result.joint,b.result.joint):null
  const result={status,
    capacity:model.capacity||0,kept:model.models?X.keys.map(k=>model.models[k].kept):[],
    pairs:q.n??null,
    clocks:!clock?null:clock.reason?false:{
      mode:clock.mode,zero:clock.zero,same:scale(clock.same),count:clock.count,share:scale(clock.share),
      target:target===null?null:clock.retained[60+target]}}
  if(status==="graded"){
    result.scores=[...X.keys.map(k=>scale(q.scores[k].score)),scale(q.flat)]
    result.inside=X.keys.map(k=>q.scores[k].inside)
  }
  return result
}
async function evaluate(spec,turn,freeze){
  const {seed,donor,stress}=spec
  const set=turn?T.inputs(seed,donor):R.inputsFor(seed,stress,donor)
  const match=async item=>(await R.C.run({type:"match",items:[item]},()=>{}))[0]
  const a=await match(set.a)
  const names=turn?["b","removed","swapped","slip"]:["both","removed","swapped","late"]
  const forecasts={},digests={}
  for(const key of names){
    const {tracks,y}=set[key]
    const input={type:"transfer",tracks,samples:y.length,training:a.result.joint}
    const locked=a.result.joint?await X.lock(input):{reason:"anchor"}
    forecasts[key]=locked
    digests[key]=mark(locked)
  }
  // The shifted sound control keeps every path and duration. A different
  // predictive distribution here would show leakage from the held signal.
  assert.equal(digests[names[0]],digests.swapped)
  freeze(digests)
  const runs={},grades={}
  for(const name of names){
    const b=await match(set[name])
    const r=R.analyze(a,b,!turn&&name==="both")
    if(turn)r.curve=proposal([a,b],r)
    runs[name]=r
    const intact=name===names[0]
    const target=intact?0:name==="slip"?(seed%2?4:-4):null
    const q=score(forecasts[name],a,b,target)
    assert.equal(mark(forecasts[name]),digests[name])
    grades[intact?"intact":name]={decision:r.reason||"answer",...q}
  }
  const record=turn?{seed,donor,runs}:{spec,runs}
  return {record,grades}
}
function group(turn,dev){
  if(!turn)return R.list(dev?[201,202]:Array.from({length:24},(_,j)=>4101+j))
  const seeds=dev?[301,302]:Array.from({length:24},(_,j)=>8201+j)
  return seeds.map((seed,i)=>({seed,donor:seeds[(i+1)%seeds.length]}))
}
async function panel(name,mode){
  assert(panels.includes(name))
  const dev=mode==="--dev",turn=name==="turning"
  const original=dev?null:JSON.parse(read("results/"+name+".json"))
  if(original)for(const [k,v] of Object.entries(original.files))assert.equal(hash(read(k)),v)
  const output="results/unheard-"+name+".json"
  const keep=mode==="--lock"||mode==="--resume"
  const dir=path.join(root,".local","unheard",name)
  if(keep){
    fs.mkdirSync(dir,{recursive:true,mode:0o700})
    assert(!fs.existsSync(path.join(dir,"summary.json")))
    if(mode==="--lock")assert.equal(fs.readdirSync(dir).length,0)
  }
  const specs=group(turn,dev),cases=[]
  for(const spec of specs){
    const id=turn?String(spec.seed):spec.seed+"-"+Number(spec.stress)
    const commit=path.join(dir,id+"-before.json"),after=path.join(dir,id+"-after.json")
    let data
    if(mode==="--resume"&&fs.existsSync(after)){
      data=JSON.parse(fs.readFileSync(after))
      assert.deepEqual(data.spec,spec)
      assert.equal(data.files,hash(encode(files)))
      assert.equal(hash(fs.readFileSync(commit)),hash(encode({files,spec,forecasts:data.forecasts})))
    }else{
      let forecasts
      const {record,grades}=await evaluate(spec,turn,values=>{
        if(keep)save(commit,{files,spec,forecasts:values})
        forecasts=values
      })
      data={spec,forecasts,files:hash(encode(files)),grades}
      if(!dev)data.original=hash(encode({files:original.files,row:record}))
      if(keep)save(after,data)
    }
    cases.push([id,data])
    console.log(name,cases.length,"of",specs.length,"forecast sets")
    if(dev)console.log(JSON.stringify(data.grades))
  }
  assert.deepEqual(pins(),files)
  if(dev)return
  const originalSeal=hash(encode({files:original.files,entries:cases.map(([id,q])=>[turn?Number(id):id,q.original])}))
  assert.equal(originalSeal,original.seal)
  const seal=hash(encode({files,entries:cases.map(([id,d])=>[id,d.forecasts])}))
  const rows=cases.map(([,q])=>({seed:q.spec.seed,...(turn?{}:{stress:q.spec.stress}),grades:q.grades}))
  const result={files,originalSeal,seal,rows}
  if(keep)save(path.join(dir,"summary.json"),result)
  else assert.deepEqual(result,JSON.parse(read(output)))
  console.log("PASS · rebuilt original forecast seal and separate predictions",name,seal)
}
module.exports={X,evaluate,mark,score}
if(require.main===module)(async()=>{
  const [name,mode]=process.argv.slice(2)
  assert(process.argv.length<=4&&[undefined,"--lock","--resume","--dev"].includes(mode))
  for(const q of name?[name]:panels)await panel(q,mode)
})().catch(e=>{
  console.error(e.name,String(e.message).slice(0,160),String(e.stack).split("\n").find(v=>v.includes("unheard.cjs:")))
  process.exitCode=1
})
