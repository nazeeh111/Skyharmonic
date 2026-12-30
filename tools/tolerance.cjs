// Before scoring, seal every decision. The estimator receives no reference
// keys. Only the generator aligns simulations and only grading scores them.
"use strict"
const fs=require("node:fs"),path=require("node:path"),assert=require("node:assert/strict")
const root=path.resolve(__dirname,".."),dir=path.join(root,".local","tolerance")
const read=name=>fs.readFileSync(path.join(root,name))
const hash=x=>require("node:crypto").createHash("sha256").update(x).digest("hex")
const encode=v=>JSON.stringify(v)+"\n"
const {seeds,variants,measure}=require("./tolerance-inputs.cjs")
const {SkyMatch:M}=require("./engine.cjs")()
const T=new Function(read("web/tolerance.js")+";return SkyTolerance")()
const scale=x=>Math.round(1e9*x)
const sources=["docs/tolerance-design.md","docs/tolerance-math.md","docs/reach-design.md",
  "tools/tolerance.cjs","tools/tolerance-inputs.cjs","tools/engine.cjs","tools/reach.cjs",
  "tools/turning-scenes.cjs","web/inference.js","web/library.js","web/map.js",
  "web/scan.js","web/compute.js","web/reach.js","web/tolerance.js"]
const inputs=()=>Object.fromEntries(sources.map(f=>[f,hash(read(f))]))
const pins=inputs()
const reduce=q=>q?[q.x,q.y,q.offset]:null
function reported(q){
  if(!q)return null
  if(!q.value)return [0,null,null,false]
  assert(Number.isInteger(q.bias*2)&&Number.isInteger(q.drop))
  return [scale(q.value),q.drop,Math.round(q.bias*2),q.value>=.5]
}
// Directly evaluate all four proposed summaries against every relevant
// quarter-second shift. This deliberately uses neither the stack nor masks.
function compare(fields,centres){
  const out=centres.map(()=>1)
  for(const field of fields){
    let total=0
    const counts=centres.map(()=>new Float64Array(13))
    for(let k=0;k<field.length;k++){
      const w=field[k]
      if(!w)continue
      total+=w
      const cell=Math.floor(k/(61*9)),sub=Math.floor(k/61)%9
      const p=M.point(cell,sub),t=k%61-30
      for(let a=0;a<centres.length;a++){
        if(!centres[a])continue
        const [x,y,offset]=centres[a]
        if(Math.hypot(x-p.x,y-p.y)>250+1e-8)continue
        for(let b=-6;b<=6;b++)if(Math.abs(t+b/4-offset)<=2)counts[a][b+6]+=w
      }
    }
    for(let a=0;a<centres.length;a++)out[a]=Math.min(out[a],Math.min(...counts[a])/total)
  }
  return out.map((w,i)=>centres[i]?scale(w):null)
}
async function analyze(passes){
  const first=passes.findIndex(v=>!v)
  if(first>=0)return {decision:"pass"+(first+1)}
  const rows=passes.map(joint=>({joint}))
  const old=M.combine(rows)
  const q=await T.run({type:"reach",passes})
  assert.equal(!!old.reason,!!q.reason)
  if(q.reason)return {decision:"conflict"}
  const base=old.all.parts[0],r=q.curve[3].robust
  const centres=[reduce(base),reduce(q.full),reduce(q.robust),r?.value?reduce(r):null]
  const weights=q.curve.map(({full,robust})=>[reported(full),reported(robust)])
  const proposals=q.curve.map(({full,robust})=>[full,robust].map(v=>v?.value?reduce(v):null))
  const fields=[old.joint]
  for(let j=0;j<rows.length;j++){
    const other=rows.filter((_,i)=>i!==j)
    const joint=other.length===1?other[0].joint:M.combine(other).joint
    if(joint)fields.push(joint)
  }
  assert.equal(fields.length===1+rows.length,!!q.robust)
  const retained=q.robust?compare(fields,centres):null
  if(retained){
    const optimum=weights[3][1][0]
    assert.equal(retained[3]??0,optimum)
    assert(retained.every(w=>w===null||w<=optimum))
  }
  return {decision:"answer",centres,proposals,weights,retained}
}
async function predict(seed,donor,grids){
  const decisions={}
  for(const [key,names] of Object.entries(variants)){
    for(const name of names)assert(Object.hasOwn(grids,name))
    decisions[key]=await analyze(names.map(name=>grids[name]))
  }
  return {seed,donor,decisions}
}
function grade({seed,donor,decisions}){
  const {generate}=require("./turning-scenes.cjs")
  const truth=generate(seed,true)
  const error=choice=>{
    if(!choice)return null
    const [x,y,t]=choice,d=Math.hypot(x-truth.x,y-truth.y),e=Math.abs(t-truth.offset)
    return [Math.ceil(d*100),Math.ceil(e*1000),d<=250&&e<=2,d<=250&&e+1.5<=2]
  }
  const arms={}
  for(const [key,row] of Object.entries(decisions)){
    if(row.decision!=="answer"){arms[key]=row;continue}
    const errors=["two","three"].includes(key)?row.centres.map(error):null
    arms[key]={decision:row.decision,weights:row.weights,retained:row.retained,errors}
  }
  return {seed,donor,arms}
}
function write(name,data){
  const p=path.join(dir,name),bytes=encode(data)
  fs.writeFileSync(p,bytes,{flag:"wx",mode:0o600})
  assert.equal(hash(fs.readFileSync(p)),hash(bytes))
}
async function run(mode,seal,producer=measure){
  const scoring=mode==="--score",save=!!mode
  assert([undefined,"--lock","--resume","--score"].includes(mode))
  assert(scoring?/^[0-9a-f]{64}$/.test(seal):seal===undefined)
  const manifest=path.join(dir,"lock.json")
  if(save){
    fs.mkdirSync(dir,{recursive:true,mode:0o700})
    assert(!fs.lstatSync(dir).isSymbolicLink())
    if(mode==="--lock")assert.equal(fs.readdirSync(dir).length,0)
    if(scoring)assert.equal(hash(fs.readFileSync(manifest)),seal)
    else assert(!fs.existsSync(manifest))
  }
  const rows=[],entries=[]
  for(const [i,seed] of seeds.entries()){
    const name=seed+".json",p=path.join(dir,name),donor=seeds[(i+1)%seeds.length]
    let record
    if(scoring||mode==="--resume"&&fs.existsSync(p)){
      assert(!fs.lstatSync(p).isSymbolicLink())
      const bytes=fs.readFileSync(p)
      record=JSON.parse(bytes)
      assert.deepEqual(record.files,pins)
      assert.equal(record.row.seed,seed)
      assert.equal(record.row.donor,donor)
      assert.equal(hash(bytes),hash(encode(record)))
    }else{
      const row=await predict(seed,donor,await producer(seed,donor))
      record={files:pins,row}
      if(save)write(name,record)
    }
    rows.push(record.row)
    entries.push([seed,hash(encode(record))])
    console.log(scoring?"Verified":"Locked in memory",i+1,"of",seeds.length,"sets")
  }
  assert.deepEqual(pins,inputs())
  const manifestData={files:pins,entries},stamp=hash(encode(manifestData))
  if(save&&!scoring){
    write("lock.json",manifestData)
    console.log("All decisions frozen",stamp)
    return
  }
  if(scoring){
    assert.equal(seal,stamp)
    assert.deepEqual(JSON.parse(fs.readFileSync(manifest)),manifestData)
  }
  const data={files:pins,seal:stamp,entries,rows:rows.map(grade)}
  if(scoring)write("summary.json",data)
  else assert.equal(hash(encode(data)),hash(read("results/tolerance.json")))
  console.log("PASS · every decision, shift, simulated key and control")
}
module.exports={run,analyze,predict,inputs}
if(require.main===module){
  assert(process.argv.length<=4)
  run(...process.argv.slice(2)).catch(e=>{
    console.error(e.name,e.message.slice(0,130),e.stack.split("\n").slice(1,4))
    process.exitCode=1
  })
}
