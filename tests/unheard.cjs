"use strict"
const assert=require("node:assert/strict")
const {M}=require("../tools/refinement.cjs")
const {X,mark}=require("../tools/unheard.cjs")
const close=(x,y,eps=1e-9)=>assert(Math.abs(x-y)<eps,String(x)+" differs from "+String(y))

// Enumerate every ordered pair, independently of the production identity.
function reference(samples,x){
  const n=samples.length
  let distance=0,spread=0
  for(const a of samples){
    distance+=Math.abs(a-x)
    for(const b of samples)spread+=Math.abs(a-b)
  }
  return distance/n-spread/(2*n*n)
}
for(let n=1;n<=40;n++){
  const a=Array.from({length:n},(_,j)=>j%7?Math.sin(j+j*n)*30:0).sort((x,y)=>x-y)
  for(const x of [-27,-.01,0,3,219]){
    close(X.crps(a,x),reference(a,x))
    close(X.crps(a.map(v=>v+4),x+4),reference(a,x))
  }
}
assert.equal(X.crps([4,4,4],4),0)
assert.throws(()=>X.crps([3,2],7))
assert.throws(()=>X.crps([],1))
assert.throws(()=>X.crps([NaN],0))
assert.throws(()=>X.schedule(6*M.rate))
for(const seconds of [12,18,36,42.125,119.3,120]){
  const length=Math.floor(seconds*M.rate)
  const {pairs,n,lag}=X.schedule(length)
  assert.equal(n,M.powers(new Float32Array(length)).length)
  assert.equal(pairs[0][0],0)
  assert.equal(pairs.at(-1)[1],n-1)
  assert.equal(new Set(pairs.map(p=>p[0])).size,17)
  assert(pairs.every(([i,j])=>i>=0&&j-i===lag&&j<n))
}
function stamp(index){return Float32Array.from({length:61},(_,j)=>Number(j===index))}
const uniform=new Float32Array(61).fill(1)
for(const k of [0,15,30,55,60])for(const j of [0,7,30,40,60]){
  const z=X.offsets(stamp(k),stamp(j))
  assert.equal(z.mode,j-k)
  assert.equal(z.zero,k===j)
  assert.equal(z.count,1)
  assert.equal(z.mass[60+j-k],1)
}
const neutral=X.offsets(uniform,uniform)
for(let j=-60;j<=60;j++)close(neutral.mass[j+60],(61-Math.abs(j))/(61*61))
close(neutral.same,1/61)
const peaks=stamp(0)
peaks[60]=1
const split=X.offsets(stamp(30),peaks)
assert.equal(split.count,2)
assert(!split.zero&&split.retained[30]&&split.retained[90]&&split.mode===-30)
const right=Float32Array.from([...stamp(34),...uniform])
const left=Float32Array.from([...stamp(30),...stamp(21)])
const shifted=X.offsets(left,right),mirror=X.offsets(right,left)
shifted.mass.forEach((v,i)=>close(v,mirror.mass[120-i]))
const empty=new Float32Array(61)
assert(X.offsets([...empty,...stamp(22)],[...stamp(22),...empty]).reason)
assert(X.offsets(uniform,empty).reason)
assert.throws(()=>X.offsets([1],[2]))
assert.throws(()=>X.offsets(uniform,uniform.map(()=>-1)))
async function withheld(){
  const one=M.examplePass(1),training=new Float32Array(M.G*M.G*M.probes*61)
  const idx=(35*M.G+34)*M.probes+2
  training[idx*61+35]=1
  const opts=X.designs(training)
  assert.equal(opts.both.length,256)
  assert(opts.both.every(u=>u.offset===5&&u.x===opts.both[0].x&&u.y===opts.both[0].y))
  assert(opts.clock.every((v,j)=>v.offset===5&&v.x===opts.traffic[j].x))
  assert(opts.place.every((v,j)=>v.offset===opts.traffic[j].offset&&v.y===opts.both[j].y))
  const task={type:"transfer",training,samples:one.y.length,tracks:one.tracks}
  assert((await X.lock({...task,tracks:[]})).reason)
  await assert.rejects(X.lock({...task,trace:{}}))
  for(const key of ["y","truth","utc","answer","frames","result","clip","held","filename"]){
    await assert.rejects(X.lock({...task,[key]:one.y}))
  }
  const forecast=await X.lock(task)
  assert(!forecast.reason&&forecast.models.both.kept>0)
  const seal=mark(forecast)
  // The weighted point mass permits a separate direct calculation. It
  // must use all available tracks and all three sound speeds.
  for(const [k,[a,b]] of forecast.pairs.entries()){
    const expected=[]
    for(const path of one.tracks)for(const c of M.speeds){
      const line=[]
      for(let i=0;i<forecast.n;i++){
        const at=M.soundAt(path,{...opts.both[0],c,hz:235},i/4+.375)
        if(at)line.push(at.hz)
      }
      if(line.length===forecast.n)expected.push(100*(line[b]/line[a]-1))
    }
    expected.sort((a,b)=>a-b)
    const observed=forecast.models.both.columns[k]
    assert.equal(expected.length*256,observed.length)
    for(const [j,value] of expected.entries()){
      close(value,observed[j*256],1e-6)
      close(value,observed[j*256+255],1e-6)
    }
  }
  const trace=M.trace(M.spectrum(one.y))
  const original=X.grade(forecast,trace)
  const high=X.grade(forecast,{path:trace.path.map(p=>({...p,hz:p.hz*2}))})
  assert(!original.reason)
  assert.deepEqual(original,high)
  const reversed=X.grade(forecast,{path:trace.path.map(p=>({...p,i:forecast.n-1-p.i}))})
  assert(!reversed.reason&&reversed.scores.both.score!==original.scores.both.score)
  assert(X.grade(forecast,{path:[],reason:"unavailable"}).reason)
  assert(X.grade(forecast,{path:trace.path.slice(0,3)}).reason)
  assert.equal(mark(forecast),seal)
  const broken=await X.lock({...task,tracks:[[[0,0,0,2000],[42,5000,2000,2000]]]})
  assert(broken.reason)
  assert(X.grade(broken,trace).reason)
  console.log("PASS · independent forecast, omitted waveform, unknown tone, reversed pitch, all clock differences, score and gaps")
}
withheld().catch(e=>{console.error(e);process.exitCode=1})
