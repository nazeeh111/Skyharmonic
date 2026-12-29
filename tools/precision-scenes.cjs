// Fully synthetic benchmark. Identifiers are scene seeds only.
"use strict"
const assert=require("node:assert/strict")
const rate=4096
function generate(seed,stress=false,reveal=true){
  assert(Number.isSafeInteger(seed)&&seed>0)
  let r=seed*131+37
  function next(){
    r=(Math.imul(r,1664525)+1013904223)>>>0
    return r/4294967296
  }
  const range=(a,b)=>a+next()*(b-a)
  for(let j=0;j<10;j++)next()
  const x=range(-4900,4900),y=range(-4900,4900),offset=range(-28,28)
  const heading=range(0,2*Math.PI),delta=range(55,125)*Math.PI/180
  const items=[],sources=[]
  for(let j=0;j<2;j++){
    const course=heading+delta*j,v=range(96,158),c=range(336,344)
    const alt=range(950,1750),miss=range(600,1800)*(next()<.5?-1:1)
    const radius=Math.hypot(alt,miss),t0=offset+range(14,22)-radius/c
    const pitch=range(160,290),phase=range(-3,3),speed=range(.32,.75)
    const bx=range(-20,20),by=range(-20,20),bh=range(-25,25),bt=range(-.15,.15)
    const height=alt+(stress?bh:0)
    function trajectory(angle,d,e,when,velocity){
      return Array.from({length:53},(_,i)=>{
        const t=4*i-96
        return [t+(stress?bt:0),d+Math.cos(angle)*velocity*(t-when)+(stress?bx:0),
          e+Math.sin(angle)*velocity*(t-when)+(stress?by:0),height]
      })
    }
    const correct=trajectory(course,x-miss*Math.sin(course),y+miss*Math.cos(course),t0,v)
    const rival=trajectory(range(0,2*Math.PI),range(-4300,4300),range(-4300,4300),range(0,36),range(90,180))
    const choice=Number(next()>.5)
    sources.push(choice)
    const z=new Float32Array(rate*36)
    for(let k=0;k<z.length;k++){
      const t=k/rate+offset-t0
      // Direct bisection in time, independently of the grid predictor.
      let l=t-120,h=t
      for(let b=0;b<38;b++){
        const u=(l+h)/2
        if(u+Math.sqrt(radius*radius+v*v*u*u)/c<t)l=u
        else h=u
      }
      const u=(l+h)/2,dt=stress?.0025*Math.sin(speed*u+phase)/speed:0
      const angle=2*Math.PI*pitch*(u+dt)
      const roll=radius/Math.sqrt(radius*radius+v*v*u*u)
      z[k]=.20*roll*(Math.sin(angle)+.17*Math.sin(2*angle+.2))+
        .014*Math.cos(2*Math.PI*123*k/rate+phase)+.060*(next()-.5)
    }
    items.push({tracks:choice?[rival,correct]:[correct,rival],y:z,utc:j*480+1800000000})
  }
  if(reveal)return {items,truth:{x,y,offset,sources}}
  const b=items[1]
  return {items,removed:{...b,tracks:[b.tracks[1-sources[1]]]}}
}
module.exports={generate}
