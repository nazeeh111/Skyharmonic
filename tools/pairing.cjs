// Reconstruct the display and audit it against full synthetic solutions.
// No external input, network, media, geographic data or real session key.
"use strict"
const fs=require("node:fs"),path=require("node:path"),assert=require("node:assert/strict")
const root=path.resolve(__dirname,".."),read=p=>fs.readFileSync(path.join(root,p))
const {SkyMatch:M,SkyCompute:C,SkyEvidence:E}=require("./engine.cjs")(["evidence"])
const S=new Function("SkyMatch",read("web/simulation.js")+";return SkySimulation")(M)
const names=["docs/pair-design.md","tools/pairing.cjs","tools/engine.cjs","web/inference.js",
  "web/simulation.js","web/compute.js","web/evidence.js","results/simulated.json"]
const inputs=Object.fromEntries(names.map(p=>[p,require("node:crypto").createHash("sha256").update(read(p)).digest("hex")]))
const prior=JSON.parse(read("results/simulated.json")).rows

// Both rankings must explain the original joint fit. The independent
// ranking can spend an entry on a pair with no original weight.
function prefix(entries,key,total){
  const order=entries.slice().sort((a,b)=>b[key]-a[key])
  let count=0,sum=0,hit=false,zero=0
  while(count<order.length&&sum<.9*total){
    const score=order[count][key]
    do{
      const p=order[count++]
      sum+=p.weight
      if(!p.weight)zero++
      else if(p.truth)hit=true
    }while(count<order.length&&order[count][key]===score)
  }
  assert(sum>=.9*total&&sum<=total*(1+1e-9))
  return {count,share:sum/total,hit,zero}
}
function inspect(result,truth){
  if(result.reason)return {answered:false}
  const {all,joint}=result
  const cell=Math.floor((truth.x+10000)/M.step)+M.G*Math.floor((truth.y+10000)/M.step)
  const pairs=E.pairs(result),entries=[]
  let both=0,supported=0,possible=0,sum=0
  for(let k=0;k<all.mass.length;k++)if(all.mass[k]>0){
    for(let b=0;b<61;b++){
      let weight=0
      for(let a=0;a<M.probes;a++)weight+=joint[(k*M.probes+a)*61+b]
      sum+=weight
      if(all.region[k]&&b>=all.lo+30&&b<=all.hi+30){
        both+=weight;possible++;if(weight>0)supported++
      }
      if(all.time[b])entries.push({product:all.mass[k]*all.time[b],weight,truth:k===cell&&b===truth.offset+30})
    }
  }
  assert(Math.abs(sum/all.total-1)<1e-9)
  assert.equal(pairs.possible,possible)
  assert.equal(pairs.supported,supported)
  assert(Math.abs(pairs.share-both/all.total)<1e-9)
  const check=S.check(result,truth)
  return {answered:true,possible,supported,share:pairs.share,shown:check.spatial&&check.temporal&&check.paired,
    joint:prefix(entries,"weight",all.total),product:prefix(entries,"product",all.total)}
}
async function measure(seed,donor){
  const {items,answer}=S.generate(seed)
  const [a,b]=items
  const removed=S.generate(seed,"absent").items[1]
  assert.deepEqual(removed.y,b.y)
  assert.deepEqual(removed.tracks,[b.tracks[1-answer.sources[1]]])
  const swapped={...b,y:S.generate(donor).items[1].y}
  assert.notDeepEqual(swapped.y,b.y)
  const shifted={...b,tracks:b.tracks.map(path=>path.map(([t,...xyz])=>[t-7200,...xyz]))}
  const solve=async group=>(await C.run({type:"match",items:group},()=>{})).map(x=>x.result)
  const [first,second]=await solve(items),both=M.combine([first,second])
  const previous=prior.find(p=>p.seed===seed)
  if(previous)for(const [key,fit] of Object.entries({first,both})){
    const {survived,...comparable}=previous[key]
    assert.deepEqual(S.check(fit,answer),comparable)
  }
  const control=async clip=>{
    M.validateSession([a,clip])
    const [other]=await solve([clip])
    return {qualified:!other.reason,answered:!M.combine([first,other]).reason}
  }
  return {seed,donor,first:inspect(first,answer),both:inspect(both,answer),
    missing:await control(removed),swapped:await control(swapped),shifted:await control(shifted)}
}
async function main(){
  const flag=process.argv[2]
  assert(process.argv.length<=3&&[undefined,"--candidate","--resume"].includes(flag))
  const dir=path.join(root,".local/pairs-v31")
  if(flag)fs.mkdirSync(dir,{recursive:true,mode:0o700})
  const save=(file,data)=>fs.writeFileSync(file,JSON.stringify(data,null,2)+"\n",{flag:"wx",mode:0o600})
  const rows=[]
  for(const start of [101,701])for(let i=0;i<12;i++){
    const seed=start+i,donor=start+(i+1)%12
    const file=path.join(dir,seed+".json")
    let row
    if(flag==="--resume"&&fs.existsSync(file)){
      const data=JSON.parse(fs.readFileSync(file))
      assert.deepEqual(data.inputs,inputs)
      row=data.row
    }else{
      row=await measure(seed,donor)
      if(flag)save(file,{inputs,row})
    }
    assert(row.seed===seed&&row.donor===donor)
    rows.push(row)
    console.log(seed,["first","both","missing","swapped","shifted"].map(k=>+row[k].answered).join(" "))
  }
  const data={inputs,rows}
  if(flag)save(path.join(dir,"summary.json"),data)
  else{
    assert.deepEqual(data,JSON.parse(read("results/pairing.json")))
    console.log("All 24 simulation rows and 72 control decisions reproduced.")
  }
}
module.exports={prefix,inspect}
if(require.main===module)main().catch(e=>{console.error(e);process.exitCode=1})
