// Private pipe from sky.study.prediction. It contains the same 40 central
// clips and precomputed motion ratios at fixed references. No coordinates,
// filenames, user inputs, external calls or spatial search.
"use strict"
const fs=require("node:fs"),assert=require("node:assert/strict")
const {SkyForecast:F,SkyTransport:T,SkyMatch:M}=require("./engine.cjs")(["forecast","transport"])
const clock=require("./clock_fit.cjs")
const frames=24*4-2,total=frames+120*4,n=40,words=24*M.rate+2*total+1
const raw=fs.readFileSync(0)
assert(raw.length===n*words*4)
const data=new Float32Array(new Uint8Array(raw).buffer)
const list=Array.from({length:n},(_,i)=>{
  let pos=i*words
  const take=m=>{const block=data.subarray(pos,pos+m);pos+=m;return block}
  const audio=take(24*M.rate)
  const {outside,hidden}=F.split(audio)
  const traced=M.trace(M.spectrum(audio))
  const ratios=take(total),late=take(total),jitter=take(1)[0]
  assert(Number.isInteger(jitter)&&Math.abs(jitter)<=30)
  const edges=T.outside(outside)
  const mid=T.inside(hidden,outside.start)
  const rev=T.inside(hidden.slice().reverse(),outside.start)
  const design={start:outside.start*4,length:4*(outside.end-outside.start)-2}
  return {traced,edges,mid,rev,design,hidden,training:F.training(outside),ratios,late,jitter}
})
function single(i,offsets){
  const {training,ratios,hidden}=list[i]
  const {trace,times}=training
  if(trace.reason)return {status:"signal"}
  const p=trace.path
  let best=null
  for(const offset of offsets){
    if(!p.every(q=>{const k=ratios[offset+q.i];return k>.5&&k<1.55}))continue
    const logs=p.map(q=>Math.log(q.hz/ratios[offset+q.i]))
    const a=logs.reduce((s,v)=>s+v,0)/logs.length
    const loss=logs.reduce((s,v)=>s+(v-a)**2,0)
    if(!Number.isFinite(loss)||best&&best.loss<=loss)continue
    best={loss,offset,hz:Math.exp(a)}
  }
  if(!best)return {status:"track"}
  const flight=times.map(t=>{
    const k=ratios[best.offset+Math.round(4*(t-.375))]
    return k>.5&&k<1.55?best.hz*k:NaN
  })
  if(!flight.every(v=>Number.isFinite(v)&&v>0))return {status:"track"}
  const model={flight,bend:F.smooth(p,times)}
  const test=F.evaluate(model,hidden)
  const reverse=F.evaluate(model,hidden.slice().reverse())
  const swap=F.evaluate(model,list[(i+1)%n].hidden)
  return {status:test.state,observed:test.test.hits,smooth:test.control.hits,total:test.test.total,
          flightValid:test.test.valid,smoothValid:test.control.valid,
          reverseSmooth:reverse.control.hits,otherSmooth:swap.control.hits,
          reversed:reverse.test.hits,other:swap.test.hits,reverseAhead:reverse.state==="ahead",otherAhead:swap.state==="ahead"}
}
const output={}
for(const slack of [0,30]){
  const rows=[]
  for(const [i,q] of list.entries()){
    const offsets=slack?Array.from({length:61},(_,j)=>4*(30+q.jitter+j)):[4*60]
    const scores=list.map(({ratios,late})=>{
      const m=T.lock(q.edges,ratios,offsets,q.design)
      const reduced=T.lock(q.edges,ratios,offsets,q.design,1)
      const delayed=T.lock(q.edges,late,offsets,q.design)
      const test=T.reveal(m,q.mid,ratios)
      const reversed=T.reveal(m,q.rev,ratios)
      const one=T.reveal(reduced,q.mid,ratios)
      const wrong=T.reveal(delayed,q.mid,late)
      return [test?.pair,test?.cross,test?.pooled,one?.pooled,reversed?.pooled,wrong?.pooled].map(x=>x??-1000)
    })
    const order=clock.compare(q.traced,list,offsets,frames)
    rows.push({scores,diagnostic:single(i,offsets),order,qualified:!q.traced.reason,
      initial:slack?Math.abs(q.jitter):0})
    if((i+1)%10===0)process.stderr.write("Fixed-reference comparisons · slack "+slack+" · "+(i+1)+" of 40\n")
  }
  output[slack]=rows
}
process.stdout.write(JSON.stringify(output))
