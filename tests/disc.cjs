// Independently enumerate support sets on small integer instances.
"use strict"
const fs=require("node:fs"),path=require("node:path"),assert=require("node:assert/strict")
const R=new Function(fs.readFileSync(path.join(__dirname,"../web/disc.js"),"utf8")+";return SkyDisc")()
const sq=(x,y)=>x*x+y*y
function enumerate(P){
  let best=Infinity
  function tryAt(x,y){
    const radius=Math.max(...P.map(([a,b])=>sq(x-a,y-b)))
    best=Math.min(best,radius)
  }
  // Minimizing the maximum over every candidate centre is independent
  // of how the actual solver verifies a support.
  for(const [x,y] of P)tryAt(x,y)
  for(let i=1;i<P.length;i++)for(let j=0;j<i;j++){
    const [a,b]=P[i],[c,d]=P[j]
    tryAt((a+c)/2,(b+d)/2)
    for(let k=0;k<j;k++){
      const [e,f]=P[k],t=2*(a*(d-f)+c*(f-b)+e*(b-d))
      if(!t)continue
      const u=sq(a,b),v=sq(c,d),w=sq(e,f)
      tryAt((u*(d-f)+v*(f-b)+w*(b-d))/t,(u*(e-c)+v*(a-e)+w*(c-a))/t)
    }
  }
  return best
}
const step=R.unit
let state=83251
function draw(n){state=(1664525*state+1013904223)>>>0;return Math.floor(state/4294967296*n)}
function test(){
  const a=[[153,101],[81,149],[81,53]]
  const b=R.solve(a)
  assert.equal(R.metres(b),52*step)
  assert(R.wide(b)&&R.diameter(a)===96**2&&96*step<500&&b.points.length===3)
  const c=a.concat([[49,101]])
  assert.equal(R.solve(c).points.length,2)
  const d=a.concat([[50,102]])
  assert(R.diameter(d)*step**2>500**2&&R.solve(d).points.length===3)
  assert.throws(()=>R.verify(a,{...b,x:b.x+1n}))
  assert.throws(()=>R.verify(a,{...b,sq:b.sq-1n}))
  assert.throws(()=>R.verify(a,{...b,points:[[0,0],...b.points.slice(1)]}))
  assert.throws(()=>R.verify([...a,[300,300]],b))
  assert.throws(()=>R.verify(a.slice(1),b))
  assert.equal(R.solve([]),null)
  assert.equal(R.solve([[5,5]]).sq,0n)
  const corner=R.solve(R.cloud([2048,2048,2048],2048))
  assert.equal(R.metres(corner),Math.sqrt(2)*10000)
  const middle=[[0,1],[22,1],[35,1]]
  // Set identity needs a separate check, since this certificate can
  // certify both inputs despite deletion of an interior point.
  assert(R.verify([middle[0],middle[2]],R.solve(middle)))
  const {stamp}=require("../tools/radius.cjs")
  const points=middle.flatMap(p=>[...p,10])
  assert.notEqual(stamp([],points),stamp([],points.slice(0,3).concat(points.slice(6))))
  assert.notEqual(stamp([],points),stamp([],points.slice(0,-1).concat([11])))
  const data={depth:1,state:"open",boxes:[1024,1024,1024],points:[],witnesses:0,retained:1}
  assert.equal(R.check(data).state,"open")
  assert.throws(()=>R.check({...data,state:"bounded"}))
  for(let iteration=0;iteration<900;iteration++){
    const scale=iteration%3===0?7:4097
    const all=Array.from({length:1+draw(14)},()=>[draw(scale),draw(scale)])
    const unique=R.cloud(all.flatMap(p=>[...p,100]))
    const q=R.solve(unique)
    assert(R.verify(all,q))
    const best=enumerate(unique)
    assert(Math.abs(Number(q.sq)/Number(q.den**2n)-best)<1e-7)
    let diameter=0
    for(const [x,y] of all)for(const [u,v] of all)diameter=Math.max(diameter,sq(x-u,y-v))
    assert.equal(diameter,R.diameter(unique))
    assert.equal(R.solve(unique.reverse()).points.length,q.points.length)
  }
  for(let i=0;i<18;i++){
    const full=R.cloud(Array.from({length:6000},()=>[draw(4097),draw(4097),0]).flat())
    assert(R.verify(full,R.solve(full)))
  }
  console.log("PASS · exact disc certificates, 900 exhaustive comparisons, 18 large clouds, missing points and antipodes")
}
if(require.main===module)test()
module.exports={R}
