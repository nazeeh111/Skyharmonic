// Run on generated PCM or analytic spectra. No device, files or clock needed.
"use strict"
const assert=require("node:assert/strict"),fs=require("node:fs")
const {SkyForecast:F,SkyEvidence:E,SkyTransport:T,SkyMatch:M,SkyCompute:C}=require("../tools/engine.cjs")(["forecast","transport","evidence"])
const {examples}=JSON.parse(fs.readFileSync("web/assets/examples.json"))
const preview=new Function("SkyMatch",fs.readFileSync("web/examples.js","utf8")
 .replace("/* simulated grids */[]",JSON.stringify(examples))+";return SkyExamples")(M)
const change=(a,b,amount)=>assert(Math.abs(a-b)<amount,[a,b].join(" vs "))
const hz=4096
async function test(){
  assert.equal(F.verdict(23,17,40),"ahead")
  assert.equal(F.verdict(23,18,40),"ambiguous")
  assert.equal(F.verdict(19,1,40),"weak")
  // The two side maxima are averaged in log power (dB).
  const asymmetric=new Float32Array(1350).fill(-60)
  asymmetric[200]=0;asymmetric[188]=0;asymmetric[212]=-20
  assert.deepEqual(F.measure(asymmetric,200),{lift:10,hit:true})
  const opt=require("../tools/clock_fit.cjs")
  const testPath=Array.from({length:30},(_,i)=>({i,hz:257-i}))
  const profile=Float32Array.from(Array.from({length:36},(_,i)=>(257-i+4)/220))
  assert.equal(opt.fit(testPath,profile,[0,4]).k,4)
  assert.equal(opt.fit(testPath,new Float32Array(36).fill(1.65),[0,4]),null)
  assert.equal(opt.fit(testPath,new Float32Array(36).fill(.5),[0,4]),null)
  assert.equal(opt.fit(testPath.slice(0,23),profile,[4]),null)
  assert.equal(opt.order(testPath,30)[0].hz,228)
  const block={rows:Array.from({length:10},()=>[{u:100*Math.log(250),v:5}]),start:0}
  const profile2=new Float32Array(30).fill(1);profile2.fill(0,0,2)
  const right={...block,start:20},middle={...block,start:10}
  const compare=ratios=>T.reveal(T.lock([block,right],ratios,[0],{start:10,length:10}),middle,ratios)
  const still=Float32Array.from(profile2,r=>r>.5&&r<1.55?1:0)
  change(compare(profile2).cross,.9,1e-8)
  change(compare(profile2).cross,compare(still).cross,1e-8)
  const sample=M.example()
  const {outside,hidden}=F.split(sample.y)
  assert.equal(outside.start,14);assert.equal(outside.end,28)
  assert.notEqual(hidden.buffer,sample.y.buffer)
  assert.notEqual(outside.left.buffer,sample.y.buffer)
  assert.notEqual(outside.right.buffer,sample.y.buffer)
  const alternative=sample.y.slice()
  // Overwrite the excluded centre and both filter guards.
  alternative.fill(NaN,13.75*hz,28.25*hz)
  const untouched=F.split(alternative).outside
  assert.deepEqual(outside,untouched)
  assert.deepEqual(F.training(outside),F.training(untouched))
  assert(F.training(outside).trace.path.every(p=>p.t+.375<=13.75||p.t-.375>=28.25))
  await assert.rejects(C.run({type:"predict",hidden,outside,tracks:sample.tracks},()=>{}),/isolated/)
  assert.throws(()=>F.split(sample.y.slice(0,17*hz)),/18/)
  const silent=F.split(new Float32Array(24*hz))
  assert((await F.fit(silent.outside,sample.tracks)).reason)
  const f=t=>Math.exp(5.6-t*.008+2e-4*t*t-1e-5*t**3)
  const path=[1,2,4,6,7,18,20,21,24].map(t=>({t,hz:f(t)}))
  const x=[9,12,15]
  F.smooth(path,x).forEach((v,i)=>change(v,f(x[i]),1e-8))
  console.log("PASS · separate buffers, blank guard and centre, no crossing frames or clock leaks, analytic cubic")
  const items=[]
  for(let i=0;i<3;i++){
    const item=preview.read(i)
    const {sampleCheck:model,result}=item,split=F.split(item.y)
    items.push(item)
    assert.equal(result.joint.length,2248704)
    const grade=F.evaluate(model,split.hidden)
    assert.equal(grade.test.total,54)
    assert.equal(grade.test.hits,54)
    assert.equal(grade.state,i===1?"ahead":"ambiguous")
    assert.equal(F.evaluate(model,split.hidden.slice().reverse()).state,"weak")
    assert.equal(F.evaluate(model,new Float32Array(split.hidden.length)).test.hits,0)
    assert.equal(F.evaluate(model,F.split(M.examplePass((i+1)%3).y).hidden).state,"weak")
    const train=T.outside(split.outside),where={length:54,start:56}
    const wait=T.lock(train,model.ratios,[0],where)
    assert(wait)
    const midd=T.inside(split.hidden,split.outside.start)
    const real=T.reveal(wait,midd,model.ratios)
    const rev=T.reveal(wait,T.inside(split.hidden.slice().reverse(),14),model.ratios)
    assert(0<=real.pooled&&real.pooled<=1)
    assert(real.cross>rev.cross)
    assert.equal(model.ratios.length,item.frames.length)
    assert.equal(T.lock(train,new Float32Array(166),[0],where),null)
    const section=E.section(result)
    for(const axis of [0,1])for(let j=0;j<61;j++)
      change(E.column(section,axis,j-30).total,result.all.time[j],1e-7)
    if(!i){
      assert.equal(section.preferred,0)
      change(section.axes[0].slope,124,2)
    }
  }
  assert.equal(E.influence(items).length,3)
  const pair=M.combine(items.slice(0,2).map(x=>x.result))
  assert.equal(E.influence(items).at(-1).area,pair.all.area)
  // Both cells and both times have mass, yet the crossed pairs are empty.
  // Two contributing probes still count as one cell and second.
  const joint=new Float32Array(3*M.probes*61),time=new Float64Array(61)
  joint[61+29]=4;joint[4*61+29]=2;joint[28]=1
  joint[M.probes*61+31]=3;joint[2*M.probes*61+29]=1
  time[28]=1;time[29]=7;time[31]=3
  const grid=E.pairs({joint,all:{region:[1,1,0],mass:[7,3,1],time,total:11,lo:-1,hi:1}})
  assert.deepEqual(grid.order,[0,1])
  assert.equal(grid.share,9/11)
  assert.equal(grid.possible,6)
  assert.equal(grid.supported,2)
  assert.equal(grid.cells.get(0).weights[29],6)
  assert.equal(grid.cells.get(0).miss,31)
  assert.equal(grid.cells.get(1).miss,29)
  assert.equal(grid.cells.get(1).best,31)
  assert.equal(E.pairs({reason:"absent"}),null)
  const {prefix}=require("../tools/pairing.cjs")
  const tied=[{weight:9,product:25},{weight:0,product:25,truth:true},{weight:1,product:25}]
  assert.deepEqual(prefix(tied,"weight",10),{count:1,share:.9,hit:false,zero:0})
  assert.deepEqual(prefix(tied,"product",10),{count:3,share:1,hit:false,zero:1})
  const tieAtBoundary=[{weight:8},{weight:1},{weight:1,truth:true}]
  assert.deepEqual(prefix(tieAtBoundary,"weight",10),{count:3,share:1,hit:true,zero:0})
  for(const result of [items[0].result,pair]){
    const p=E.pairs(result)
    let sum=0,count=0
    for(const k of p.order){
      const cell=p.cells.get(k)
      change(cell.weights.reduce((a,b)=>a+b),result.all.mass[k],1e-6)
      for(let offset=result.all.lo;offset<=result.all.hi;offset++){
        if(M.supports(result,k,offset))count++
        sum+=cell.weights[offset+30]
      }
    }
    assert.equal(p.supported,count)
    change(p.share,sum/result.all.total,1e-10)
    assert(p.share>=.8-1e-7&&p.share<=1+1e-7)
    console.log("PASS · cell and clock pairs",count,"of",p.possible,"joint share",p.share)
  }
  const missing={result:{reason:"test control"}}
  const removed=E.influence([items[0],missing,items[1]])
  assert(removed[0].conflict&&removed[2].conflict&&removed[1].area===pair.all.area)
  const flight=[[0,10,200,1000],[20,1010,1200,1000]]
  assert.equal(E.atReception(flight,{offset:5},5).x,510)
  assert.equal(E.atReception(flight,{offset:5},16),null)
  assert.equal(E.atReception([flight[0],[50,1,1,1]],{offset:0},16),null)
  console.log("PASS · three forecast controls, multi-tone reversal, clock and map mass, pass omissions, no extrapolation")
  if(process.argv.includes("--full")){
    const prediction=await C.run({type:"predict",outside:untouched,tracks:sample.tracks},()=>{})
    assert.deepEqual(prediction,items[0].sampleCheck)
    console.log("PASS · refitting from untouched flanks yields the identical forecast")
  }
}
test().catch(e=>{console.error(e.message.slice(0,180),e.stack.split("\n").find(x=>x.includes('forecast.cjs:')));process.exitCode=1})
