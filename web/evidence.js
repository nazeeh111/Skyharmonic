/* Read-only reductions of the existing posterior. In particular the
   displacement chart does not multiply separate space and clock marginals. */
const SkyEvidence=(()=>{
  "use strict"
  const M=SkyMatch,G=M.G,H=61
  function section(result){
    const east=new Float64Array(G*H),north=new Float64Array(G*H)
    let mass=0,sx=0,sy=0,st=0,xt=0,yt=0,tt=0,xx=0,yy=0,valid=0
    const joint=result.joint
    if(!joint)return null
    for(let i=0;i<joint.length;i++){
      const w=joint[i]
      if(!w)continue
      const t=i%H,row=(i-t)/H,cell=Math.floor(row/M.probes)
      const x=cell%G,y=Math.floor(cell/G)
      east[x*H+t]+=w;north[y*H+t]+=w
      const p=M.point(cell,row%M.probes)
      mass+=w;sx+=w*p.x;sy+=w*p.y;st+=w*t
      xt+=w*p.x*t;yt+=w*p.y*t;tt+=w*t*t;xx+=w*p.x*p.x;yy+=w*p.y*p.y
      valid++
    }
    if(!valid)return null
    const covX=xt-sx*st/mass,covY=yt-sy*st/mass,v=Math.max(0,tt-st*st/mass)
    const describe=(bins,cov,variance)=>{
      const slope=v>1e-6*mass?cov/v:0
      const rho=v>1e-6*mass&&variance>1e-6*mass?Math.min(1,Math.abs(cov)/Math.sqrt(variance*v)):0
      return {bins,slope,rho}
    }
    const axes=[describe(east,covX,xx-sx*sx/mass),describe(north,covY,yy-sy*sy/mass)]
    return {axes,preferred:Number(Math.abs(covY)>Math.abs(covX)),clockSpread:Math.sqrt(v/mass)}
  }
  function description(section,axis){
    const {rho,slope}=section.axes[axis]
    if(section.clockSpread<1)return "Too few supported seconds to describe a trend."
    if(rho<.7||Math.abs(slope)<10)return "The supported positions do not follow one clear trend on this axis."
    const direction=(axis?["south","north"]:["west","east"])[Number(slope>0)]
    return "Each later second shifts the model average about "+Math.round(Math.abs(slope))+" m "+direction+"."
  }
  function column(section,axis,offset){
    const a=section.axes[axis].bins
    let total=0,first=G,last=-1,count=0
    for(let k=0;k<G;k++){
      const v=a[k*H+offset+30]
      total+=v
      if(v){first=Math.min(first,k);last=k;count++}
    }
    return {total,first,last,count}
  }
  // Each re-fit removes the whole observation. Never change or replace a
  // failed combined result. Hold the session's original clock fixed.
  function influence(items){
    if(items.length<2)return []
    return items.map((item,i)=>{
      const keep=items.filter((_,j)=>i!==j).map(x=>x.result)
      const other=keep.length===1?keep[0]:M.combine(keep)
      if(!other.all)return {missing:i,conflict:true}
      const {area,lo,hi}=other.all
      return {missing:i,area,lo,hi}
    })
  }
  // Position at the receiver's clock, distinct from the emission point.
  // Brackets are mandatory even for the optional diagram.
  function atReception(track,fit,t){
    const target=t+fit.offset
    for(let i=1;i<track.length;i++){
      const a=track[i-1],b=track[i]
      if(target<a[0]||target>b[0])continue
      const dt=b[0]-a[0]
      if(!(dt>0&&dt<=40))return null
      const f=(target-a[0])/dt
      return {x:a[1]+f*(b[1]-a[1]),y:a[2]+f*(b[2]-a[2]),u:b[1]-a[1],v:b[2]-a[2]}
    }
    return null
  }
  return {section,description,column,influence,atReception}
})()
