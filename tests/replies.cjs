"use strict"
const fs=require("node:fs"),path=require("node:path"),assert=require("node:assert/strict")
const {SkyLibrary:L,SkyMap:M}=require("../tools/engine.cjs")()
const read=file=>fs.readFileSync(path.resolve(__dirname,"..",file),"utf8")
const R=new Function(read("web/replies.js")+";return SkyReplies")()
const e=R.example()
const dataset=L.series([...e].reverse(),"sample","Demo",["ADS-B"])
const rows=dataset.summary.source.frames
const times=rows.map(([t])=>t),f=rows.map(([,v])=>new Map(v))
assert.deepEqual(times,e.map(q=>q.stats.utc))
assert.deepEqual(f.map(m=>m.size),[2,4,0,4,4])
const last=R.compare(f[3],f[4],times[4])
assert.deepEqual(last,{newer:1,repeated:1,older:1,added:1,missing:1,count:4,median:12})
const reverse=R.largestReversal(f[3],f[4])
assert.equal(reverse,3)
assert.equal(R.largestReversal(f[1],f[2]),null)
assert.equal(R.largestReversal(null,f[0]),null)
assert.equal(R.change(null,f[0],1),null)
assert.deepEqual([1,2,3,4,5].map(id=>R.change(f[3],f[4],id)),
  ["19 s newer","Repeated time","13 s older","Missing now","New to this reply"])
assert.equal(R.change(f[2],f[3],5),"Absent in both")
assert.equal(R.change(new Map([[1,1]]),new Map([[1,.9998]]),1),"<0.001 s older")
assert.equal(R.largestReversal(new Map([[1,40],[2,57]]),new Map([[1,36],[2,11]])),2)
const missing=R.compare(f[1],f[2],times[2])
assert.equal(missing.missing,4);assert.equal(missing.median,null)
assert.equal(R.compare(f[2],f[3],times[3]).added,4)
assert.equal(R.compare(null,f[0],times[0]).added,0)
assert.throws(()=>R.compare(f[1],new Map([[1,100]]),0))
for(const [i,t] of times.entries()){
  const q=R.locate(times,t)
  assert.deepEqual(q,{before:times[i-1]??null,current:i,after:times[i+1]??null})
  for(const track of dataset.flights){
    const got=M.atCursor(track,t,false,f[i])
    assert.equal(!!got,f[i].has(track.id))
    if(got){
      assert(got.exact)
      assert.equal(got.p[0],f[i].get(track.id))
      assert.equal(got.reportAge,t-f[i].get(track.id))
    }
  }
}
const late=dataset.flights.find(t=>t.call==="SIM303")
assert.equal(M.atCursor(late,times[4],false,f[4]).reportAge,39)
assert(M.atCursor(dataset.flights[0],times[2],false))
assert.equal(M.atCursor(dataset.flights[0],times[2],false,f[2]),null)
for(let d=-2;d<=82;d+=.125){
  const t=times[0]+d
  const q=R.locate(times,t)
  assert.equal(q.before,times.filter(v=>v<t).at(-1)??null)
  assert.equal(q.after,times.find(v=>v>t)??null)
  assert.equal(q.current,times.indexOf(t))
}
assert.deepEqual(R.locate([],0),{before:null,current:-1,after:null})
console.log("PASS · fractional cursor positions, the empty reply, older and repeated positions, arrivals and missing tracks")
