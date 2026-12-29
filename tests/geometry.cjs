// Independent travel-time solutions in Cartesian coordinates. Every
// example here is generated and has no geographic or file input.
"use strict"
const fs=require("node:fs"),path=require("node:path"),assert=require("node:assert/strict")
const {M,L,observe}=require("../tools/limits.cjs")
const T=new Function("SkyMatch",fs.readFileSync(path.resolve(__dirname,"../web/twins.js"))+";return SkyTwins")(M)
const Phase=new Function("SkyMatch",fs.readFileSync(path.resolve(__dirname,"../web/phase.js"))+";return SkyPhase")(M)
function direct(f,p,t){
  const receive=t+p.offset
  let a=receive-500,b=receive
  const xyz=s=>[f.u*(s-24)-p.x,f.v*(s-24)-p.y,f.h]
  const range=s=>Math.hypot(...xyz(s))
  for(let i=0;i<64;i++){
    const s=(a+b)/2
    if(s+range(s)/340>receive)b=s
    else a=s
  }
  const emission=(a+b)/2,r=range(emission),v=xyz(emission)
  const radial=(f.u*v[0]+f.v*v[1])/r
  const hz=f.hz*340/(340+radial)
  assert(Math.abs(emission+r/340-receive)<1e-10)
  return {emission,hz,range:r}
}
function continuous(){
  assert.equal(T.separation,2812.5*Math.SQRT2)
  assert.equal(T.positions[1].offset-T.positions[0].offset,36)
  assert(T.separation>3977&&T.separation<3978)
  assert.throws(()=>T.flights(-1))
  assert.throws(()=>T.flights(12.7))
  assert.throws(()=>T.flights(181))
  let worst=0,checks=0
  for(let angle=0;angle<=180;angle++){
    const flights=T.flights(angle)
    for(const [j,f] of flights.entries()){
      const result=T.compare(f)
      const equal=j<2||angle===0
      assert.equal(result.points.length,222)
      assert.equal(result.gap<1e-8,equal)
      assert.equal(result.common<1e-10,equal)
      assert(result.required+1e-11>=result.common)
      for(const p of T.positions){
        const calc=T.motion(f,p)
        for(const t of [0,.375,4.125,13,22.5,26.25,35.25,48.25,55.625,56]){
          const x=calc(t),y=direct(f,p,t)
          worst=Math.max(worst,Math.abs(x.hz-y.hz))
          assert(Math.abs(x.emission-y.emission)<1e-9&&Math.abs(x.range-y.range)<1e-8)
          checks++
        }
      }
    }
  }
  assert(worst<1e-9)
  const turned=T.compare(T.flights(90)[2])
  console.log("Turn 90°",turned.gap.toFixed(4),"Hz maximum, B needs ±"+(100*turned.required).toFixed(5)+"%, shared ±"+(100*turned.common).toFixed(5)+"%")
  console.log("181 directions,",checks,"independent travel-time roots, maximum discrepancy",worst,"Hz")
  let pairs=0,peak=0
  for(const f of T.flights(0)){
    const [a,b]=T.positions.map(p=>T.signal(f,p))
    assert.equal(a.length,56*M.rate)
    for(let k=0;k<a.length;k++){
      pairs++;peak=Math.max(peak,Math.abs(a[k]-b[k]))
    }
  }
  assert(peak<5e-8)
  console.log(pairs,"separately generated pressure pairs, maximum absolute difference",peak)
}
async function measured(){
  for(const angle of [0,90]){
    const items=T.items(angle)
    M.validateSession(items)
    const passes=items.map(observe)
    assert(passes.every(Boolean))
    const refined=passes.map((pass,i)=>{
      const v=Phase.refine(items[i].y,pass.points)
      console.log("Isolated points",v.clean,"of",v.points.length)
      assert(v.usable)
      assert.deepEqual(v.points.map(p=>p.i),pass.points.map(p=>p.i))
      return {...pass,points:v.points}
    })
    for(const group of [passes,refined]){
    const data=L.profile((await L.run({type:"limits",passes:group})).grid)
    const costs=T.positions.map(p=>{
      const actual=Math.max(...group.map(q=>L.witness(q,p)?.cost??L.INF))
      const k=Math.floor((p.x+10000)/M.step)+64*Math.floor((p.y+10000)/M.step)
      assert.deepEqual(M.point(k,4),{x:p.x,y:p.y})
      assert.equal(data.grid[k*61+30+p.offset],actual>L.MAX?L.INF:actual)
      return actual
    })
    console.log(group===passes?"Legacy":"Phase",angle,"A and B",costs)
    // Preserve the failed 1% check as a regression case. Both exact
    // answers were lost by the unmodified frequency ridge on the tie.
    if(group===passes)assert.deepEqual(costs,angle===0?[337,337]:[463,1308])
    else assert(costs[0]<=100)
    if(angle===0)assert.equal(costs[0],costs[1])
    else assert(costs[1]>500)
    const observations=[]
    for(const value of [data.minimum,25,50,100,200,500]){
      const s=L.summary(data,value)
      observations.push([value,s.count,s.cells.length,s.seconds.length,Math.floor(s.distance),s.span])
    }
    console.log("Extracted",angle,"degrees, costs",costs,"and levels",JSON.stringify(observations))
    }
  }
}
module.exports={direct,T,Phase}
if(require.main===module){
  assert(process.argv.length===2||process.argv.length===3&&process.argv[2]==="--measured")
  continuous()
  if(process.argv[2])measured().catch(e=>{console.error(e);process.exitCode=1})
}
