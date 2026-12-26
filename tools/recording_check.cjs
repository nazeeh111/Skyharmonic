// Numerical test for the publisher's fixed observations. It receives mono
// samples and elapsed reference points only. There is no location search.
const fs=require("node:fs"),vm=require("node:vm"),assert=require("node:assert/strict")
const {modern,baseline,scan}=vm.runInThisContext(
  ["web/inference.js","web/scan.js","tools/ridge_v13.js"].map(f=>fs.readFileSync(f,"utf8")).join("\n;\n")+
  "\n;({modern:SkyMatch,baseline:SkyLegacy,scan:SkyScan})")
const raw=fs.readFileSync(0)
const n=raw.readUInt32LE(0),count=raw.readUInt32LE(4)
assert(n>=36*4096&&n<=300*4096&&count>0&&count<10000&&raw.length===8+n*8+count*8)
const floats=new Float32Array(new Uint8Array(raw.subarray(8)).buffer)
const audio=floats.subarray(0,n),noise=floats.subarray(n,2*n),ref=floats.subarray(2*n)
function evaluate(trace,start){
  const pairs=[]
  let j=0
  for(const p of trace.path){
    const t=start+p.t
    while(j<ref.length&&ref[j]<t)j+=2
    if(!j||j===ref.length)continue
    const f=ref[j-1]+(ref[j+1]-ref[j-1])*(t-ref[j-2])/(ref[j]-ref[j-2])
    pairs.push([t,Math.log(p.hz/f)])
  }
  if(pairs.length<24||pairs.at(-1)[0]-pairs[0][0]<12)return {shape:0,absolute:0}
  const residual=pairs.map(p=>p[1]).sort((a,b)=>a-b)
  const shift=.5*(residual[residual.length>>1]+residual[(residual.length-1)>>1])
  const success=offset=>+(residual.filter(x=>Math.abs(Math.exp(x-offset)-1)<=.03).length/residual.length>=.7)
  return {shape:success(shift),absolute:success(0)}
}
async function run(){
  const answers={}
  for(const [arm,y] of [["proposed",audio],["reverse",audio.slice().reverse()],["phase",noise]]){
    const mid=Math.floor((n-36*modern.rate)/2)
    const section=y.subarray(mid,mid+36*modern.rate)
    const measure=(key,trace,start)=>{
      const row=answers[key]??={shape:0,absolute:0}
      row[arm]=+(!!trace&&!trace.reason)
      if(arm==="proposed"&&row[arm])Object.assign(row,evaluate(trace,start))
    }
    for(const [name,m] of [["clip_1_3",baseline],["clip_2",modern]]){
      measure(name,m.trace(m.spectrum(section)),mid/modern.rate)
    }
    const [best]=await scan.suggest(y)
    const trace=best?modern.trace(modern.spectrum(y.subarray(best.start*modern.rate,best.end*modern.rate))):null
    measure("scan_2",trace,best?.start)
  }
  process.stdout.write(JSON.stringify(answers))
}
run().catch(()=>{process.exitCode=1})
