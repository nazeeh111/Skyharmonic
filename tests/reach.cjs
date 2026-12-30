"use strict"
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path")
const {execFileSync}=require("node:child_process")
const {SkyMatch:M}=require("../tools/engine.cjs")()
const root=path.resolve(__dirname,"..")
const Reach=new Function("SkyMatch",fs.readFileSync(path.join(root,"web/reach.js"),"utf8")+";return SkyReach")(M)
const index=(x,y,t)=>(9*(Math.floor(y/3)*64+Math.floor(x/3))+3*(y%3)+x%3)*61+t+30
const array=()=>new Float32Array(192*192*61)
function direct(q,rows){
  const sum=rows.reduce((a,b)=>a+b[3],0)
  return rows.reduce((a,[x,y,t,w])=>a+(Math.abs(q.offset-t)<=2&&
    Math.hypot((x+.5)*20000/192-10000-q.x,(y+.5)*20000/192-10000-q.y)<=250?w:0),0)/sum
}
// Alternate enumeration on small clouds, using boundary intersections and
// every possible integer time window. Include a single covered point.
function brute(sets){
  let high=0,safe=0
  const rows=sets.flat(),centres=[]
  for(const [x,y] of rows){
    centres.push([x,y])
    for(const [a,b] of rows){
      const d=(x-a)**2+(y-b)**2
      if(d>0&&d<=4*2.4**2){
        const k=Math.sqrt(2.4**2/d-.25)
        centres.push([.5*(x+a)+k*(b-y),.5*(y+b)-k*(a-x)])
      }
    }
  }
  const totals=sets.map(rr=>rr.reduce((z,r)=>z+r[3],0))
  for(const [a,b] of centres)for(let t=-30;t<=30;t++){
    const weights=sets.map((rr,i)=>rr.reduce((z,[x,y,u,w])=>z+(Math.abs(u-t)<=2&&Math.hypot(a-x,b-y)<2.400000001?w:0),0)/totals[i])
    high=Math.max(high,weights[0])
    safe=Math.max(safe,Math.min(...weights))
  }
  return [high,safe]
}
function make(rows){
  const a=array()
  for(const [x,y,t,w] of rows)a[index(x,y,t)]+=w
  return a
}
const equal=(x,y)=>assert(Math.abs(x-y)<1e-10,x+" != "+y)
async function check(sets){
  const fields=sets.map(make)
  const q=await Reach.optimize(fields,{x:0,y:0,offset:0})
  const [high,safe]=brute(sets)
  equal(q.full.lines[0].both,high)
  if(sets.length>1)equal(q.robust.minimum,safe)
  for(const v of [q.full,q.robust].filter(Boolean)){
    assert(Math.abs(v.x)<=10000&&Math.abs(v.y)<=10000&&Math.abs(v.offset)<=30)
    sets.forEach((s,i)=>equal(direct(v,s),v.lines[i].both))
    equal(v.inside.slice(v.offset+28,v.offset+33).reduce((a,b)=>a+b,0),v.lines[0].both)
    assert(v.lines[0].both<=q.place+1e-12&&v.lines[0].both<=q.time+1e-12)
  }
  return q
}
;(async()=>{
  const masks=JSON.parse(execFileSync(process.env.PYTHON||"python3",["-S","-c",
    "from tools.check_reach import verify_geometry;import json;print(json.dumps(verify_geometry()))"],{cwd:root}))
  assert.deepEqual(Reach.masks.map(m=>({...m,points:m.points.slice().sort(([x,y],[a,b])=>x-a||y-b)})),masks)
  console.log("PASS · 68 boundary intersections, 41 patterns and 9 maximal disk footprints by integer comparisons")
  for(const m of masks){
    const rows=m.points.map(([x,y],i)=>[x+2,y+2,i%2?30:26,1])
    const q=await check([rows])
    assert.equal(q.full.lines[0].both,1)
    assert.equal(q.full.offset,28)
  }
  const row=[[0,0,-30,1],[190,191,-30,1],[191,191,30,2]]
  const d=await check([row])
  equal(d.full.minimum,.5);equal(d.place,.75);equal(d.time,.5)
  const p=[[0,0,-30,2],[191,191,30,1]],z=[[0,0,-30,1],[191,191,30,8]]
  const q=await check([p,z])
  equal(q.full.minimum,1/9);equal(q.robust.minimum,1/3)
  assert.equal((await check([[[0,0,0,1]],[[0,0,5,1]]])).robust.minimum,0)
  let seed=194
  const take=n=>{seed=(1664525*seed+1013904223)>>>0;return Math.floor(n*seed/2**32)}
  for(let trial=0;trial<10;trial++){
    const x=[0,158,184][trial%3],t=[-30,4,21][trial%3]
    await check(Array.from({length:2+trial%3},()=>Array.from({length:6},()=>[x+take(8),x+take(8),t+take(10),1+take(10)])))
  }
  await assert.rejects(Reach.run({type:"reach",passes:[array()],truth:{}}))
  for(const x of [NaN,-1,0,Infinity]){
    const a=array();a[0]=x
    await assert.rejects(Reach.run({type:"reach",passes:[a]}))
  }
  assert((await Reach.run({type:"reach",passes:[null]})).reason)
  assert((await Reach.run({type:"reach",passes:[make([[0,0,-30,1]]),make([[0,0,30,1]])]})).reason)
  const examples=JSON.parse(fs.readFileSync(path.join(root,"web/assets/examples.json"))).examples
  const inputs=examples.map(e=>{
    const a=array()
    for(let j=0;j<e.joint.length;j+=2)a[e.joint[j]]=e.joint[j+1]
    return a
  })
  for(let i=1;i<=3;i++){
    const r=await Reach.run({type:"reach",passes:inputs.slice(0,i)})
    assert(!r.reason)
    assert.equal(r.full.lines.length,i===1?1:i+1)
    assert(r.full.lines[0].both>0)
    console.log(i,"example passes ·",r.full.lines[0].both,r.robust?.minimum??"one pass",r.visited,"footprints")
  }
  console.log("PASS · independent geometric enumeration, model omissions, corners, ties, clocks and refusal")
})().catch(e=>{console.error(e);process.exitCode=1})
