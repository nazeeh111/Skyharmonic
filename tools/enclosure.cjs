// The same 24 generated pairs, with exact shared probes and a
// continuous-position relaxation. All evaluation of truth is post-solve.
"use strict"
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path")
const root=path.resolve(__dirname,"..")
const read=p=>fs.readFileSync(path.join(root,p))
const sha=p=>require("node:crypto").createHash("sha256").update(read(p)).digest("hex")
const {M,L,S,observe}=require("./limits.cjs")
const B=new Function("SkyMatch","SkyLimits",read("web/envelope.js")+";return SkyEnvelope")(M,L)
const files=["docs/enclosure-design.md","tools/enclosure.cjs","tools/limits.cjs","tools/engine.cjs",
  "web/inference.js","web/simulation.js","web/limits.js","web/envelope.js","results/pairing.json"]
const inputs=Object.fromEntries(files.map(p=>[p,sha(p)]))
const levels=[25,50,100,200,500]
const storeCost=cost=>cost<=L.MAX?cost:null
const solve=pass=>pass?B.run({type:"envelope",passes:[pass]}):null

function score(passes,grids,answer){
  if(!passes.every(Boolean))return {screen:false}
  const mesh=grids.length===1?grids[0]:B.combine(grids)
  const data=B.profile(mesh)
  const result={screen:true}
  if(answer){
    const k=Math.floor((answer.x+10000)/M.step)+64*Math.floor((answer.y+10000)/M.step)
    const ix=k*61+30+answer.offset
    const truth=passes.map((p,i)=>({...p,tracks:[p.tracks[answer.sources[i]]]}))
    const cost=pos=>Math.max(...truth.map(p=>L.witness(p,pos)?.cost??L.INF))
    const exact=cost(answer)
    let best=L.INF
    for(let a=0;a<M.probes;a++){
      const v=cost({...M.point(k,a),offset:answer.offset})
      const vAny=mesh.samples[(k*9+a)*61+30+answer.offset]
      assert(vAny<=v||v>L.MAX)
      if(v<best)best=v
    }
    const outer=data.outer.grid[ix],centre=data.centre.grid[ix],any=data.chosen.grid[ix]
    assert(outer<=exact||exact>L.MAX)
    assert(outer<=any&&any<=centre)
    assert(any<=best||best>L.MAX)
    result.truth={exact:storeCost(exact),centre:storeCost(centre),any:storeCost(any),originalPath:storeCost(best),
      outer:storeCost(outer)}
  }
  result.levels=levels.map(budget=>{
    const s=B.summary(data,budget)
    for(const p of [...s.ends,...B.clockEnds(data,s)]){
      const cost=Math.max(...passes.map(q=>L.witness(q,p)?.cost??L.INF))
      assert.equal(cost,mesh.samples[(p.cell*M.probes+p.probe)*61+30+p.offset])
      assert(cost<=budget)
    }
    assert(s.original<=s.witnessed&&s.witnessed<=s.possible&&s.witnessed<=s.count)
    return [s.original,s.witnessed,s.possible,s.count,s.cells.length,s.seconds.length,
      Math.round((3*s.distance/M.step)**2),s.span]
  })
  return result
}
async function experiment(seed,donor){
  const {items:[a,b],answer}=S.generate(seed)
  const removed=S.generate(seed,"absent").items[1]
  assert.deepEqual(removed.y,b.y)
  assert.deepEqual(removed.tracks,[b.tracks[1-answer.sources[1]]])
  const swapped={...b,y:S.generate(donor).items[1].y}
  assert.notDeepEqual(swapped.y,b.y)
  const late={...b,tracks:b.tracks.map(t=>t.map(([s,...xyz])=>[s-7200,...xyz]))}
  const [p,q]=[observe(a),observe(b)],x=await solve(p),y=await solve(q)
  const result={seed,donor,first:score([p],[x],answer),both:score([p,q],[x,y],answer)}
  for(const [name,item] of Object.entries({omitted:removed,swapped,late})){
    const r=observe(item)
    result[name]=score([p,r],[x,await solve(r)])
  }
  const drift=S.generate(seed,"drift")
  assert.deepEqual(drift.answer,answer)
  const [d,e]=drift.items.map(observe)
  result.drift=score([d,e],[await solve(d),await solve(e)],answer)
  return result
}
async function main(){
  const flag=process.argv[2]
  assert(process.argv.length<=3&&[undefined,"--candidate","--resume"].includes(flag))
  const dir=path.join(root,".local/enclosure-v4")
  if(flag)fs.mkdirSync(dir,{recursive:true,mode:0o700})
  const save=(file,data)=>fs.writeFileSync(file,JSON.stringify(data,null,2)+"\n",{flag:"wx",mode:0o600})
  const rows=[]
  for(const {seed,donor} of JSON.parse(read("results/pairing.json")).rows){
    const file=path.join(dir,seed+".json")
    let row
    if(flag==="--resume"&&fs.existsSync(file)){
      const saved=JSON.parse(fs.readFileSync(file))
      assert.deepEqual(saved.inputs,inputs)
      row=saved.row
    }else{
      row=await experiment(seed,donor)
      if(flag)save(file,{inputs,row})
    }
    assert.equal(row.seed,seed);assert.equal(row.donor,donor)
    rows.push(row)
    console.log("Completed",seed,"scenes",rows.length,"of 24")
  }
  assert.equal(rows.length,24)
  const data={inputs,levels,rows}
  if(flag)save(path.join(dir,"summary.json"),data)
  else assert.deepEqual(data,JSON.parse(read("results/enclosure.json")))
  console.log("Checked 24 paired scenes, first passes, 96 variants, off-grid references and endpoint witnesses.")
}
module.exports={M,L,B,observe,score}
if(require.main===module)main().catch(e=>{console.error(e);process.exitCode=1})
