// Research-only interpolation. It never changes the public map or a refusal.
"use strict"
const {M,R}=require("./refinement.cjs")

function smooth(points){
  if(points.length<2)return null
  const n=points.length,edges=[]
  for(let i=1;i<n;i++){
    const a=points[i-1],b=points[i],t=b[0]-a[0]
    if(!(t>0)||a.length!==4||b.length!==4||![...a,...b].every(Number.isFinite))return null
    edges.push(t>40?null:{dt:t,m:[1,2,3].map(k=>(b[k]-a[k])/t)})
  }
  function tangent(i){
    const l=edges[i-1],r=edges[i]
    if(!l||!r)return (l||r).m
    return l.m.map((v,j)=>(v*r.dt+r.m[j]*l.dt)/(l.dt+r.dt))
  }
  const dense=[points[0]]
  for(let i=0;i<n-1;i++){
    const e=edges[i],a=points[i],b=points[i+1]
    if(!e){dense.push(b);continue}
    const m=tangent(i),q=tangent(i+1),steps=Math.ceil(e.dt/.5)
    for(let s=1;s<=steps;s++){
      const t=s/steps,c=t*t*(3-2*t),f=t*(1-t)
      const p=s===steps?b:[a[0]+t*e.dt,...m.map((v,j)=>
        (1-c)*a[j+1]+c*b[j+1]+f*e.dt*((1-t)*v-t*q[j]))]
      const prev=dense.at(-1),dt=p[0]-prev[0]
      const speed=[1,2,3].map(k=>(p[k]-prev[k])/dt)
      if(!(dt>0&&dt<=.50000001)||!(p[3]>0)||!(Math.hypot(...speed)<320)||
        !(speed.reduce((z,u,k)=>z+u*e.m[k],0)>0))return null
      dense.push(p)
    }
  }
  return dense
}
function valid(items,fits,point,speeds){
  return items.every((item,i)=>{
    const path=item.trace.path,track=item.tracks[fits[i].id],c=speeds[i]
    const curve=new Float64Array(path.at(-1).i+1)
    if(!M.prediction(M.prepare(track),point.x,point.y,c,curve,4,30.375+point.offset))return false
    const a=[],b=[]
    for(const p of path){
      const ratio=M.soundAt(track,{...point,c},p.t)?.ratio
      if(!(ratio>1/1.93&&ratio<1/.07)||!(Math.abs(Math.log(ratio)-curve[p.i])<=1e-7))return false
      a.push(Math.log(p.hz/ratio));b.push(Math.log(p.hz)-curve[p.i])
    }
    return [a,b].every(errors=>{
      const mean=errors.reduce((s,z)=>s+z,0)/errors.length
      return Math.sqrt(errors.reduce((s,z)=>s+(z-mean)**2,0)/errors.length)<=item.result.limit+1e-10
    })
  })
}
function proposal(items,r){
  if(!r.phase||!r.base)return null
  const start=r.base.point
  const fits=items.map(item=>R.assignment(item,start))
  if(!fits.every((f,i)=>f&&f.id===r.paths[i]))return null
  const curves=items.map((item,i)=>{
    const tracks=item.tracks.slice(),id=fits[i].id
    tracks[id]=smooth(tracks[id])
    return {...item,tracks}
  })
  if(!curves.every((x,i)=>x.tracks[fits[i].id]))return null
  const d=R.polish(curves,fits,start,true)
  if(!d?.accepted||!valid(items,fits,d.point,d.speeds))return null
  return d.point
}
module.exports={smooth,valid,proposal}
