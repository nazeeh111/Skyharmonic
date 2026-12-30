"use strict"
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path")
const root=path.resolve(__dirname,"..")
const line=new Function(fs.readFileSync(path.join(root,"web/lineup.js"),"utf8")+";return SkyLineup")()
// Direct enumeration includes ties. A pair is required only when it occurs
// in every best permutation, including after each permitted deletion.
function enumerate(a,row=-1,col=-1){
  let high=-Infinity,best=[]
  const chosen=Array(a.length).fill(null)
  function go(i,total){
    if(i===row)return go(i+1,total)
    if(i===a.length){
      if(total>high){high=total;best=[]}
      if(total===high)best.push(chosen.slice())
      return
    }
    for(let j=0;j<a.length;j++)if(j!==col&&!chosen.includes(j)){
      chosen[i]=j;go(i+1,total+a[i][j]);chosen[i]=null
    }
  }
  go(0,0)
  return {high,best}
}
function check(a){
  const {mate,entries}=line.solve(a),n=a.length
  const {high,best}=enumerate(a)
  const total=m=>m.reduce((z,c,i)=>z+(c===null?0:a[i][c]),0)
  assert.equal(total(mate),high)
  const counts=Array(n).fill(0)
  for(let r=0;r<n;r++)for(let c=0;c<n;c++){
    const q=enumerate(a,r,c)
    for(const [i,col] of mate.entries())if(q.best.every(v=>v[i]===col))counts[i]++
  }
  for(const [i,e] of entries.entries()){
    assert.equal(e.col,mate[i])
    assert.equal(e.gap===0,best.some(v=>v[i]!==e.col))
    assert.equal(total(e.rival),high-e.gap)
    let cost=Infinity
    for(let c=0;c<n;c++)if(c!==e.col)cost=Math.min(cost,high-a[i][c]-enumerate(a,i,c).high)
    assert.equal(cost,e.gap)
    if(!e.gap){assert.equal(e.necessary,null);continue}
    assert.equal(e.necessary,counts[i])
    if(e.witness){
      const {row,sound,shifted}=e.witness
      assert.notEqual(row,i)
      assert.notEqual(sound,e.col)
      assert.notEqual(shifted[i],e.col)
      assert.equal(shifted[row],null)
      assert.equal(total(shifted),enumerate(a,row,sound).high)
    }else assert.equal(counts[i],(n-1)**2)
  }
}
function dataset(k){
  const rows=JSON.parse(fs.readFileSync(path.join(root,"results/specificity-"+k+".json"))).rows
  const keep=rows.flatMap((r,i)=>r.status==="graded"?[i]:[])
  return keep.map(i=>keep.map(j=>{
    const [a,b,c,d]=rows[i].columns[j]
    return [a-b,d-c,-b,d]
  }))
}
function reports(){
  const out={}
  for(const cohort of ["new","discovery"]){
    const m=dataset(cohort)
    out[cohort]=Array.from({length:4},(_,k)=>{
      const a=m.map(row=>row.map(r=>r[k]))
      const s=line.solve(a)
      return s.entries.map(t=>[t.col,t.gap,t.necessary])
    })
  }
  return out
}
if(process.argv[2]==="--scores"){
  console.log(JSON.stringify(reports()))
}else{
  for(const bad of [[],[[1]],[[1,2],[0,NaN]],[[2],[3]],[[3,0],[1,1e14]]])assert.throws(()=>line.solve(bad))
  for(let i=0;i<512;i++)check(Array.from({length:3},(_,j)=>Array.from({length:3},(_,k)=>i>>(3*j+k)&1)))
  let state=321
  const rand=m=>{state=(Math.imul(1664525,state)+1013904223)>>>0;return state%m}
  for(let t=0;t<60;t++){
    const n=t%4+2
    check(Array.from({length:n},()=>Array.from({length:n},()=>rand(19)-9)))
  }
  // A cycle can improve the full assignment even when no swap can.
  const a=[[0,2,-3],[-3,0,2],[2,-3,0]]
  assert.deepEqual(line.solve(a).mate,[1,2,0])
  const b=reports().new[1]
  assert.equal(b.filter(([j],i)=>i===j).length,1)
  assert.equal(b.filter(([j,_,z],i)=>j!==i&&z===289).length,4)
  console.log("PASS · all 512 binary triples, 60 signed tables, ties, counterexamples and every deletion")
}
