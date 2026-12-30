// Rebuild the inputs from the two older studies. Compare the new
// zero-bias optima with the original ledger, independently of tie choices.
"use strict"
const fs=require("node:fs"),path=require("node:path"),assert=require("node:assert/strict")
const hash=bytes=>require("node:crypto").createHash("sha256").update(bytes).digest("hex")
const root=path.resolve(__dirname,".."),read=p=>fs.readFileSync(path.join(root,p))
const {scene}=require("./reach.cjs"),{alter}=require("./reference.cjs")
const {SkyCompute:Compute}=require("./engine.cjs")()
const T=new Function(read("web/tolerance.js")+";return SkyTolerance")()
const before=["reach","reference"].map(name=>JSON.parse(read("results/"+name+".json")))
const files=Object.assign({},...before.map(data=>data.files))
const pin=()=>{
  for(const [f,h] of Object.entries(files))assert.equal(hash(read(f)),h)
  const deps=["results/reach.json","results/reference.json","web/tolerance.js","tools/check_nominal.cjs"]
  return hash(JSON.stringify([process.version,process.arch,deps.map(f=>hash(read(f)))]))
}
const id=pin(),dir=path.join(root,".local","nominal",id.slice(0,20))
const equal=(share,n)=>assert.equal(Math.round(share*1e9),n)
async function verify(row){
  const set=scene(row.seed,row.donor),old=row.comparisons||row.rows
  const commands={},stats={compared:0,answers:0,omissions:0}
  async function fit(name,change=false){
    const {y,tracks,utc}=set[name],sample={y:change?alter(y):y,tracks,utc}
    await Compute.run({type:"match",items:[sample]},()=>{})
    return sample.result.joint||null
  }
  if(row.comparisons){
    const a=await fit("a"),c=await fit("c")
    commands.one=[a]
    for(const name of ["b","removed","swapped","slip"]){
      const b=await fit(name)
      commands[name+"2"]=[a,b]
      commands[name+"3"]=[a,b,c]
    }
  }else{
    for(const name of ["plain","echo"]){
      const q=[]
      for(const pass of ["a","b","c"])q.push(await fit(pass,name==="echo"))
      commands[name+"2"]=q.slice(0,2)
      commands[name+"3"]=q
    }
  }
  assert.deepEqual(Object.keys(commands).sort(),Object.keys(old).sort())
  for(const [name,passes] of Object.entries(commands)){
    const r=old[name],j=passes.findIndex(q=>!q)
    const out=await T.run({type:"reach",passes})
    assert.equal(j>=0?"pass"+(j+1):out.reason?"conflict":"answer",r.decision)
    stats.compared++
    if(out.reason)continue
    stats.answers++
    if(row.comparisons){
      equal(out.place,r.marginal[0])
      equal(out.time,r.marginal[1])
      assert.deepEqual(out.missing,r.missing)
    }
    equal(out.full.lines[0].both,row.comparisons?r.full[0]:r.clock[0][0])
    const minimum=row.comparisons?(r.safe?Math.min(...r.safe):null):r.floor
    if(minimum===null)assert.equal(out.robust,null)
    else{equal(out.robust.minimum,minimum);stats.omissions++}
  }
  return stats
}
async function main(){
  assert.equal(process.argv.length,2)
  fs.mkdirSync(dir,{recursive:true,mode:0o700})
  const counts={compared:0,answers:0,omissions:0}
  for(const row of before.flatMap(b=>b.rows)){
    const dest=path.join(dir,row.seed+".json")
    if(!fs.existsSync(dest)){
      const record={id,seed:row.seed,stats:await verify(row)}
      assert.equal(pin(),id)
      const data=JSON.stringify(record)
      fs.writeFileSync(dest,JSON.stringify([record,hash(data)]),{flag:"wx",mode:0o600})
    }
    assert(!fs.lstatSync(dest).isSymbolicLink())
    const [r,checksum]=JSON.parse(fs.readFileSync(dest))
    assert.equal(hash(JSON.stringify(r)),checksum)
    assert.equal(r.id,id);assert.equal(r.seed,row.seed)
    const results=Object.values(row.comparisons||row.rows)
    assert.equal(r.stats.compared,results.length)
    assert.equal(r.stats.answers,results.filter(a=>a.decision==="answer").length)
    assert.equal(r.stats.omissions,results.filter(a=>a.safe||Number.isInteger(a.floor)).length)
    for(const key in counts)counts[key]+=r.stats[key]
    console.log(counts.compared,"of 408 earlier decisions checked")
  }
  assert.equal(pin(),id)
  assert.equal(counts.compared,408)
  console.log("PASS · decisions and zero-bias maxima at published precision",counts)
}
if(require.main===module)main().catch(e=>{console.error(e);process.exitCode=1})
