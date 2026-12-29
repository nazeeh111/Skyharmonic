// Reuse only the fixed 24 public simulation seeds and donor schedule.
// The numerical search has no access to the generator's answer key.
"use strict"
const fs=require("node:fs"),assert=require("node:assert/strict"),path=require("node:path")
const root=path.resolve(__dirname,"..")
const read=p=>fs.readFileSync(path.join(root,p))
const hash=p=>require("node:crypto").createHash("sha256").update(read(p)).digest("hex")
const {M,L,S,observe}=require("./limits.cjs")
const C=new Function("SkyMatch","SkyLimits",read("web/continuous.js")+";return SkyContinuous")(M,L)
const files=["docs/continuous-design.md","tools/continuous.cjs","tools/limits.cjs","tools/engine.cjs",
  "web/inference.js","web/simulation.js","web/limits.js","web/continuous.js","results/pairing.json"]
const pins=()=>Object.fromEntries(files.map(p=>[p,hash(p)]))
const inputs=pins(),cases=JSON.parse(read("results/pairing.json")).rows
const base=path.join(root,".local/continuous-v4")
const write=(p,v)=>fs.writeFileSync(p,JSON.stringify(v,null,2)+"\n",{flag:"wx",mode:0o600})
const clean=new Set(["both","first","drift"])

function cover(boxes,depth){
  const d=2**depth
  const key=(x,y,t)=>(d*x+y)*d+t
  const entries=new Set(boxes.map(b=>key(Math.floor((b.x+10000)*d/20000),
    Math.floor((b.y+10000)*d/20000),Math.floor((b.t+30)*d/60))))
  assert.equal(entries.size,boxes.length)
  function ids(x){
    const k=Math.floor(x)
    if(x===k&&x>0&&x<d)return [k-1,k]
    return [Math.min(k,d-1)]
  }
  return ({x,y,t})=>{
    for(const a of ids((x+10000)*d/20000))for(const b of ids((y+10000)*d/20000))
      for(const c of ids((t+30)*d/60))if(entries.has(key(a,b,c)))return true
    return false
  }
}

function simulate(seed,donor){
  const {items:[first,b],answer}=S.generate(seed)
  const a=observe(first),p=observe(b)
  const drift=S.generate(seed,"drift"),absent=S.generate(seed,"absent").items[1]
  assert.deepEqual(drift.answer,answer)
  assert.deepEqual(absent.y,b.y)
  assert.deepEqual(absent.tracks,[b.tracks[1-answer.sources[1]]])
  const swap={...b,y:S.generate(donor).items[1].y}
  assert.notDeepEqual(swap.y,b.y)
  const late={...b,tracks:b.tracks.map(t=>t.map(([s,...v])=>[s-7200,...v]))}
  const arms={both:[a,p],first:[a],drift:drift.items.map(observe),omitted:[a,observe(absent)],
    swapped:[a,observe(swap)],late:[a,observe(late)]}
  assert(Object.values(arms).flat().every(Boolean))
  return {arms,answer}
}

function compareSamples(grid,budget,contains){
  let checked=0
  for(let i=0;i<grid.length;i++)if(grid[i]<=budget){
    const k=Math.floor(i/61)
    const p=M.point(Math.floor(k/9),k%9)
    assert(contains({x:p.x,y:p.y,t:i%61-30}),"Sampled fit outside cover")
    checked++
  }
  return checked
}

async function run(seed,donor,samples){
  const {arms,answer}=simulate(seed,donor)
  const values=[]
  let checked=0
  const grids=new Map()
  for(const [key,passes] of Object.entries(arms)){
    let grid
    if(samples){
      const {B}=require("./enclosure.cjs")
      for(const p of passes)if(!grids.has(p))grids.set(p,await B.run({type:"envelope",passes:[p]}))
      grid=B.combine(passes.map(p=>grids.get(p))).samples
    }
    for(const budget of key==="both"?[25,50,100,200,500]:[50,200,500]){
      let boxes,points
      const result=await C.run({type:"continuous",passes,budget},undefined,(active,witnesses)=>{
        boxes=active;points=witnesses
      })
      const contains=cover(boxes,result.depth)
      assert.equal(result.witnesses,points.length)
      assert.equal(result.retained,boxes.length)
      assert(points.every(contains),"Earlier witness outside final cover")
      const row={seed,key,budget,...result}
      if(samples)checked+=compareSamples(grid,budget,contains)
      if(clean.has(key)){
        const truePoint={x:answer.x,y:answer.y,t:answer.offset}
        row.exact=passes.every((p,j)=>{
          const q=C.session({...p,tracks:[p.tracks[answer.sources[j]]]})
          return M.speeds.some(c=>C.fits(q,q.tracks[0],c,truePoint,budget))
        })
        if(row.exact)assert(contains(truePoint),"The planted fit escaped its cover")
        row.near=points.some(p=>Math.abs(p.t-answer.offset)<=2&&Math.hypot(p.x-answer.x,p.y-answer.y)<=250)
      }
      for(const k of ["space","time"])if(row[k]){
        const unit=k==="space"?100:1000
        row[k]=[Math.floor(row[k][0]*unit)/unit,Math.ceil(row[k][1]*unit)/unit]
      }
      values.push(row)
    }
  }
  assert.equal(values.length,20)
  return {values,checked}
}

async function main(){
  const mode=process.argv[2]
  assert(process.argv.length<=3&&[undefined,"--candidate","--resume","--check-samples"].includes(mode))
  const candidate=mode==="--candidate"||mode==="--resume"
  if(candidate)fs.mkdirSync(base,{recursive:true,mode:0o700})
  const rows=[]
  let checked=0
  for(const {seed,donor} of cases){
    const local=path.join(base,seed+".json")
    let values
    if(mode==="--resume"&&fs.existsSync(local)){
      const previous=JSON.parse(fs.readFileSync(local))
      assert.deepEqual(previous.inputs,inputs)
      values=previous.values
    }else{
      const r=await run(seed,donor,mode==="--check-samples")
      if(candidate)write(local,{inputs,values:r.values})
      values=r.values
      checked+=r.checked
    }
    assert(values.length===20&&values.every(v=>v.seed===seed))
    rows.push(...values)
    console.log("Checked scene",seed,rows.length,"of 480 comparisons",mode==="--check-samples"?checked+" samples":"")
  }
  assert.equal(rows.length,480)
  assert.deepEqual(inputs,pins())
  const data={inputs,rows}
  if(candidate)write(path.join(base,"summary.json"),data)
  else assert.deepEqual(data,JSON.parse(read("results/continuous.json")))
  console.log("Verified all 480 continuous comparisons and",checked,"separate sampled fits.")
}
if(require.main===module)main().catch(e=>{console.error(e);process.exitCode=1})
module.exports={C,cover,simulate}
