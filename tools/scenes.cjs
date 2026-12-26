// Reproducible synthetic rehearsal. No public track or file inputs.
"use strict"
const fs=require("node:fs"),path=require("node:path"),assert=require("node:assert/strict"),crypto=require("node:crypto")
const root=path.resolve(__dirname,"..")
const engine=require("./engine.cjs")()
const {SkyMatch:M,SkyCompute:C}=engine
const src=fs.readFileSync(path.join(root,"web/simulation.js"),"utf8")
const S=new Function("SkyMatch",src+";return SkySimulation")(M)
const fingerprint=p=>crypto.createHash("sha256").update(fs.readFileSync(path.resolve(root,p))).digest("hex")
const inputs=Object.fromEntries(["docs/simulation-design.md","web/simulation.js","web/inference.js","web/compute.js","tools/scenes.cjs"].map(p=>[p,fingerprint(p)]))
async function run(seed){
  const {items,answer}=S.generate(seed)
  const drift=S.generate(seed,"drift"),absent=S.generate(seed,"absent")
  assert.deepEqual(drift.answer,answer)
  assert.deepEqual(absent.items[0],items[0])
  assert.deepEqual(absent.items[1].y,items[1].y)
  assert.equal(absent.items[1].tracks.length,1)
  assert.deepEqual(absent.items[1].tracks[0],items[1].tracks[1-answer.sources[1]])
  assert.equal(answer.offset,absent.answer.offset)
  const solve=async list=>(await C.run({type:"match",items:list},()=>{})).map(item=>item.result)
  const base=await solve(items)
  const changed=await solve(drift.items)
  const omitted=[base[0],...(await solve([absent.items[1]]))]
  function tally(solved,truth){
    const result=solved.length>1?M.combine(solved):solved[0]
    const survived=solved.map((z,i)=>truth.sources[i]===null?null:!!z.matches?.some(m=>m.id===truth.sources[i]))
    return {...S.check(result,truth),survived}
  }
  return {seed,first:tally([base[0]],answer),both:tally(base,answer),drift:tally(changed,answer),missing:tally(omitted,absent.answer)}
}
async function main(){
  const mode=process.argv[2]
  const dir=path.resolve(root,".local/simulated-v3")
  assert(process.argv.length<4&&[undefined,"--candidate","--resume"].includes(mode))
  if(mode)fs.mkdirSync(dir,{recursive:true,mode:0o700})
  const rows=[]
  for(let seed=101;seed<=112;seed++){
    const file=path.join(dir,seed+".json")
    let row
    if(mode==="--resume"&&fs.existsSync(file)){
      const saved=JSON.parse(fs.readFileSync(file))
      assert.deepEqual(saved.inputs,inputs)
      row=saved.row
      assert.equal(row.seed,seed)
    }else{
      row=await run(seed)
      if(mode)fs.writeFileSync(file,JSON.stringify({inputs,row})+"\n",{flag:"wx",mode:0o600})
    }
    rows.push(row)
    console.log("Case",seed,"answers",["first","both","drift","missing"].map(k=>+row[k].answered).join(" "))
  }
  const ledger={inputs,rows}
  if(mode)fs.writeFileSync(path.join(dir,"summary.json"),JSON.stringify(ledger,null,2)+"\n",{flag:"wx",mode:0o600})
  else assert.deepEqual(ledger,JSON.parse(fs.readFileSync(path.resolve(root,"results/simulated.json"))))
}
main().catch(e=>{console.error(e.message.slice(0,180),e.stack.split("\n").find(x=>x.includes("scenes.cjs:")));process.exitCode=1})
