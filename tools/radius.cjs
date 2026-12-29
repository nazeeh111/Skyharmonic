// Exact finite radii for the same 480 generated comparisons. Simulation only.
"use strict"
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path")
const hash=bytes=>require("node:crypto").createHash("sha256").update(bytes).digest("hex")
const root=path.resolve(__dirname,"..")
const read=p=>fs.readFileSync(path.join(root,p))
const {C,cover,simulate}=require("./continuous.cjs")
const S=new Function("SkyContinuous",read("web/cover.js")+";return SkyCover")(C)
const R=new Function(read("web/disc.js")+";return SkyDisc")()
const ledger=JSON.parse(read("results/continuous.json"))
const source=[...Object.keys(ledger.inputs),"results/continuous.json","tools/radius.cjs","web/disc.js",
              "web/cover.js","docs/radius-design.md"]
const pins=()=>Object.fromEntries(source.map(p=>[p,hash(read(p))]))
const files=pins()
function stamp(boxes,points){
  return hash(JSON.stringify([Array.from(boxes),Array.from(points)]))
}
function reduce(d){
  if(!d)return null
  // Square of the minimum radius in lattice units. No witness coordinates.
  const gcd=(a,b)=>b===0n?a:gcd(b,a%b)
  const c=gcd(d.sq,d.den*d.den)
  return [String(d.sq/c),String(d.den*d.den/c),d.points.length]
}
async function independent(task){
  let final,examples
  const r=await C.run(task,undefined,(boxes,points)=>{
    final=boxes
    examples=points
  })
  const contains=cover(final,r.depth)
  assert(examples.every(contains))
  function encode(p){
    const values=[2048+p.x*128/625,2048+p.y*128/625,2048+p.t*1024/15]
    assert(values.every(Number.isInteger))
    return values
  }
  const boxes=final.flatMap(encode)
  const points=examples.map(encode).sort((a,b)=>a[2]-b[2]||a[0]-b[0]||a[1]-b[1]).flat()
  return {...r,boxes,points}
}
async function analyze(prior,passes,again){
  const {seed,key,budget}=prior
  const task={type:"continuous",budget,passes}
  const data=again?await independent(task):await S.run(task)
  for(const k of ["state","depth","seen","retained","witnesses","stopped"])assert.equal(data[k],prior[k])
  const audit=R.check(data)
  const result={seed,key,budget,stamp:stamp(data.boxes,data.points),state:audit.state}
  if(audit.state==="empty")return result
  assert(data.space[0]>=prior.space[0]&&data.space[1]<=prior.space[1])
  assert(data.time[0]>=prior.time[0]&&data.time[1]<=prior.time[1])
  if(audit.inner)assert(data.space[0]<=R.metres(audit.inner)+1e-8)
  assert(data.space[1]+1e-8>=R.metres(audit.outer))
  assert(data.time[0]<=audit.lower*30/4096&&data.time[1]>=audit.upper*30/4096)
  const diameter=R.diameter(R.cloud(data.points))
  return {...result,inner:reduce(audit.inner),outer:reduce(audit.outer),diameter,
          time:[audit.lower,audit.upper]}
}
async function run(){
  const mode=process.argv[2]
  assert(process.argv.length<=3&&[undefined,"--candidate","--resume"].includes(mode))
  const directory=path.join(root,".local/radii")
  if(mode)fs.mkdirSync(directory,{recursive:true,mode:0o700})
  const rows=[]
  const previous=mode?null:JSON.parse(read("results/radius.json"))
  if(previous)assert.deepEqual(previous.files,files)
  const save=(p,q)=>fs.writeFileSync(p,JSON.stringify(q,null,2)+"\n",{flag:"wx",mode:0o600})
  for(const {seed,donor} of JSON.parse(read("results/pairing.json")).rows){
    const file=path.join(directory,seed+".json")
    let group=[]
    if(mode==="--resume"&&fs.existsSync(file)){
      const record=JSON.parse(fs.readFileSync(file))
      assert.deepEqual(record.files,files)
      group=record.rows
    }else{
      const {arms}=simulate(seed,donor)
      for(const prior of ledger.rows.filter(r=>r.seed===seed)){
        const q=await analyze(prior,arms[prior.key],!mode)
        if(previous)assert.deepEqual(q,previous.rows[rows.length+group.length])
        group.push(q)
      }
      if(mode)save(file,{files,rows:group})
    }
    assert(group.length===20&&group.every(r=>r.seed===seed))
    rows.push(...group)
    console.log("Rechecked",seed,rows.length,"of 480 finite radius comparisons")
  }
  assert.deepEqual(pins(),files)
  assert.equal(rows.length,480)
  if(mode)save(path.join(directory,"summary.json"),{files,rows})
  else assert.deepEqual({files,rows},previous)
  console.log("PASS · every comparison checked including the empty and unresolved outcomes")
}
module.exports={stamp,reduce}
if(require.main===module)run().catch(e=>{console.error(e);process.exitCode=1})
