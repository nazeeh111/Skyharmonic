// Every comparison is computed in two ways for the original sound speed.
"use strict"
const fs=require("node:fs"),path=require("node:path"),assert=require("node:assert/strict")
const {T}=require("./geometry.cjs")
const A=new Function("SkyTwins",fs.readFileSync(path.resolve(__dirname,"../web/turn.js"))+";return SkyTurn")(T)
const data=A.scan()
assert.equal(data.rows.length,181)
for(const r of data.rows){
  assert(r.nominal>=r.flexible&&r.flexible>=0)
  const f=T.flights(r.turn)[2],v=T.compare(f)
  assert(Math.abs(v.gap-r.peak)<1e-9)
  assert(Math.abs(v.common-r.nominal)<1e-12)
  for(const p of T.positions)for(const c of [333,340,347]){
    const d=A.profile(f,p,c),v2=f.u**2+f.v**2
    for(let j=0;j<d.length;j+=17){
      const at=.375+j/4+p.offset
      let a=at-400,b=at
      const range=t=>Math.hypot(f.u*(t-24)-p.x,f.v*(t-24)-p.y,f.h)
      for(let k=0;k<58;k++){
        const m=(a+b)/2
        if(m+range(m)/c>=at)b=m
        else a=m
      }
      const velocity=(v2*(a-24)-f.u*p.x-f.v*p.y)/range(a)
      assert(Math.abs(d[j]-c/(c+velocity))<1e-10)
    }
  }
}
assert.equal(data.nominal.turn,97)
assert.equal(data.peak.turn,180)
assert.equal(data.nominal.nominal>data.peak.nominal,true)
const measured=data.rows.filter(r=>r.nominal>.05)
assert.deepEqual(measured.map(x=>x.turn),Array.from({length:92},(_,i)=>55+i))
for(const [j,c] of [333,340,347].entries()){
  const row=data.fixed[j]
  console.log(c,"m/s",row.turn+"°",row.relevant[j])
}
for(const label of ["flexible","nominal","peak"]){
 const r=data[label]
 console.log(label,r.turn,r.peak,r.nominal,r.flexible)
}
for(const v of [.01,.02,.05,.07]){
 const a=data.rows.filter(r=>r.flexible>v)
 console.log(v,a[0]?.turn,a.at(-1)?.turn,a.length)
}
console.log("PASS · 181 trial directions, two listeners and three speeds of sound")
