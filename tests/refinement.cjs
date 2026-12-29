"use strict"
const assert=require("node:assert/strict")
const {R,M,generate,inputsFor,list}=require("../tools/refinement.cjs")
function probe(){
  assert.equal(R.clockResidual([[1,0,0],[0,1,0],[2,3,0]]),0)
  assert.equal(R.clockResidual([[1,0,0],[0,1,0],[0,0,1]]),1)
  assert.equal(R.solve([[0,0],[0,0]],[1,1]),null)
  assert.deepEqual(R.solve([[0,1],[1,0]],[2,3]),[3,2])
  const track=[[-2,4,0,272],[0,204,0,272],[2,4,0,272]]
  const p={track,path:M.prepare(track),n:1,curve:new Float64Array(1),index:[0],
    limit:.03,original:[Math.log(190)]}
  const v=[0,0,.62500005,340]
  assert(R.objective([p],v,true))
  assert.equal(R.displayed([p],v),false)
  v[2]=.625
  assert(R.objective([p],v,true)&&R.displayed([p],v))
  assert(!R.objective([p],[0,0,16,340],true))
  assert(!R.objective([{...p,path:M.prepare([[0,0,0,100],[50,30,50,100]])}],v,true))
  // Both clock endpoints and fractional steps on a smooth 3D path.
  const path=Array.from({length:60},(_,i)=>[i*3-90,100*(i*3-90),400,1300+i*10])
  const q={...p,path:M.prepare(path),track:path}
  for(const t of [-30,-.125,.125,30]){
    const at=[120,510,t,340]
    assert(R.objective([q],at,true)&&R.displayed([q],at))
  }
  for(const seed of [201,202,203,204]){
    const one=generate(seed),two=generate(seed,true)
    assert.deepEqual(one.truth,two.truth)
    const a=inputsFor(seed,false,seed===204?201:seed+1)
    assert.deepEqual(a.a.y,one.items[0].y)
    assert(!Object.hasOwn(a,"truth"))
    assert.deepEqual(a.both.y,a.removed.y)
    assert.deepEqual(a.both.tracks,a.swapped.tracks)
    assert.deepEqual(a.both.tracks[1-one.truth.sources[1]],a.removed.tracks[0])
    for(let i=0;i<2;i++){
      assert.notDeepEqual(one.items[i].y,two.items[i].y)
      for(let j=0;j<2;j++){
        const [t,x,y,z]=one.items[i].tracks[j][0]
        const [u,b,c,d]=two.items[i].tracks[j][0]
        assert(Math.abs(t-u)<=.15&&Math.abs(x-b)<=20&&Math.abs(c-y)<=20&&Math.abs(d-z)<=25)
      }
    }
  }
  const a=list([1,2,3,4])
  assert(a.every(q=>q.seed!==q.donor)&&new Set(a.map(q=>q.donor)).size===4)
}
async function short(){
  const items=[0,1].map(i=>M.examplePass(i))
  const point={x:1197.9166666667,y:1510.4166666667,offset:7}
  for(const item of items){
    item.trace=M.trace(M.spectrum(item.y))
    item.result={joint:true,matches:[{id:0}],limit:.02}
  }
  const a=items.map(d=>R.assignment(d,point))
  for(const phase of [false,true]){
    const out=R.polish(items,a,point,phase)
    assert(out?.accepted&&out.before>out.after)
    assert(Math.hypot(out.point.x-1240,out.point.y-1550)<20)
    assert(Math.abs(out.point.offset-7)<.12)
    assert(out.speeds.every(v=>v>=333&&v<=347))
    assert(out.clockResidual>=0&&out.clockResidual<=1)
    assert(out.checks.length===4)
    if(!phase)assert.equal(out.used,0)
  }
  const changed=items.map(d=>({...d,y:new Float32Array(d.y.length)}))
  const raw=R.polish(changed,a,point)
  assert(raw&&raw.used===0)
  assert.deepEqual(raw,R.polish(items,a,point,false))
  assert.equal(R.polish(items,[null,a[1]],point),null)
  assert.equal(R.polish(items,a,{...point,offset:30.1}),null)
  items[0].result.limit=.00001
  assert.equal(R.polish(items,a,point),null)
  items[0].result.joint=null
  assert.equal(R.polish(items,a,point),null)
  console.log("PASS · time endpoints, segment ambiguity, phase fallback, two-path refinement and point limits")
}
probe()
short().catch(e=>{console.error(e);process.exitCode=1})
