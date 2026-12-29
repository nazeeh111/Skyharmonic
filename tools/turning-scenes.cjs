// Independent, synthetic trajectories and audio. No archive or audio inputs.
"use strict"
const assert=require("node:assert/strict")
const fsHz=4096,tau=2*Math.PI
function stream(seed){
  let r=seed
  return ()=>{
    r^=r<<13;r^=r>>>17;r^=r<<5
    return (r>>>0)/4294967296
  }
}
// Horizontal speed is constant. Each course is defined at time zero
// relative to its own local fiducial event.
function kinematics(x,y,z,a,v,w,h){
  const u=Math.sin(a),q=Math.cos(a),r=v/w
  return t=>{
    const b=a+w*t,st=Math.sin(b),ct=Math.cos(b)
    return [x+r*(st-u),y+r*(q-ct),z+h*t,v*ct,v*st,h]
  }
}
function sample(arc,source,speed,time,check=false){
  const [x,y]=source
  function evalAt(t){
    const [a,b,h,u,v,w]=arc(t),dx=a-x,dy=b-y
    const d=Math.sqrt(dx*dx+dy*dy+h*h)
    return [t-time+d/speed,1+(dx*u+dy*v+h*w)/(d*speed),d]
  }
  let t=time-evalAt(time)[0]
  for(let i=0;i<7;i++){
    const [e,g]=evalAt(t)
    if(Math.abs(e)<1e-11)break
    t-=e/g
  }
  const [e,g,d]=evalAt(t)
  assert(Math.abs(e)<1e-9&&g>.5&&g<1.5&&t<time)
  if(check){
    let lo=time-200,hi=time
    for(let i=0;i<44;i++){
      const mid=(lo+hi)/2
      if(evalAt(mid)[0]<0)lo=mid
      else hi=mid
    }
    assert(Math.abs((lo+hi)/2-t)<1e-9)
  }
  return [t,d]
}
function generate(seed,key=false){
  assert(Number.isSafeInteger(seed)&&seed>0)
  const unit=stream(Math.imul(2654435761,seed))
  for(let i=0;i<20;i++)unit()
  const random=(a,b)=>a+unit()*(b-a)
  const sign=()=>unit()>.5?1:-1
  const angle=()=>random(0,tau)
  const turn=()=>sign()*random(.10,.48)*tau/360
  const x=random(-7500,7500),y=random(-7500,7500),offset=random(-27,27)
  const heading=angle(),apart=random(42,138)*tau/360
  const items=[],sources=[]
  for(let pass=0;pass<2;pass++){
    const a=heading+pass*apart,speed=random(94,160),z=random(1100,2200),cross=sign()*random(600,2000)
    const h=sign()*random(1,5),c=random(336,344),w=turn()
    const range=Math.hypot(z,cross)
    const arc=kinematics(x-cross*Math.sin(a),y+cross*Math.cos(a),z,a,speed,w,h)
    const rival=kinematics(random(-6400,6400),random(-6400,6400),z,angle(),random(94,160),turn(),h)
    const zero=offset+random(14,22)-range/c
    const dt=random(-.15,.15),dz=random(-25,25)
    const tracks=[[],[]]
    const bias=tracks.map(()=>[random(-20,20),random(-20,20)])
    for(let t=-112+random(0,2);t<=112;t+=random(3,7)){
      const height=z+h*(t-zero)+dz+random(-1,1)
      for(const [j,model] of [arc,rival].entries()){
        const [e,n]=model(t-zero)
        tracks[j].push([t+dt,e+bias[j][0]+random(-1,1),n+bias[j][1]+random(-1,1),height])
      }
    }
    const choice=Number(unit()<.5)
    if(choice)tracks.reverse()
    sources.push(choice)
    const data=new Float32Array(36*fsHz)
    const carrier=random(165,290),drift=sign()*.004/36,amp=random(.001,.003),freq=random(.28,.84)
    const phi=angle(),background=random(97,132)
    if(key){
      // Keep exactly the same random stream as synthesis, without reading
      // or rendering any audio while the scoring process derives its keys.
      for(let i=0;i<data.length;i++)unit()
      continue
    }
    const listener=[x,y]
    for(let i=0;i<data.length;i++){
      const elapsed=i/fsHz
      const [t,d]=sample(arc,listener,c,elapsed+offset-zero,i%fsHz===0)
      const phase=tau*carrier*(t+.5*drift*t*t-amp*Math.cos(freq*t+phi)/freq)
      const envelope=.225*range/d
      data[i]=envelope*(Math.sin(phase)+.18*Math.sin(2*phase+.35))+
        .017*Math.cos(tau*background*elapsed+phi)+.063*(unit()-.5)
    }
    items.push({tracks,y:data,utc:1800000000+600*pass})
  }
  if(key)return {x,y,offset,sources}
  const b=items[1]
  return {items,removed:{...b,tracks:[b.tracks[1-sources[1]]]}}
}
module.exports={generate,kinematics,sample}
