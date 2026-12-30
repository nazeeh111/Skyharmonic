// Directly enumerate positions, start times and error intervals. The
// production method computes the same array by scattering sample mass.
"use strict"
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path")
const read=file=>fs.readFileSync(path.resolve(__dirname,"..",file),"utf8")
const T=new Function(read("web/time-options.js")+";return SkyTimeOptions")()
const {SkyMatch:M}=require("../tools/engine.cjs")()
const equal=(x,y)=>assert(Number.isFinite(x)&&Math.abs(x-y)<2e-9,"A clock comparison differs")
const blank=()=>new Float32Array(192*192*61)
function grid(rows){
  const result=blank()
  for(const [x,y,t,w] of rows){
    const cell=Math.floor(y/3)*64+Math.floor(x/3)
    result[(cell*9+y%3*3+x%3)*61+t+30]+=w
  }
  return result
}
const hit=(x,y,a,b)=>Math.hypot(x-a,y-b)<2.40000001
function brute(groups){
  const rows=groups.flat(),centres=[]
  for(const [x,y] of rows){
    centres.push([x,y])
    for(const [a,b] of rows){
      const d=(x-a)**2+(y-b)**2
      if(!d||d>23)continue
      const u=Math.sqrt(2.4**2/d-.25)
      centres.push([(x+a)/2+u*(b-y),(y+b)/2-u*(a-x)])
    }
  }
  const winners=Array.from({length:13},()=>Array.from({length:121},()=>[0,0]))
  const totals=groups.map(rr=>rr.reduce((s,r)=>s+r[3],0))
  for(const [a,b] of centres){
    const disks=groups.map(rr=>rr.filter(([x,y])=>hit(x,y,a,b)))
    if(!disks[0].length)continue
    // Endpoints and interiors of every bias discontinuity, including
    // cases where the clock lies outside the original support.
    const scores=Array.from({length:289},(_,j)=>{
      const u=(j-144)/4
      const w=disks.map((rr,i)=>rr.reduce((z,[,,t,m])=>z+(Math.abs(t-u)<=2?m:0),0)/totals[i])
      return [w[0],Math.min(...w)]
    })
    for(let t=-60;t<=60;t++){
      const i=144+2*t
      let a=scores[i][0],b=scores[i][1]
      for(let n=0;n<=12;n++){
        if(n)for(let d=2*n-1;d<=2*n;d++){
          a=Math.min(a,scores[i-d][0],scores[i+d][0])
          b=Math.min(b,scores[i-d][1],scores[i+d][1])
        }
        winners[n][t+60][0]=Math.max(winners[n][t+60][0],a)
        winners[n][t+60][1]=Math.max(winners[n][t+60][1],b)
        if(!a)break
      }
    }
  }
  return winners
}
async function check(groups){
  const q=await T.profile(groups.map(grid))
  const want=brute(groups)
  let comparisons=0
  for(const [i,profile] of want.entries())for(const [j,w] of profile.entries()){
    equal(q.full[i][j],w[0]);comparisons++
    if(groups.length>1){equal(q.robust[i][j],w[1]);comparisons++}
    else assert.equal(q.robust,null)
  }
  return comparisons
}
async function main(){
  const sample=JSON.parse(read("web/assets/examples.json")).examples
  const cases=sample.map(e=>{
    const a=blank()
    for(let i=0;i<e.joint.length;i+=2)a[e.joint[i]]=e.joint[i+1]
    return {joint:a}
  })
  const known=JSON.parse(read("web/assets/tolerance.json"))
  for(const n of [2,3]){
    const parts=cases.slice(0,n),combine=rows=>rows.length===1?rows[0].joint:M.combine(rows).joint
    const fields=[combine(parts),...parts.map((_,j)=>combine(parts.filter((a,i)=>i!==j)))]
    const out=await T.profile(fields)
    for(const [j,k] of ["full","robust"].entries()){
      assert.deepEqual(out[k].map(row=>Math.round(Math.max(...row)*1e9)),known[n][j])
      for(const [i,row] of out[k].entries()){
        const best=T.intervals(row,i)
        if(!known[n][j][i])assert(!best.length)
        for(const [start,end] of best){
          assert(start>=-30&&end<=30&&start<=end)
          for(let t=start;t<=end;t+=.5)equal(row[2*(t+30)],Math.max(...row))
        }
      }
    }
    console.log(n,"example passes · ±1.5, ±2 and ±2.5 s",JSON.stringify([3,4,5].map(i=>[T.intervals(out.robust[i],i),T.bands(out.robust[i],i,.5)])))
  }
  const v=await T.profile([grid([[0,0,-30,1],[191,191,30,1]])])
  assert.deepEqual(T.bands(v.full[0],0,.5),[[-30,-28],[28,30]])
  assert.deepEqual(T.intervals(v.full[4],4),[[-30,-30],[30,30]])
  assert.deepEqual(T.intervals(v.full[5],5),[])
  assert.deepEqual(T.bands(v.full[3],3,.5),[[-30,-29.5],[29.5,30]])
  const z=await T.profile([grid([[5,5,-2,1],[5,5,2,1]])])
  assert.deepEqual(T.intervals(z.full[0],0),[[0,0]])
  const holes=await T.profile([grid([[5,5,-2,1],[176,170,2,1]])])
  assert.deepEqual(T.intervals(holes.full[4],4),[[-2,-2],[2,2]])
  assert.deepEqual(T.bands(holes.full[1],1,.5),[[-3.5,-.5],[.5,3.5]])
  await assert.rejects(T.profile([blank()]))
  const invalid=blank();invalid[123]=Infinity
  await assert.rejects(T.profile([invalid]))
  assert.throws(()=>T.bands(v.full[0],0,0))
  let seed=4118
  const next=n=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return Math.floor(n*seed/4294967296)}
  let compared=0
  for(let k=0;k<12;k++){
    const x=[0,113,185][k%3],t=[-30,18,-8,3][k%4]
    const test=Array.from({length:2+k%3},()=>Array.from({length:6},()=>[x+next(7),x+next(7),t+next(13),1+next(7)]))
    compared+=await check(test)
  }
  console.log("PASS ·",compared,"start-time scores, 52 maxima, holes, isolated ties, clipping and failure cases")
}
main().catch(e=>{console.error(e);process.exitCode=1})
