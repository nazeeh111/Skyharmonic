// Exploratory analysis of ties in the original 64 simulated sessions.
// The public route regenerates qualifying inputs from their simulation
// seeds. Original decisions and keys never enter the profile function.
"use strict"
const fs=require("node:fs"),path=require("node:path"),assert=require("node:assert/strict")
const {createHash}=require("node:crypto"),root=path.resolve(__dirname,"..")
const {SkyMatch:M}=require("./engine.cjs")()
const {variants,measure}=require("./tolerance-inputs.cjs")
const {generate}=require("./turning-scenes.cjs")
const read=p=>fs.readFileSync(path.join(root,p))
const T=new Function(read("web/time-options.js")+";return SkyTimeOptions")()
const digest=bytes=>createHash("sha256").update(bytes).digest("hex")
const base=JSON.parse(read("results/tolerance.json"))
const files=()=>Object.fromEntries(["docs/time-options.md","tools/time-options.cjs","web/time-options.js",
  "results/tolerance.json",...Object.keys(base.files)].map(n=>[n,digest(read(n))]))
const pins=files()
for(const [k,v] of Object.entries(base.files))assert.equal(pins[k],v)
assert.equal(pins["results/tolerance.json"],"53a394ae2e5341aaf160c63b0f92e7db12820e9e3347294d6f537661387e0f29")
const combine=parts=>parts.length===1?parts[0]:M.combine(parts)
async function audit(rows,grids){
  const result={}
  for(const [name,out] of Object.entries(rows)){
    if(out.decision!=="answer")continue
    const parts=variants[name].map(k=>({joint:grids[k]})),fit=combine(parts)
    const fields=[fit.joint,...parts.map((_,j)=>combine(parts.filter((a,i)=>i!==j)).joint)]
    const profiles=await T.profile(fields)
    const point=fit.all.parts[0]
    const scale=v=>Math.round(v*1e9)
    for(let j=0;j<13;j++){
      for(const [i,k] of ["full","robust"].entries())
        assert.equal(scale(Math.max(...profiles[k][j])),out.weights[j][i][0])
    }
    const scores=profiles.robust[3],bands=T.intervals(scores,3)
    assert(bands.length)
    const time=point.offset,keep=scores[2*(time+30)]
    assert(scale(keep)>=out.retained[0])
    result[name]={bands,time,keep:scale(keep)}
  }
  return result
}
function score(row,keys){
  const answers={}
  for(const [name,{bands,time,keep}] of Object.entries(keys)){
    const values=row.arms[name]
    const gap=t=>Math.min(...bands.map(([a,b])=>Math.max(0,a-t,t-b)))
    const count=bands.length,steps=Math.round(2*gap(time))
    const totalWidth=Math.round(2*bands.reduce((s,[a,b])=>s+b-a,0))
    const answer={count,totalWidth,steps,keep}
    if(values.errors){
      const truth=generate(row.seed,true).offset
      const timing=values.errors.map(r=>r[1]<=500)
      const possible=gap(truth)<=.5
      assert(!timing[3]||possible)
      assert.equal(timing[0],Math.abs(time-truth)<=.5)
      Object.assign(answer,{possible,timing})
    }
    answers[name]=answer
  }
  return {seed:row.seed,answers}
}
async function compute(produce=measure){
  const frozen=[]
  for(const row of base.rows){
    const active=Object.values(row.arms).some(r=>r.decision==="answer")
    const q=active?await audit(row.arms,await produce(row.seed,row.donor)):{}
    frozen.push(q)
    if(active)console.log("Checked session",frozen.length,"of",base.rows.length)
  }
  assert.deepEqual(pins,files())
  const rows=base.rows.map((r,i)=>score(r,frozen[i]))
  return {files:pins,rows}
}
module.exports={compute}
async function main(){
  assert.equal(process.argv.length,2)
  const results=await compute()
  assert.equal(digest(JSON.stringify(results)+"\n"),digest(read("results/time-options.json")))
  console.log("PASS · complete set of optimizing starts in all supported simulations")
}
if(require.main===module)main().catch(e=>{console.error(e);process.exitCode=1})
