/* Read-only comparison on one already supported region. The solver gets
   only relative measurements. Simulated truth is read after both fits. */
const SkyAdjustment=(()=>{
  "use strict"
  const $=id=>document.getElementById(id)
  const put=(id,text)=>{$(id).textContent=text}
  const integer=n=>Math.round(n).toLocaleString("en-US")+" m"
  const seconds=x=>Math.abs(x).toFixed(2)+" s"
  const percent=x=>(x*100).toFixed(3)+"%"
  const iso=(t)=>new Date(Math.round(t*100)*10).toISOString()
  const sign=(v,unit)=>v===0?"0 "+unit:(v<0?"−":"+")+Math.abs(v)+" "+unit
  let active=null,stop=()=>{}
  const dialog=$("adjust")
  const trigger=$("refine-open")
  function reset(){
    active=null
    if(dialog.open)dialog.close()
    trigger.hidden=true
    $("adjust-phase").checked=true
    $("adjust-turn").disabled=$("adjust-turn").checked=false
    $("adjust-detail").open=false
    $("adjust-answer").setAttribute("aria-pressed","false")
    $("adjust-answer").hidden=$("adjust-truth").hidden=true
    put("adjust-answer","Check example")
    for(const k of ["adjust-source","adjust-status","adjust-day","adjust-caution","adjust-checks",
      "adjust-arc","adjust-sense","adjust-model","adjust-explain","adjust-truth"])put(k,"")
    for(const k of ["east","north","start","loss"])for(const prefix of ["fit-","grid-"])put(prefix+k,"")
    const chart=$("adjust-chart")
    chart.getContext("2d").clearRect(0,0,chart.width,chart.height)
    chart.setAttribute("aria-label","Proposed movement from the original estimate")
  }
  function prepare(view,p,clock,index,example){
    reset()
    if(!view.joined||view.single||view.result.reason||clock!==null||!view.fits.every(Boolean)||
       view.items.length<2||view.items.length>3||!view.items.every(item=>item.result.joint))return
    active={view,p,index,example,cache:new Map()}
    trigger.hidden=false
  }
  function draw(d){
    const chart=$("adjust-chart"),c=chart.getContext("2d"),w=chart.width,u=w/2
    const f=(u-58)/SkyMatch.step
    const dx=d.point.x-d.start.x,dy=d.point.y-d.start.y
    const x=u+dx*f,y=u-dy*f
    chart.setAttribute("aria-label","North up. Local fit from the original grid point. East "+
      sign(Math.round(dx),"m")+", north "+sign(Math.round(dy),"m")+".")
    c.fillStyle="#0a171f";c.fillRect(0,0,w,w)
    c.lineWidth=2
    const line=(a,b,g,h)=>{c.beginPath();c.moveTo(a,b);c.lineTo(g,h);c.stroke()}
    for(let k=-3;k<=3;k++){
      c.strokeStyle=k?"#253945":"#557484"
      line(u+100*k*f,46,u+100*k*f,w-46);line(46,u+100*k*f,w-46,u+100*k*f)
    }
    c.strokeStyle="#89a9bc";c.setLineDash([8,9])
    const side=SkyMatch.step*f
    c.strokeRect(u-side/2,u-side/2,side,side);c.setLineDash([])
    c.fillStyle="#c8d8e0";c.font="500 28px 'Public Sans', sans-serif"
    c.textAlign="center";c.fillText("N",u,33);c.fillText("E",w-21,u+10)
    c.textAlign="left";c.fillText("100 m",48+100*f,w-10)
    c.strokeStyle="#c8d8e0";c.lineWidth=3
    line(36,w-20,36+100*f,w-20);line(36,w-28,36,w-12);line(36+100*f,w-28,36+100*f,w-12)
    c.strokeStyle="#8bedd0";c.lineWidth=5;line(u,u,x,y)
    c.fillStyle="#0a171f";c.fillRect(u-16,u-16,32,32)
    c.strokeStyle="#ffca86";c.strokeRect(u-16,u-16,32,32)
    c.beginPath();c.arc(x,y,12,0,2*Math.PI);c.fillStyle="#8bedd0";c.fill()
    c.strokeStyle="#091820";c.lineWidth=4;c.stroke()
  }
  function render(){
    if(!active)return
    const {view,p,index,cache}=active
    const phase=$("adjust-phase").checked
    if(!cache.has(phase))cache.set(phase,SkyRefine.polish(view.items,view.fits,p,phase))
    const standard=cache.get(phase)
    const arc=$("adjust-turn")
    arc.disabled=!phase||!standard
    if(arc.disabled)arc.checked=false
    if(arc.checked&&!cache.has("smooth")){
      cache.set("smooth",SkyTurning.smoothFit(view.items,view.fits,standard))
    }
    const smooth=arc.checked&&cache.get("smooth")
    const d=smooth||standard
    const falsePair=!!view.slip||!!view.swap||view.missing||view.answer?.sources?.some(q=>q===null)
    put("adjust-source",(view.demo?"Simulation":"Local recording")+" · Region "+(index+1)+" of "+
      view.result.all.parts.length+" · "+view.items.length+" passes")
    put("adjust-caution",view.slip?"Clock fault. The two passes need different clock corrections. A shared estimate is wrong.":falsePair?(view.swap?"Swapped audio. The passes have no common recorder.":"A source is missing. This match is wrong."):
      "A closer pitch fit can still give the wrong place. The map keeps every original region and weight.")
    $("adjust-main").hidden=!d
    $("adjust-answer").hidden=!d||!view.demo||!!falsePair
    if(!d){
      put("adjust-status","Keep the grid estimate. These paths could not be checked at every sample.")
      $("adjust-truth").hidden=true;put("adjust-truth","")
      return
    }
    const spacing=d.distance<.5?"less than 1 m":integer(d.distance)
    const when=Math.abs(d.shift)<.005?"no visible time change":seconds(d.shift)+(d.shift<0?" earlier":" later")
    put("adjust-status",d.accepted?"The local fit moves "+spacing+" · "+when:"Keep the grid point. No improvement passed both checks.")
    const grid=iso(view.utc+d.start.offset),fit=iso(view.utc+d.point.offset)
    const same=grid.slice(0,10)===fit.slice(0,10)
    put("adjust-day",(same?grid.slice(0,10)+" · ":"")+"Metres from the search centre")
    for(const [key,point,time,loss] of [["grid",d.start,grid,d.measuredBefore],["fit",d.point,fit,d.measuredAfter]]){
      put(key+"-east",integer(point.x));put(key+"-north",integer(point.y))
      put(key+"-start",(same?"":time.slice(0,10)+" ")+time.slice(11,22))
      put(key+"-loss",percent(loss))
    }
    put("adjust-explain",(phase?"Phase used on "+d.used+" of "+view.items.length+" passes. ":"Original pitch only. ")+
      "Both errors use the original pitch samples. "+(d.edge?"The fit reached a search limit. ":"")+
      "Extra digits show small changes. Field accuracy is unknown.")
    if(smooth){
      const delta=Math.hypot(d.point.x-standard.point.x,d.point.y-standard.point.y)
      const diff=d.point.offset-standard.point.offset
      put("adjust-arc","Smoothing moved the local fit "+integer(delta)+" and "+seconds(diff)+
        ". Both pitch errors above use the curved paths. The original paths still pass.")
    }else put("adjust-arc",arc.checked?"Smoothing did not pass both checks. Showing the original local fit.":
      !phase?"Enable phase to compare smoother flight paths.":"")
    draw(d)
    const checks=$("adjust-checks")
    checks.replaceChildren()
    for(const [i,label] of ["−0.25 s","+0.25 s","−1 m/s","+1 m/s"].entries()){
      const node=document.createElement("div"),dt=document.createElement("dt"),dd=document.createElement("dd")
      dt.textContent=label
      dd.textContent=d.checks[i]===null?"Outside range":d.checks[i]?"Fits":"Fails"
      node.append(dt,dd);checks.append(node)
    }
    const speed=view.fits.map((f,j)=>"Path "+(f.id+1)+" on pass "+(j+1)+" uses "+d.speeds[j].toFixed(1)+" m/s")
    put("adjust-model",speed.join(". ")+". The dashed square outlines the starting grid cell. The search can cross this line.")
    put("adjust-sense",(100*d.clockResidual).toFixed(1)+"% of the local effect of shifting the start remains after allowing position and sound speed to change. "+
      "A small share means these changes are hard to tell apart. This is a local sensitivity measure.")
    const reveal=!$("adjust-answer").hidden&&$("adjust-answer").getAttribute("aria-pressed")==="true"
    $("adjust-truth").hidden=!reveal
    if(reveal){
      const truth=active.example
      const err=a=>integer(Math.hypot(a.x-truth.x,a.y-truth.y))+" and "+seconds(a.offset-truth.offset)
      put("adjust-truth","Known simulation errors. Grid "+err(d.start)+". Local fit "+err(standard.point)+"."+
        (smooth?" Smoothed "+err(d.point)+".":""))
    }else put("adjust-truth","")
  }
  trigger.onclick=()=>{
    if(!active||trigger.hidden||dialog.open)return
    stop();render();dialog.showModal();dialog.scrollTop=0
  }
  $("adjust-phase").onchange=$("adjust-turn").onchange=render
  $("adjust-answer").onclick=()=>{
    if(!active||$("adjust-answer").hidden)return
    const reveal=$("adjust-answer").getAttribute("aria-pressed")!=="true"
    $("adjust-answer").setAttribute("aria-pressed",String(reveal))
    put("adjust-answer",reveal?"Hide answer":"Check example");render()
  }
  $("adjust-close").onclick=()=>dialog.close()
  dialog.onclose=()=>{if(active&&!trigger.hidden&&!dialog.open)trigger.focus({preventScroll:true})}
  return {prepare,reset,init:fn=>{stop=fn}}
})()
