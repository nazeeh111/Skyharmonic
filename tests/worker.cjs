// Exercise the exact worker source in the shipped HTML. No DOM library,
// network, input recording, clock metadata or device permissions required.
const fs=require("node:fs"),assert=require("node:assert/strict"),{Worker}=require("node:worker_threads")
const html=fs.readFileSync("Skyharmonic-Match.html","utf8")
const source=html.split('<script id="compute">')[1].split("</script>")[0]
assert(html.includes("worker-src blob:")&&html.includes("connect-src 'none'"))
const {M,S}=new Function(source+";return {M:SkyMatch,S:SkyScan}")()
const shim=`
const {parentPort}=require("node:worker_threads")
const self={postMessage:(v,t)=>parentPort.postMessage(v,t)}
`
async function submit(task){
  const entry=task.type==="channels"?"SkyChannels":task.type==="reach"?"SkyFixedAnswer":task.type==="transfer"?"SkySignature":task.type==="continuous"?"SkyCover":task.type==="limits"?"SkyLimits":task.type==="envelope"?"SkyEnvelope":"SkyCompute"
  const worker=new Worker(shim+source+';'+entry+'.worker(self);parentPort.on("message",data=>self.onmessage({data}))',{eval:true})
  try{
    return await new Promise((resolve,reject)=>{
      let prior=0
      worker.on("error",reject)
      worker.on("message",data=>{
        if(data.error)return reject(Error(data.error))
        if(data.result){assert.equal(prior,1);resolve(data.result);return}
        assert(data.message&&data.fraction>=prior&&data.fraction<=1)
        prior=data.fraction
      })
      worker.postMessage(task)
    })
  }finally{await worker.terminate()}
}
function wave(y){
  const out=Buffer.alloc(44+2*y.length)
  out.write("RIFF");out.writeUInt32LE(out.length-8,4);out.write("WAVEfmt ",8);out.writeUInt32LE(16,16)
  out.writeUInt16LE(1,20);out.writeUInt16LE(1,22);out.writeUInt32LE(M.rate,24);out.writeUInt32LE(M.rate*2,28)
  out.writeUInt16LE(2,32);out.writeUInt16LE(16,34);out.write("data",36);out.writeUInt32LE(2*y.length,40)
  y.forEach((v,i)=>out.writeInt16LE(Math.round(v*32767),44+2*i))
  return new Blob([out],{type:"audio/wav"})
}
;(async()=>{
  await assert.rejects(submit({type:"unknown"}),/Unknown operation/)
  await assert.rejects(submit({type:"scan",wave:new Blob(["malformed"])}),/WAV/)
  await assert.rejects(submit({type:"envelope",passes:[]}),/finer search/)
  const {stereo}=require("./channels.cjs")
  const signal=M.examplePass(0).y,waveform=stereo(signal)
  const channel=(side,scan=true)=>submit({type:"channels",scan,side,wave:waveform})
  assert.deepEqual(await channel("auto"),{cancellation:true})
  const recovered=await channel("left")
  assert.deepEqual(recovered.y,await M.readWave(stereo(signal,1)))
  assert.equal(recovered.windows.length,1)
  assert.deepEqual((await channel("left",false)).y,recovered.y)
  const item=M.examplePass(1),points=M.trace(M.spectrum(item.y)).path.map(({i,hz})=>({i,hz}))
  const passes=[{points,tracks:item.tracks}]
  const training=new Float32Array(64*64*9*61)
  training[1234]=1
  const response=await submit({type:"reach",passes:[training,training]})
  assert.equal(response.full.lines.length,3)
  assert.equal(response.robust.minimum,1)
  assert.equal(response.curve.length,13)
  assert.equal(response.curve[4].robust.value,1)
  assert.equal(response.curve[5].robust.value,0)
  assert.equal(training[1234],1)
  const examples=JSON.parse(fs.readFileSync("web/assets/examples.json")).examples
  const gridSet=examples.map(({joint})=>{
    const v=new Float32Array(192*192*61)
    for(let i=0;i<joint.length;i+=2)v[joint[i]]=joint[i+1]
    return v
  })
  const checked=JSON.parse(fs.readFileSync("web/assets/tolerance.json"))
  for(const count of [2,3]){
    const data=await submit({type:"reach",passes:gridSet.slice(0,count)})
    assert.equal(Math.round(data.grid.series[3].robust.value*1e9),count===2?10912545:549758412)
    assert.equal(data.grid.series.length,13)
    assert.equal(data.starts.robust.length,13)
    assert.equal(data.starts.robust[3].length,121)
    assert(Math.abs(Math.max(...data.starts.robust[3])-data.curve[3].robust.value)<1e-9)
    for(const [i,k] of ["full","robust"].entries())
      assert.deepEqual(data.curve.map(v=>Math.round(v[k].value*1e9)),checked[count][i])
  }
  await assert.rejects(submit({type:"reach",passes:[training],lat:0}),/Invalid joint/)
  console.log("PASS · the precision worker accepts only grids and leaves the input intact")
  const task={type:"transfer",training,tracks:item.tracks,samples:item.y.length}
  await assert.rejects(submit({...task,y:item.y}),/other passes/)
  const blind=await submit(task)
  assert(blind.models?.both?.kept>0&&training[1234]===1)
  assert(blind.models.both.columns[0] instanceof Float64Array)
  assert.equal(blind.models.both.columns.length,17)
  assert.equal(blind.curves.both.length,blind.models.both.kept*17)
  assert(blind.curves.traffic instanceof Float64Array)
  console.log("PASS · worker accepts only other-pass grid, all new paths and length, transfers four frozen ensembles")
  if(process.argv.includes("--unheard"))return
  await assert.rejects(submit({type:"continuous",passes,budget:600}),/continuous/)
  const bounds=await submit({type:"continuous",passes,budget:200})
  assert.equal(bounds.state,"apart")
  assert(bounds.boxes instanceof Uint16Array&&bounds.points instanceof Uint16Array)
  assert.equal(bounds.points.length,bounds.witnesses*3)
  assert.equal(bounds.boxes.length,bounds.retained*3)
  assert(bounds.witnesses>0&&bounds.seen>1&&bounds.retained>0)
  assert(bounds.space[0]>250||bounds.time[0]>2)
  console.log("PASS · fractional times in the shipped worker and invalid budget")
  const {grid}=await submit({type:"limits",passes})
  const {samples,outer}=await submit({type:"envelope",passes})
  assert(grid instanceof Uint16Array&&samples instanceof Uint16Array&&outer instanceof Uint16Array)
  for(let j=0;j<grid.length;j++){
    assert(outer[j]<=grid[j])
    assert.equal(grid[j],samples[(Math.floor(j/61)*9+4)*61+j%61])
  }
  assert.equal(grid.filter(t=>t<=200).length,61)
  assert.equal(outer.filter(t=>t<=200).length,1241)
  console.log("PASS · centre and enclosure workers, aligned grid, transfer and malformed input")
  const d=S.demo()
  const {windows,y}=await submit({type:"scan",wave:wave(d.y)})
  assert.equal(windows.length,3)
  assert(y instanceof Float32Array&&y.length===d.y.length)
  const items=S.cut(y,windows,d.utc)
  for(const c of items)c.tracks=S.demoTracks(d.tracks,c.elapsed,c.y.length/M.rate)
  const result=await submit({type:"match",items})
  assert(result.every(c=>c.result.matches?.length))
  const combined=M.combine(result.map(c=>c.result))
  const k=Math.floor((1240+10000)/M.step)+M.G*Math.floor((1550+10000)/M.step)
  assert(combined.all?.region[k]&&M.supports(combined,k,7))
  console.log("PASS · bundled worker, actual WAV Blob, all three windows, shared position and clock, bad inputs")
})().catch(e=>{console.error(e);process.exitCode=1})
