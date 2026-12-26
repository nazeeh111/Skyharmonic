// A small, sparse copy of the three built-in examples for a fast first view.
// No audio, archive, time or position inputs. Recalculate to verify the fixture.
"use strict"
const fs=require("node:fs"),path=require("node:path"),assert=require("node:assert/strict")
const {SkyMatch:M,SkyForecast:F,hashes}=require("./engine.cjs")(["forecast"])
const dest=path.resolve(__dirname,"../web/assets/examples.json")
function sparse(array){
  const entries=[]
  for(let j=0;j<array.length;j++)if(array[j])entries.push(j,array[j])
  return entries
}
function summary({mass,region,time,...meta}){
  return {...meta,mass:sparse(mass),region:sparse(region),time:Array.from(time)}
}
async function main(){
  const start=performance.now(),examples=[]
  assert(process.argv.length===2||process.argv.length===3&&process.argv[2]==="--write")
  for(let i=0;i<3;i++){
    const {y,tracks}=M.examplePass(i)
    const trace=M.trace(M.spectrum(y))
    const {joint,matches,all,...rest}=await M.rank(trace,tracks)
    assert(joint&&matches.length===1&&matches[0].id===0)
    assert.equal(matches[0].total,all.total)
    const {id,best,weight}=matches[0]
    const check=await F.fit(F.split(y).outside,tracks)
    assert(!check.reason&&check.times.length>0)
    examples.push({...rest,leader:{id,best,weight},all:summary(all),joint:sparse(joint),check})
    console.log("Simulated pass",i+1,"supported states",examples.at(-1).joint.length/2,"ms",Math.round(performance.now()-start))
  }
  const json=JSON.stringify({model:hashes["web/inference.js"],forecast:hashes["web/forecast.js"],examples})+"\n"
  if(process.argv[2]==="--write"){
    const tmp=dest+".tmp"
    fs.writeFileSync(tmp,json,{flag:"wx"})
    fs.renameSync(tmp,dest)
  }
  else assert(fs.readFileSync(dest,"utf8")===json,"Example grids changed. Check the model, then regenerate the fixtures.")
  console.log("Verified three synthetic example grids",json.length,"bytes")
}
main().catch(error=>{console.error(error);process.exitCode=1})
