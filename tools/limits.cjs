// A fixed synthetic study and independently rebuildable fast examples.
// No media, path, site, arbitrary seed or input file is accepted.
"use strict"
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path")
const root=path.resolve(__dirname,"..")
const read=p=>fs.readFileSync(path.join(root,p))
const sha=p=>require("node:crypto").createHash("sha256").update(read(p)).digest("hex")
const {SkyMatch:M}=require("./engine.cjs")()
const L=new Function("SkyMatch",read("web/limits.js")+";return SkyLimits")(M)
const S=new Function("SkyMatch",read("web/simulation.js")+";return SkySimulation")(M)
const names=["docs/limits-design.md","tools/limits.cjs","tools/engine.cjs","web/limits.js",
  "web/inference.js","web/simulation.js","results/pairing.json"]
const inputs=Object.fromEntries(names.map(p=>[p,sha(p)]))
const levels=[25,50,100,200,500]

function observe(item){
  return L.extract({trace:M.trace(M.spectrum(item.y)),tracks:item.tracks})
}
async function solve(pass){
  if(!pass)return null
  return (await L.run({type:"limits",passes:[pass]})).grid
}
async function examples(save){
  const data={model:inputs["web/inference.js"],limits:inputs["web/limits.js"],examples:[]}
  for(let i=0;i<3;i++){
    const pass=observe(M.examplePass(i)),grid=await solve(pass)
    const list=[]
    for(let j=0;j<grid.length;j++)if(grid[j]<=L.MAX)list.push(j,grid[j])
    assert(list.length>=2&&list.length<grid.length)
    data.examples.push(list)
    console.log("Pass",i+1,list.length/2,"compatible pairs at 5%")
  }
  const output=JSON.stringify(data)+"\n",dest="web/assets/limits.json"
  if(save)fs.writeFileSync(path.join(root,dest),output,{flag:"wx"})
  else assert.equal(read(dest).toString(),output,"Teaching pitch grids changed")
  console.log("Three generated grids",output.length,"bytes")
}
function record(passes,grids,truth){
  if(passes.some(p=>!p))return {screen:false}
  const data=L.profile(L.intersect(grids))
  const out={screen:true,min:data.minimum>L.MAX?null:data.minimum,
    place:L.critical(data,"place"),clock:L.critical(data,"clock")}
  if(truth){
    // Only after solving, re-evaluate at the true, usually off-grid position.
    const k=Math.floor((truth.x+10000)/M.step)+M.G*Math.floor((truth.y+10000)/M.step)
    const i=k*61+truth.offset+30
    const costs=passes.map((p,j)=>L.witness({...p,tracks:[p.tracks[truth.sources[j]]]},truth)?.cost)
    out.center=data.grid[i]<=L.MAX?data.grid[i]:null
    out.original=costs.every(Number.isFinite)?Math.max(...costs):null
  }
  out.levels=levels.map(level=>{
    const s=L.summary(data,level)
    for(const p of s.ends.concat(L.clockEnds(data,s))){
      const cost=Math.max(...passes.map(pass=>L.witness(pass,p).cost))
      assert.equal(cost,data.grid[p.cell*61+p.offset+30],"unreachable endpoint")
      assert(cost<=level)
    }
    return [s.count,s.cells.length,s.seconds.length,Math.round((s.distance/M.step)**2),s.span]
  })
  return out
}
async function experiment(seed,donor){
  const {items:[a,b],answer}=S.generate(seed)
  const removed=S.generate(seed,"absent").items[1]
  assert.deepEqual(removed.y,b.y)
  assert.deepEqual(removed.tracks,[b.tracks[1-answer.sources[1]]])
  const switched={...b,y:S.generate(donor).items[1].y}
  assert.notDeepEqual(switched.y,b.y)
  const late={...b,tracks:b.tracks.map(track=>track.map(([t,...xyz])=>[t-7200,...xyz]))}
  const [one,two]=[observe(a),observe(b)],x=await solve(one),y=await solve(two)
  const result={seed,donor,first:record([one],[x],answer),both:record([one,two],[x,y],answer)}
  for(const [key,item] of Object.entries({omitted:removed,swapped:switched,late})){
    const p=observe(item)
    result[key]=record([one,p],[x,await solve(p)])
  }
  const drift=S.generate(seed,"drift")
  assert.deepEqual(drift.answer,answer)
  const [d,e]=drift.items.map(observe)
  result.drift=record([d,e],[await solve(d),await solve(e)],drift.answer)
  return result
}
async function main(){
  const flag=process.argv[2]
  assert(process.argv.length<=3&&[undefined,"--candidate","--resume","--examples","--save-examples"].includes(flag))
  if(flag==="--examples"||flag==="--save-examples")return examples(flag==="--save-examples")
  const dir=path.join(root,".local/limits-v4")
  if(flag)fs.mkdirSync(dir,{recursive:true,mode:0o700})
  const write=(file,obj)=>fs.writeFileSync(file,JSON.stringify(obj,null,2)+"\n",{flag:"wx",mode:0o600})
  const rows=[]
  for(const {seed,donor} of JSON.parse(read("results/pairing.json")).rows){
    const dest=path.join(dir,seed+".json")
    let row
    if(flag==="--resume"&&fs.existsSync(dest)){
      const data=JSON.parse(fs.readFileSync(dest))
      assert.deepEqual(data.inputs,inputs)
      row=data.row
    }else{
      row=await experiment(seed,donor)
      if(flag)write(dest,{row,inputs})
    }
    assert.equal(row.seed,seed);assert.equal(row.donor,donor)
    rows.push(row)
    console.log("Completed",seed,"cases",rows.length,"of 24")
  }
  assert.equal(rows.length,24)
  const result={inputs,levels,rows}
  if(flag)write(path.join(dir,"summary.json"),result)
  else assert.deepEqual(result,JSON.parse(read("results/limits.json")))
  console.log("Checked 24 pairs, all first passes and 96 variant sets.")
}
module.exports={M,L,S,observe,solve}
if(require.main===module)main().catch(e=>{console.error(e);process.exitCode=1})
