// Cross every eligible forecast and sound. Source data are generated.
"use strict"
const path=require("node:path"),fs=require("node:fs"),assert=require("node:assert/strict")
const v8=require("node:v8"),root=path.resolve(__dirname,"..")
const sha=x=>require("node:crypto").createHash("sha256").update(x).digest("hex")
const read=k=>fs.readFileSync(path.join(root,k))
const encode=q=>JSON.stringify(q)+"\n"
const {M,C}=require("./refinement.cjs"),{X,mark}=require("./unheard.cjs")
const {generate}=require("./turning-scenes.cjs")
const S=new Function("SkyMatch","SkyTransfer",read("web/signature.js")+";return SkySignature")(M,X)
const files=()=>Object.fromEntries(["docs/specificity-design.md","tools/specificity.cjs","web/signature.js",
  "web/transfer.js","web/inference.js","tools/turning-scenes.cjs","tools/unheard.cjs","tools/engine.cjs",
  "web/compute.js","web/scan.js","web/library.js","web/map.js","results/unheard-turning.json"].map(k=>[k,sha(read(k))]))
const pins=files()
const observed=JSON.parse(read("results/unheard-turning.json"))
const micro=n=>Math.round(1e6*n)
const hashArray=a=>sha(Buffer.from(a.buffer,a.byteOffset,a.byteLength))
function digest(model){
  const {curves,...base}=model
  return {marginal:mark(base),motion:curves?[hashArray(curves.traffic),hashArray(curves.both)]:[]}
}
async function build(seed){
  const [a,b]=generate(seed).items
  await C.run({type:"match",items:[a]},()=>{})
  if(!a.result.joint)return {reason:"anchor"}
  return S.run({type:"transfer",tracks:b.tracks,samples:b.y.length,training:a.result.joint})
}
function measurement(seed){
  const b=generate(seed).items[1]
  return M.trace(M.spectrum(b.y))
}
function sealedFile(file,data){
  if(!fs.existsSync(file))fs.writeFileSync(file,data,{flag:"wx",mode:0o600})
  assert.equal(sha(fs.readFileSync(file)),sha(data))
}
function grade(model,signal){
  const q=X.grade(model,signal)
  const s=S.score(model,q.values)
  if(!s||q.n!==17||q.reason)return null
  const {traffic,both}=s.measures[0]
  return {loss:[micro(q.scores.traffic.score),micro(q.scores.both.score),micro(traffic),micro(both)],
    shifts:s.measures.map(m=>micro(m.gain)),count:s.ahead,peak:s.other.offset}
}
async function panel(name,mode){
  assert(["discovery","new","dev"].includes(name))
  const dev=name==="dev",discovery=name==="discovery"
  const dir=path.join(root,".local","specificity",name)
  const keep=["--lock","--resume"].includes(mode)
  const seeds=dev?[301,302]:Array.from({length:24},(_,i)=>i+(discovery?8201:9201))
  if(keep){
    fs.mkdirSync(dir,{recursive:true,mode:0o700})
    if(mode==="--lock")assert.equal(fs.readdirSync(dir).length,0)
    assert(!fs.existsSync(path.join(dir,"summary.json")))
  }
  const models=[],hashes=[]
  for(const seed of seeds){
    const filename=path.join(dir,seed+".bin")
    let model
    if(mode==="--resume"&&fs.existsSync(filename)){
      const stored=v8.deserialize(fs.readFileSync(filename))
      assert.deepEqual(stored.pins,pins)
      assert.equal(stored.seed,seed)
      model=stored.model
      assert.deepEqual(stored.hash,digest(model))
    }else{
      model=await build(seed)
      if(keep)sealedFile(filename,v8.serialize({seed,pins,model,hash:digest(model)}))
    }
    models.push(model)
    hashes.push(digest(model))
    console.log("Forecast",name,models.length,"of",seeds.length)
  }
  const manifest={files:pins,seeds,hashes}
  assert.deepEqual(files(),pins)
  if(keep)sealedFile(path.join(dir,"lock.json"),encode(manifest))
  const seal=sha(encode(manifest))
  console.log("All forecasts fixed",name,seal)
  // No measurement routine for pass 2 runs before the preceding lock.
  const sounds=seeds.map(measurement)
  const rows=[]
  for(const [i,seed] of seeds.entries()){
    const model=models[i],status=model.reason==="anchor"?"anchor":model.reason?"paths":null
    if(discovery&&!status){
      const ref=observed.rows[i]
      assert.equal(ref.seed,seed)
      const known=ref.grades.intact
      const q=X.grade(model,sounds[i])
      assert.equal(q.n,known.pairs)
      if(known.status==="graded")assert.deepEqual(X.keys.map(k=>micro(q.scores[k].score)),known.scores.slice(0,4))
      if(keep&&fs.existsSync(path.join(root,".local","unheard","turning",seed+"-before.json"))){
        const prior=JSON.parse(read(".local/unheard/turning/"+seed+"-before.json"))
        assert.equal(hashes[i].marginal,prior.forecasts.b)
      }
    }
    const scores=status?[]:sounds.map(signal=>grade(model,signal))
    const own=scores[i]
    rows.push({seed,status:status||(own?"graded":"trace"),forecast:hashes[i],
      columns:scores.map(v=>v?.loss||null),shifts:own?.shifts||[],count:own?.count??null,peak:own?.peak??null})
  }
  assert.deepEqual(files(),pins)
  const result={files:pins,seal,rows}
  if(dev){
    assert(rows.some(r=>r.status==="graded"))
    console.log("PASS · development forecast, held pitch and swaps")
  }else if(keep)sealedFile(path.join(dir,"summary.json"),encode(result))
  else assert.deepEqual(result,JSON.parse(read("results/specificity-"+name+".json")))
  console.log("PASS ·",name,rows.length,"cases")
}
module.exports={S,X,grade}
if(require.main===module)(async()=>{
  const [name,mode]=process.argv.slice(2)
  assert(process.argv.length<=4&&[undefined,"--resume","--lock"].includes(mode))
  if(!name)assert(!mode)
  for(const key of name?[name]:["discovery","new"])await panel(key,mode)
})().catch(e=>{
  console.error(e.name,String(e.message).slice(0,240),String(e.stack).split("\n").find(v=>v.includes("specificity.cjs:")))
  process.exitCode=1
})
