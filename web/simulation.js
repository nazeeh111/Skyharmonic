/* Deterministic teaching cases, independent of the primary playback seed.
   No file input, clock, network or geographic data. Only items can cross
   into the worker. Keep the site and answer key on the presentation side. */
const SkySimulation=(()=>{
  "use strict"
  const M=SkyMatch
  function generate(seed,kind="normal"){
    if(!Number.isInteger(seed)||seed<1||seed>999999||!["normal","drift","absent"].includes(kind))
      throw Error("Choose a scene number from 1 to 999999 and a listed condition.")
    let state=(seed^0x54b7912d)>>>0
    function draw(){
      state=(state+0x6d2b79f5)>>>0
      let x=state
      x=Math.imul(x^x>>>15,x|1)
      x^=x+Math.imul(x^x>>>7,x|61)
      return ((x^x>>>14)>>>0)/4294967296
    }
    const range=(a,b)=>a+(b-a)*draw()
    const x=range(-4000,4000),y=range(-4000,4000),offset=Math.floor(49*draw())-24
    const a=range(0,Math.PI*2),delta=range(65,115)*Math.PI/180
    const items=[],sources=[]
    function track(course,v,alt,x0,y0,t0){
      return Array.from({length:54},(_,i)=>{
        const t=i*4-92,d=v*(t-t0)
        return [t,x0+Math.cos(course)*d,y0+Math.sin(course)*d,alt]
      })
    }
    for(let i=0;i<2;i++){
      const course=a+i*delta,v=range(103,156),alt=range(920,1660),miss=range(550,1670)*(draw()<.5?-1:1)
      const height=Math.hypot(alt,miss),tone=range(185,285),c=range(336,344),beta=v/c
      const t0=range(18,25)+offset-height/c
      const source=track(course,v,alt,x-miss*Math.sin(course),y+miss*Math.cos(course),t0)
      const other=track(range(0,Math.PI*2),range(85,212),range(1800,5300),range(-3800,3800),range(-3800,3800),range(0,40))
      const samples=new Float32Array(M.rate*42),phase=range(-Math.PI,Math.PI)
      for(let j=0;j<samples.length;j++){
        const heard=j/M.rate,t=heard+offset-t0
        // u is emission time relative to the closest point on this path.
        const u=(t-Math.hypot(t*beta,height*Math.sqrt(1-beta*beta)/c))/(1-beta*beta)
        const r=Math.hypot(height,u*v)
        const drift=kind==="drift"?.012*Math.sin(.55*u+phase)/.55:0
        const phi=2*Math.PI*tone*(u+drift)
        samples[j]=.19*(height/r)*(.9+.1*Math.cos(.65*u))*(Math.sin(phi)+.24*Math.sin(2*phi+phase))+
          .022*Math.cos(2*Math.PI*145*heard)+.08*(draw()-.5)
      }
      const slot=Number(draw()<.5),omit=i===1&&kind==="absent"
      const tracks=omit?[other]:slot?[other,source]:[source,other]
      items.push({y:samples,tracks,utc:Date.UTC(2026,0,1,16,15)/1000+480*i})
      sources.push(omit?null:slot)
    }
    return {items,answer:{x,y,offset,sources}}
  }
  function check(result,answer){
    if(result.reason)return {answered:false}
    const k=Math.floor((answer.x+10000)/M.step)+M.G*Math.floor((answer.y+10000)/M.step)
    const {area,lo,hi,region}=result.all
    return {answered:true,area,span:hi-lo,spatial:!!region[k],temporal:answer.offset>=lo&&answer.offset<=hi,
      paired:M.supports(result,k,answer.offset)}
  }
  return {generate,check}
})()
