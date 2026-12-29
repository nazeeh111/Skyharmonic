// Generated checks. The reference solves the emission equation by bisection.
"use strict"
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path")
const {M,L,observe}=require("../tools/limits.cjs")
const get=k=>fs.readFileSync(path.join(__dirname,"../web/"+k+".js"),"utf8")
const C=new Function("SkyMatch","SkyLimits",get("continuous")+";return SkyContinuous")(M,L)
let seed=47115
function draw(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
function one(x,y,t=0){return {x,y,t,h:0,r:0}}
function root(seg,receiver,c,at){
  const {x,y,t}=receiver
  function distance(s){return Math.hypot(seg.x-x+seg.u*s,seg.y-y+seg.v*s,seg.z+seg.w*s)}
  let a=0,b=seg.end-seg.t
  const value=s=>seg.t+s+distance(s)/c-(at+t)
  if(value(a)>1e-10||value(b)<-1e-10)return null
  for(let k=0;k<58;k++){
    const mid=(a+b)*.5
    if(value(mid)>0)b=mid;else a=mid
  }
  const u=b
  const radial=((seg.x-x+seg.u*u)*seg.u+(seg.y-y+seg.v*u)*seg.v+(seg.z+seg.w*u)*seg.w)/distance(u)
  return c/(c+radial)
}
function bounds(){
  const a=one(0,0),b=one(450,0),c=one(225,225*Math.sqrt(3))
  const e=C.radius([a,b,c])
  assert(e.inner>259.7&&e.outer<259.9)
  assert.equal(C.inspect([a,b,c],[a,b,c]).state,"apart")
  assert.equal(C.inspect([a,b],[a,b]).state,"bounded")
  assert.equal(C.inspect([a,b],[]).state,"open")
  assert.equal(C.inspect([],[]).state,"empty")
  for(const p of [one(0,0,4),one(500,0)])assert.equal(C.inspect([a,p],[a,p]).state,"open")
  assert.equal(C.inspect([a],[a,a]).state,"bounded")
  assert.equal(C.inspect([a,b,{...b,t:4.01}],[a,{...b,t:4.01}]).state,"apart")
  for(let k=0;k<500;k++){
    const x=16000*draw()-8000,y=16000*draw()-8000,r=2000*draw()+.2
    const theta=draw()*Math.PI
    const p=u=>one(x+Math.cos(u)*r,y+Math.sin(u)*r)
    const points=[p(theta),p(theta+Math.PI),p(theta+Math.PI*.7)]
    for(let j=0;j<17;j++){
      const a=draw()*6.28,b=draw()*r
      points.push(one(x+b*Math.cos(a),y+b*Math.sin(a)))
    }
    const b=C.radius(points)
    assert(b.inner<=r&&r<=b.outer)
    for(const point of points)assert(Math.hypot(point.x-b.x,point.y-b.y)<=b.outer)
    const boxes=points.map(a=>({...a,h:draw()*300}))
    const q=C.radius(boxes,true)
    for(const box of boxes)for(const dx of [-box.h,box.h])for(const dy of [-box.h,box.h])
      assert(Math.hypot(box.x+dx-q.x,box.y+dy-q.y)<=q.outer)
  }
  console.log("PASS · 500 enclosing-disc brackets and the 450 m equilateral obstruction")
}
function inclusion(){
  let used=0,checked=0
  for(let k=0;k<360;k++){
    const c=M.speeds[k%3],w=(draw()-.5)*54
    const o={x:draw()*8000-4000,y:draw()*8000-4000,t:draw()*56-28}
    const v=k===0?0:10+260*draw(),u=draw()*Math.PI*2
    const vx=v*Math.cos(u),vy=v*Math.sin(u)
    const h=draw()*2400+1800,t=o.t-22
    const track=[[t,o.x-vx*22+draw()*2000,o.y-vy*22+draw()*2000,h]]
    track.push([t+40,track[0][1]+40*vx,track[0][2]+40*vy,h+40*w])
    const seg=M.prepare(track)[0]
    const points=[]
    for(let i=0;i<76;i++){
      const ratio=root(seg,o,c,.375+i/4)
      if(ratio>.53&&ratio<1.54)points.push({i,hz:214*ratio})
    }
    if(points.length<24)continue
    used+=points.length
    const q=C.session({points,tracks:[track]})
    assert(C.fits(q,q.tracks[0],c,o,1))
    for(let j=0;j<9;j++){
      const b=10000*draw(),d=30*draw()
      const box={x:o.x+(j<8?(j&1?1:-1):2*draw()-1)*b,
        y:o.y+(j<8?(j&2?1:-1):2*draw()-1)*b,
        t:o.t+(j<8?(j&4?1:-1):2*draw()-1)*d,h:b,r:d}
      assert(C.permits(q,q.tracks[0],c,box,0))
      checked++
    }
  }
  assert(used>12000&&checked>1600)
  console.log("PASS ·",used,"independent travel-time roots in",checked,"space and clock boxes")
}
function boundary(){
  const p=one(0,0,.625)
  const track=[[-6,0,0,1033],[0,0,0,333],[9,0,0,933]]
  const readings=Array.from({length:25},(_,i)=>({i,hz:200*333/(333+(i?600/9:-700/6))}))
  const q=C.session({tracks:[track],points:readings})
  assert(C.fits(q,q.tracks[0],333,p,1))
  assert(C.permits(q,q.tracks[0],333,p,0))
  assert(C.fits(q,q.tracks[0],333,{...p,t:p.t+9e-9},1))
  assert(!C.fits(q,q.tracks[0],333,{...p,t:p.t+11e-9},1))
  const gap=C.session({tracks:[[...track.slice(0,2),[41,0,0,933]]],points:readings})
  assert(!C.permits(gap,gap.tracks[0],333,p,500))
  assert(!C.fits(gap,gap.tracks[0],333,p,500))
  for(const t of [-30,-.125,.125,30]){
    const samples=readings.map(({i})=>({i,hz:215}))
    const q=C.session({tracks:[[[t-.625,0,0,340],[t+5.375,0,0,340]]],points:samples})
    assert(C.fits(q,q.tracks[0],340,one(0,0,t),1))
    assert(!C.fits(q,q.tracks[0],340,one(0,0,t+.01),1))
    assert(C.permits(q,q.tracks[0],340,one(0,0,t),1))
  }
  console.log("PASS · disjoint support, endpoint preference and fractional clock")
}

async function search(){
  for(const [length,budget] of [[1,200],[3,200],[3,50]]){
    const passes=Array.from({length},(_,i)=>observe(M.examplePass(i)))
    let levels=0
    const start=Date.now()
    const r=await C.run({type:"continuous",passes,budget},undefined,(boxes,witnesses,out)=>{
      levels++
      for(const p of witnesses)assert(boxes.some(b=>Math.abs(p.x-b.x)<=b.h&&
        Math.abs(p.y-b.y)<=b.h&&Math.abs(p.t-b.t)<=b.r))
      assert.equal(out.depth+1,levels)
    })
    assert.equal(levels,r.depth+1)
    console.log("Checked",length,budget,Date.now()-start,JSON.stringify(r))
  }
  const pass=observe(M.examplePass(0))
  const late={...pass,tracks:pass.tracks.map(t=>t.map(([s,...v])=>[s+7200,...v]))}
  const nomatch=await C.run({type:"continuous",passes:[pass,late],budget:500})
  assert.equal(nomatch.state,"empty")
  await assert.rejects(C.run({type:"continuous",passes:[pass],budget:501}))
  await assert.rejects(C.run({type:"continuous",passes:[pass],budget:100},async(_,p)=>{
    if(p>0)throw Error("cancelled")
  }),/cancelled/)
}
async function main(){
  bounds();inclusion();boundary()
  if(process.argv.includes("--search"))await search()
}
main().catch(e=>{console.error(e);process.exitCode=1})
