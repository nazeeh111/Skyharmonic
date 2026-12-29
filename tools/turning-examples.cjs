// Three consecutive published simulations and their clock controls.
// Only sparse grid weights are shipped. The waveforms are generated afresh.
"use strict"
const path=require("node:path"),fs=require("node:fs"),assert=require("node:assert/strict")
const root=path.resolve(__dirname,"..")
const read=file=>fs.readFileSync(path.join(root,file))
const hash=raw=>require("node:crypto").createHash("sha256").update(raw).digest("hex")
const {generate}=require("./turning-scenes.cjs")
const {M,C}=require("./refinement.cjs")
const rows=JSON.parse(read("results/turning.json")).rows
const target=path.join(root,"web/assets/turning.json")
function sparse(v){
  const result=[]
  for(const [j,x] of v.entries())if(x)result.push(j,x)
  return result
}
function summary({mass,time,region,...q}){
  return {...q,mass:sparse(mass),time:[...time],region:sparse(region)}
}
function pack(result){
  if(result.reason)return {reason:result.reason,reject:result.reject}
  const {matches,all,joint,...rest}=result
  return {...rest,all:summary(all),joint:sparse(joint),matches:matches.map(summary)}
}
async function demo(){
  const inputs=Object.fromEntries(["tools/turning-scenes.cjs","tools/turning-fit.cjs","web/refine.js",
    "web/inference.js","web/phase.js","results/turning.json"].map(k=>[k,hash(read(k))]))
  const cases=[]
  for(const {seed,decision,controls} of rows.slice(0,3)){
    const {items:[a,b]}=generate(seed)
    const shifted={...b,tracks:b.tracks.map(t=>t.map(([s,...v])=>[s+(seed%2?4:-4),...v]))}
    const outcomes=[]
    for(const item of [a,b,shifted]){
      const [q]=await C.run({type:"match",items:[item]},()=>{})
      outcomes.push(q.result)
    }
    assert.equal(!M.combine(outcomes.slice(0,2)).reason,decision==="answer")
    assert.equal(!M.combine([outcomes[0],outcomes[2]]).reason,controls.slip.decision==="answer")
    cases.push({seed,results:outcomes.map(pack)})
    console.log("Checked synthetic turn",seed)
  }
  const body=JSON.stringify({inputs,cases})+"\n"
  if(process.argv[2]==="--write"){
    if(fs.existsSync(target))assert.equal(read("web/assets/turning.json").toString(),body)
    else fs.writeFileSync(target,body,{flag:"wx"})
  }else assert.equal(hash(read("web/assets/turning.json")),hash(body))
  console.log("PASS · nine sparse turn and clock grids",body.length,"bytes")
}
demo().catch(e=>{console.error(e);process.exitCode=1})
