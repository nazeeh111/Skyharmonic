// Compare the continuous relaxation with the independent causal root
// of an emission equation, then exhaust every point of one example.
"use strict"
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path")
const {M,L,observe}=require("../tools/limits.cjs")
const source=fs.readFileSync(path.resolve(__dirname,"../web/envelope.js"),"utf8")
const B=new Function("SkyMatch","SkyLimits",source+";return SkyEnvelope")(M,L)
const H=61
let state=370485
function draw(){state=(Math.imul(1664525,state)+1013904223)>>>0;return state/4294967296}
function positions(){
  const n=694,lo=new Float64Array(n),hi=lo.slice()
  let verified=0
  for(let k=0;k<500;k++){
    const v=k<5?[0,80,180,313,332][k]:draw()*313,d=2*Math.PI*draw(),w=(draw()-.5)*v
    const planar=Math.sqrt(v*v-w*w),u=planar*Math.cos(d),s=planar*Math.sin(d)
    const a=10*draw()-15,x=20000*draw()-10000,y=20000*draw()-10000
    const h=Math.max(1,-40*w+1)+draw()*4200
    const c=333+7*(k%3)
    const t=[[a,x,y,h],[a+40,x+40*u,y+40*s,h+40*w]]
    const center={x:x+u*19+(draw()-.5)*1800,y:y+s*19+(draw()-.5)*1800}
    const seg=M.prepare(t)
    B.enclose(seg,center.x,center.y,c,lo,hi)
    for(let j=0;j<7;j++){
      const ex=j<4?(j%2?1:-1):2*draw()-1,ey=j<4?(j<2?1:-1):2*draw()-1
      const dx=x-center.x-ex*M.step/2,dy=y-center.y-ey*M.step/2
      const distance=t=>Math.hypot(dx+u*t,dy+s*t,h+w*t)
      for(let i=0;i<n;i+=11){
        const time=i/4-30+.375
        if(time<a+distance(0)/c||time>a+40+distance(40)/c)continue
        let left=0,right=40
        for(let it=0;it<55;it++){
          const m=(left+right)/2
          if(a+m+distance(m)/c>=time)right=m
          else left=m
        }
        const e=(left+right)/2,r=distance(e)
        const radial=((dx+u*e)*u+(dy+s*e)*s+(h+w*e)*w)/r
        const ratio=c/(c+radial)
        if(ratio>.5&&ratio<1.55){
          assert(lo[i]<=Math.log(ratio)&&Math.log(ratio)<=hi[i])
          verified++
        }
      }
    }
  }
  assert(verified>20000)
  const track=[[0,0,0,800],[3,50,80,900],[5,240,340,950],[65,450,1250,1080]]
  B.enclose(M.prepare(track),0,0,340,lo,hi)
  assert.equal(lo[250],Infinity)
  assert.equal(hi[250],-Infinity)
  const boundary=[[0,0,0,807.5],[2,0,0,807.5],[4,300,0,807.5]]
  B.enclose(M.prepare(boundary),0,0,340,lo,hi,0)
  assert(lo[136]<=0&&hi[136]>=0)
  console.log("PASS ·",verified,"independent arrival roots, corners, interiors, elevation, stillness, gaps and boundary")
}
function endpoints(){
  // Near the 10 ns arrival allowance the two propagation helpers can
  // intentionally select different segments. Keep both in the enclosure.
  const curve=new Float64Array(300),lo=curve.slice(),hi=curve.slice(),j=124
  for(const dt of [9e-9,11e-9]){
    const path=[[-.625-dt,0,0,433],[.375-dt,0,0,333],[2-dt,0,0,495.5]]
    const seg=M.prepare(path)
    M.prediction(seg,0,0,333,curve,4,.375)
    B.enclose(seg,0,0,333,lo,hi,0)
    assert((curve[j]>0)===(dt<1e-8))
    assert(lo[j]<=Math.log(333/433)&&hi[j]>=Math.log(333/233))
  }
  const fast=[[0,0,0,300],[10,0,0,3430]]
  const value=M.soundAt(fast,{x:0,y:0,c:333,offset:0,hz:1},1.375)
  assert(value&&value.ratio>.50&&value.ratio<1/1.93)
  M.prediction(M.prepare(fast),0,0,333,curve,4,.375)
  B.enclose(M.prepare(fast),0,0,333,lo,hi,0)
  assert(Number.isNaN(curve[j])&&lo[j]<=Math.log(value.ratio)&&hi[j]>=Math.log(value.ratio))
  // The square root of an almost sonic squared speed can round up to c.
  // The segment predicate must agree with the predictor even here.
  const edge=M.prepare([[0,1000,0,300],[16,1016,16*Math.sqrt(333**2-1),300]])
  assert(edge[0].speed<333**2&&Math.sqrt(edge[0].speed)===333)
  M.prediction(edge,0,0,333,curve,4,.375)
  assert(curve.some(Number.isFinite))
  assert(B.enclose(edge,0,0,333,lo,hi,0))
  for(let k=0;k<curve.length;k++)if(Number.isFinite(curve[k])&&curve[k]>Math.log(.5)&&curve[k]<Math.log(1.55))
    assert(lo[k]<=curve[k]&&curve[k]<=hi[k])
  console.log("PASS · earlier segment precedence and wider outer speed guard")
}
function geometry(){
  for(let j=0;j<250;j++){
    const points=Array.from(new Set(Array.from({length:j},()=>Math.floor(36864*draw()))))
    const pos=points.map(i=>M.point(Math.floor(i/9),i%9))
    let max=0
    for(const p of pos)for(const q of pos)max=Math.max(max,(p.x-q.x)**2+(p.y-q.y)**2)
    assert(Math.abs(B.diameter(points).distance-Math.sqrt(max))<1e-7)
  }
  const fresh=()=>({samples:new Uint16Array(64*64*61*9).fill(L.INF),outer:new Uint16Array(64*64*61).fill(L.INF)})
  const x=fresh(),y=fresh()
  x.outer[0]=y.outer[0]=0
  x.samples[0]=y.samples[61]=11
  const joined=B.profile(B.combine([x,y]))
  const a=B.summary(joined,50)
  assert.equal(a.count,0)
  assert.equal(a.uncertain,1)
  assert.equal(B.critical(joined,"clock"),null)
  assert.equal(B.critical(joined,"place"),null)
  y.samples[0]=21
  const b=B.summary(B.profile(B.combine([x,y])),21)
  assert.equal(b.extra,1);assert.equal(b.count,1);assert.equal(b.original,0)
  console.log("PASS · 250 diameters vs brute force, no cross-position mixing")
}
async function exhaustive(){
  const pass=observe(M.examplePass(1))
  const start=performance.now()
  const result=await B.run({type:"envelope",passes:[pass]})
  const profile=B.profile(result)
  const s=B.summary(profile,500)
  console.log("Fine example",s.original,s.witnessed,s.possible,"pairs at 5%, ms",Math.round(performance.now()-start))
  let compared=0
  for(let a=0;a<9;a++){
    const dx=(a%3-1)*M.step/3,dy=(Math.floor(a/3)-1)*M.step/3
    const tracks=pass.tracks.map(t=>t.map(([s,x,y,z])=>[s,x-dx,y-dy,z]))
    const {grid}=await L.run({type:"limits",passes:[{...pass,tracks}]})
    for(let j=0;j<grid.length;j++){
      const k=Math.floor(j/61)
      assert.equal(grid[j],result.samples[(k*9+a)*61+j%61])
      compared++
    }
    console.log("Matched probe",a+1)
  }
  for(let v=0;v<=500;v++){
    const row=B.summary(profile,v)
    assert(row.possible>=row.witnessed&&row.witnessed>=row.original)
    assert(row.count>=row.witnessed)
    for(const p of [...row.ends,...B.clockEnds(profile,row)])assert(L.witness(pass,p).cost<=v)
  }
  console.log("PASS ·",compared,"direct point and second comparisons plus all 501 settings")
}
module.exports={B}
if(require.main===module){
  positions();endpoints();geometry()
  if(process.argv.includes("--full"))exhaustive().catch(e=>{console.error(e);process.exitCode=1})
}
