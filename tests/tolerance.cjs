// A deliberately slow reference for small weighted, off-centre examples.
// The production code uses nine masks and a monotone stack. Here we use
// actual circle intersections, quarter-second clocks and direct sums.
"use strict"
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path")
const {execFileSync}=require("node:child_process")
const root=path.resolve(__dirname,"..")
const read=name=>fs.readFileSync(path.join(root,name),"utf8")
const T=new Function(read("web/tolerance.js")+";return SkyTolerance")()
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
  const winners=Array.from({length:13},()=>[0,0])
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
        winners[n][0]=Math.max(winners[n][0],a)
        winners[n][1]=Math.max(winners[n][1],b)
        if(!a)break
      }
    }
  }
  return winners
}
function witness(entry,groups,n){
  if(!entry.value)return
  const a=(entry.x+10000)*192/20000-.5,b=(entry.y+10000)*192/20000-.5
  const o=entry.offset,shift=entry.bias
  assert(Math.abs(shift)<=n/2&&Math.abs(o)<=30&&Number.isInteger(o*2))
  assert(Math.abs(entry.x)<=10000&&Math.abs(entry.y)<=10000)
  const total=groups.map(rows=>rows.reduce((s,r)=>s+r[3],0))
  const evaluate=(s,g)=>groups[g].reduce((p,[x,y,t,w])=>
    p+(hit(x,y,a,b)&&Math.abs(t+s-o)<=2?w:0),0)/total[g]
  equal(evaluate(shift,entry.drop),entry.value)
  for(let g=0;g<groups.length;g++)for(let i=-2*n;i<=2*n;i++)
    assert(evaluate(i/4,g)+1e-9>=entry.value)
}
async function check(groups){
  const q=await T.optimize(groups.map(grid))
  const want=brute(groups)
  assert.equal(q.curve.length,13)
  for(const [i,r] of q.curve.entries()){
    equal(r.full.value,want[i][0])
    witness(r.full,groups.slice(0,1),i)
    if(groups.length>1){
      equal(r.robust.value,want[i][1])
      witness(r.robust,groups,i)
    }else assert.equal(r.robust,null)
  }
  return q
}
async function main(){
  const samples=JSON.parse(read("web/assets/examples.json")).examples
  const fields=samples.map(e=>{
    const q=blank()
    for(let i=0;i<e.joint.length;i+=2)q[e.joint[i]]=e.joint[i+1]
    return q
  })
  const exact=JSON.parse(execFileSync(process.env.PYTHON||"python3",["-S","tools/tolerance_exact.py"],{cwd:root}))
  assert.deepEqual(exact,JSON.parse(read("web/assets/tolerance.json")))
  for(const n of [2,3]){
    const q=await T.run({type:"reach",passes:fields.slice(0,n)})
    assert(!q.reason&&q.robust&&q.curve.length===13)
    for(const [g,k] of ["full","robust"].entries()){
      assert.deepEqual(q.curve.map(row=>Math.round(1e9*row[k].value)),exact[n][g])
    }
    equal(q.curve[0].full.value,q.full.lines[0].both)
    equal(q.curve[0].robust.value,q.robust.minimum)
    if(n===2)equal(q.full.minimum,.028887901502001875)
  }
  console.log("PASS · 52 clock optima match independent rational sums and every disk pattern")
  const edge=await check([[[0,0,-30,1]]])
  equal(edge.curve[4].full.value,1)
  equal(edge.curve[5].full.value,0)
  await check([[[191,191,30,3],[191,190,29,6]],[[191,191,30,1]]])
  const plateau=await check([[[99,100,-2,1],[99,100,2,1]]])
  equal(plateau.curve[0].full.value,1)
  equal(plateau.curve[1].full.value,.5)
  await check([[[5,5,-3,8],[6,5,1,4]],[[8,7,5,7],[9,6,2,9]]])
  await check([[[11,13,2,1]],[[11,14,2,1]],[[90,90,2,1]]])
  const continuous=await check([[[85,83,1,1],[85,83,6,1]]])
  equal(continuous.curve[6].full.value,0)
  let seed=31571
  const next=n=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return Math.floor(n*seed/4294967296)}
  for(let i=0;i<12;i++){
    const x=[0,149,185][i%3],t=[-30,16,-8,2][i%4]
    await check(Array.from({length:2+i%3},()=>Array.from({length:6},()=>[x+next(7),x+next(7),t+next(15),1+next(7)])))
  }
  const invalid=blank();invalid[12]=NaN
  await assert.rejects(T.run({type:"reach",passes:[invalid]}))
  await assert.rejects(T.run({type:"reach",passes:fields,metadata:{}}))
  await assert.rejects(T.run({type:"reach",passes:[]}))
  assert((await T.run({type:"reach",passes:[null]})).reason)
  const a=grid([[3,3,3,1]]),b=grid([[3,3,4,1]])
  assert((await T.run({type:"reach",passes:[a,b]})).reason)
  const c=grid([[3,3,3,.05],[3,3,4,1]])
  assert(!(await T.run({type:"reach",passes:[a,c]})).reason)
  const low=grid([[3,3,3,.049],[3,3,4,1]])
  assert((await T.run({type:"reach",passes:[a,low]})).reason)
  console.log("PASS · 18 direct geometric comparisons across all 13 bounds, signed bias witnesses, edges and refusals")
}
main().catch(e=>{console.error(e);process.exitCode=1})
