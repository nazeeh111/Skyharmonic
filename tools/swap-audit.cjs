// Post-hoc stress test on generated sound only. Recreate all swaps which
// qualified individually, including those rejected when the two fits met.
"use strict"
const fs=require("node:fs"),path=require("node:path"),assert=require("node:assert/strict")
const {SkyMatch:M,SkyCompute:C,SkyForecast:F}=require("./engine.cjs")(["forecast"])
const read=p=>fs.readFileSync(path.join(__dirname,"..",p),"utf8")
const S=new Function("SkyMatch",read("web/simulation.js")+";return SkySimulation")(M)
async function predict(item){
  const {outside,hidden}=F.split(item.y)
  const model=await C.run({type:"predict",outside,tracks:item.tracks},()=>{})
  if(model.reason)return "No fit"
  const {test,control,state}=F.evaluate(model,hidden)
  assert.equal(test.total,54);assert.equal(control.total,54)
  return test.hits+" / "+control.hits+" ("+state+")"
}
async function fit(item){
  const {utc,y,tracks}=item
  const [scored]=await C.run({type:"match",items:[{utc,y,tracks}]},()=>{})
  return scored.result
}
async function main(){
  const ledger=JSON.parse(read("results/pairing.json"))
  const selected=ledger.rows.filter(r=>r.swapped.qualified)
  assert.equal(ledger.rows.length,24)
  console.log("| Original | Donor | Genuine second pass | Swapped second pass | Combined after swap |")
  console.log("| --- | --- | --- | --- | --- |")
  for(const row of selected){
    const [a,b]=S.generate(row.seed).items
    const swapped={...b,y:S.generate(row.donor).items[1].y}
    M.validateSession([a,swapped])
    const first=await fit(a),second=await fit(swapped)
    assert(!second.reason)
    const joined=M.combine([first,second])
    assert.equal(!joined.reason,row.swapped.answered)
    const outcome=joined.reason?"Decline":joined.all.area.toFixed(2)+" km², "+(joined.all.hi-joined.all.lo)+" s"
    // The prediction uses only the tested second clip's flanks and its
    // candidate paths. The full-pass verdict above is never given to it.
    console.log("| "+[row.seed,row.donor,await predict(b),await predict(swapped),outcome].join(" | ")+" |")
  }
}
main().catch(e=>{console.error(e);process.exitCode=1})
