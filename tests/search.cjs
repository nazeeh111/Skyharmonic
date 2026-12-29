"use strict"
// Exercise the optimized search against the complete earlier scan.
const {SkyLibrary}=require("../tools/engine.cjs")()
const assert=require("node:assert/strict")
const {reference}=require("../tools/benchmark.cjs")
const rows=new Map()
let rng=17
function choose(t){
  rng=(1664525*rng+1013904223)>>>0
  return t[rng%t.length]
}
const prefixes=["GA","AB","N-","A3","🇬🇧","ÉE","A","A0","AA","X\0","\0\0","xx",""]
for(let i=0;i<1704;i++){
  const f={id:i*7,call:choose(prefixes)+(i%50),hex:"AB"+String(165450+i),
    reg:choose(prefixes)+(i%67),model:choose(["A321","A350","A359","AB9","B739","ÉE5",""]),n:i%11+1}
  if(i%4===0)f.reg=f.call
  rows.set(f.id,f)
}
for(const n of [0,37,511,512,1704]){
  const table=new Map([...rows].slice(0,n))
  const fast=SkyLibrary.createSearch(table)
  for(const q of ["","B","b","AB","AB7","AB10","A3","AB165462","\0","NO MATCH","A0","éE",...prefixes,
       ...Array.from(table.values()).slice(20,119).map(r=>r.call)]){
    const actual=fast(q)
    assert.deepEqual(actual,reference(table,q))
    assert(new Set(actual.map(r=>r.id)).size===actual.length)
    assert(actual.length<=40)
    actual.splice(0,2)
    assert.deepEqual(fast(q),reference(table,q))
  }
}
console.log("PASS · indexed and scanned searches agree for ties, Unicode, duplicate prefixes, empty and small sets")
;(async()=>{
  // Queries during preparation, cancellation, idle restart and ties.
  for(const table of [rows,new Map([...rows].reverse())]){
    const find=SkyLibrary.createSearch(table)
    const input=q=>assert.deepEqual(find(q),reference(table,q))
    let calls=0
    await find.prepare(()=>{calls++;input("A3");return false})
    assert.equal(calls,1)
    await find.prepare(()=>{calls++;input("AB16");return true})
    const prior=calls
    assert(prior>1)
    await find.prepare(()=>{calls++;return true})
    assert.equal(prior,calls)
    for(const q of ["A","AB","AB165471","A3","B","A35","zz",...prefixes])input(q)
  }
  const tied=new Map()
  for(let id=0;id<1200;id++){
    tied.set(id,{id,hex:id===1199?"F81":"ABC",call:id===1198?"F81":"F812",
      reg:"F81",model:"F",n:id>=1198?1:50})
  }
  const find=SkyLibrary.createSearch(tied)
  assert.deepEqual(find("F81"),reference(tied,"F81"))
  assert.deepEqual(find("F81").slice(0,2).map(q=>q.id),[1198,1199])
  console.log("PASS · exact priority past the first 40, cancelled warm-up, ID fallback and concurrent query")
})().catch(e=>{console.error(e);process.exitCode=1})
