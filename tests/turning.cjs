// Independent checks for the second trajectory family. Use development cases only.
"use strict"
const assert=require("node:assert/strict")
const {smooth,valid,proposal}=require("../tools/turning-fit.cjs")
const {generate,kinematics,sample}=require("../tools/turning-scenes.cjs")
const {inputs}=require("../tools/turning.cjs")
const {M}=require("../tools/refinement.cjs")
const close=(x,y,e=1e-8)=>assert(Math.abs(x-y)<e)
for(const direction of [-1,1]){
  const curve=kinematics(300,-1200,1800,2.8,120,direction*.004,direction*4)
  for(const t of [-25,0,14,42]){
    const p=curve(t),u=curve(t+.0001),v=curve(t-.0001)
    for(let k=0;k<3;k++)close(p[k+3],(u[k]-v[k])*5000,2e-6)
    close(Math.hypot(p[3],p[4]),120)
    const [emission,range]=sample(curve,[107,-800],340,t,true)
    close(emission+range/340,t)
    const g=curve(emission)
    close(Math.hypot(g[0]-107,g[1]+800,g[2]),range)
    const rate=1/(1+((g[0]-107)*g[3]+(g[1]+800)*g[4]+g[2]*g[5])/(340*range))
    const finite=(sample(curve,[107,-800],340,t+.0001)[0]-sample(curve,[107,-800],340,t-.0001)[0])*5000
    close(finite,rate,1e-6)
  }
}
const path=[0,2,5,9,14,17].map(t=>[t,t*120+.2*t*t,t*2,1300+t])
const before=structuredClone(path),dense=smooth(path)
assert.deepEqual(before,path)
for(const p of path)assert(dense.includes(p))
for(const [i,[t,x,y,z]] of dense.entries()){
  if(i)assert(t-dense[i-1][0]>0&&t-dense[i-1][0]<=.50000001)
  if(t>=2&&t<=14)close(x,t*120+.2*t*t)
  close(y,2*t);close(z,1300+t)
}
assert.equal(smooth([path[0],path[0]]),null)
assert.equal(smooth([path[0],[1,321,0,1400]]),null)
assert.equal(smooth([[0,0,0,1500],[1,110,0,1500],[2,109,0,1500]]),null)
assert.equal(smooth([path[0],[1,20,0,-9]]),null)
const broken=smooth([...path,[60,8100,0,1500],[64,8500,-30,1501]])
assert(!broken.some(q=>q[0]>17&&q[0]<60))
assert.equal(M.soundAt(broken,{x:0,y:0,offset:0,c:340,hz:200},52),null)
assert.equal(proposal([],{}),null)
const items=[M.examplePass(0),M.examplePass(1)]
for(const item of items){
  item.trace=M.trace(M.spectrum(item.y));item.result={limit:.02}
}
const point={x:1240,y:1550,offset:7}
assert(valid(items,[{id:0},{id:0}],point,[340,340]))
assert(!valid(items,[{id:0},{id:0}],{...point,offset:-27},[340,340]))
items[0].trace.path[4].hz*=3
assert(!valid(items,[{id:0},{id:0}],point,[340,340]))
for(const seed of [301,302]){
  const donor=603-seed
  const truth=generate(seed,true)
  const {a,b,swapped,removed,slip}=inputs(seed,donor)
  for(const k of [a,b,swapped,removed,slip]){
    assert.deepEqual(Object.keys(k).sort(),["tracks","utc","y"])
    assert.equal(k.y.length,36*4096)
    for(const track of k.tracks){
      assert(smooth(track))
      for(let i=1;i<track.length;i++){
        const step=track[i][0]-track[i-1][0]
        assert(step>=3&&step<=7)
      }
    }
  }
  assert.notDeepEqual(swapped.y,b.y)
  assert.deepEqual(swapped.tracks,b.tracks)
  assert.deepEqual(removed.y,b.y)
  assert.deepEqual(removed.tracks,[b.tracks[1-truth.sources[1]]])
  assert.deepEqual(slip.y,b.y)
  assert.deepEqual(slip.tracks,b.tracks.map(t=>t.map(([s,...v])=>[s+(seed%2?4:-4),...v])))
  // Recover the known circle's emission-centred slant bounds at nominal time
  // from the reported paths, without using any test signal to select them.
  for(const [i,k] of [a,b].entries()){
    const track=k.tracks[truth.sources[i]]
    const report=track.reduce((p,q)=>Math.abs(q[0]-truth.offset-12)<Math.abs(p[0]-truth.offset-12)?q:p)
    assert(Math.hypot(report[1]-truth.x,report[2]-truth.y)<3500)
  }
}
console.log("PASS · turning emission, frequency derivative, nonuniform smoothing, original path checks, gaps, omissions and clock slips")
