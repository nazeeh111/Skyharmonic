/* An inspectable witness is one tested triple. Spatial and temporal
   projections alone never license recombining unrelated triples. */
const SkyTimeView=(()=>{
  "use strict"
  const saved=/* synthetic precision */{}
  const $=id=>document.getElementById(id)
  const text=(id,s)=>{$(id).textContent=s}
  const fmt=v=>v.toLocaleString("en-US")
  const signed=(v,n)=>Math.abs(v)<.5*10**(-n)?(0).toFixed(n):(v<0?"−":"+")+Math.abs(v).toFixed(n)
  const palette={ink:"#091720",base:"#33515d",mint:"#91f7d5",blue:"#78baff",amber:"#ffc17f",line:"#94acbd",white:"#ecf6ff"}
  const {ink,base,mint,blue,amber,line,white}=palette
  let grid=null,clips=null,playing=null,stop,listen
  function button(id,v){$(id).setAttribute("aria-pressed",String(v))}
  function drawPath(c,points,colour,width=1,dash=[]){
    c.strokeStyle=colour;c.lineWidth=width
    c.setLineDash(dash)
    c.beginPath()
    for(const [i,p] of points.entries())i?c.lineTo(...p):c.moveTo(...p)
    c.stroke();c.setLineDash([])
  }
  function dot(c,x,y,r,colour){
    c.fillStyle=colour;c.beginPath();c.arc(x,y,r,0,Math.PI*2);c.fill()
  }
  function label(c,s,x,y,align="center",size=22,colour=line){
    c.save()
    c.textAlign=align;c.textBaseline="middle"
    c.font="560 "+size+"px 'Public Sans', sans-serif"
    c.lineWidth=7;c.strokeStyle=ink;c.strokeText(s,x,y);c.fillStyle=colour;c.fillText(s,x,y)
    c.restore()
  }
  function reset(){
    grid=null
    $("fit-view").hidden=true
    $("fit-proof").hidden=true
    $("fit-boundary").setAttribute("aria-expanded","false")
    text("fit-boundary","Show covering circles")
    for(const id of ["fit-proof-state","fit-proof-values","fit-proof-source"])text(id,"")
    for(const id of ["fit-where","fit-when"]){
      const v=$(id)
      v.width=v.width;v.removeAttribute("aria-label")
      v.getContext("2d").clearRect(0,0,v.width,v.height)
    }
    $("fit-select").removeAttribute("aria-valuetext")
    $("fit-select").value="0";$("fit-select").max="0"
    for(const id of ["fit-point","fit-location","fit-clock","fit-metrics","fit-index"])text(id,"")
  }
  function clear(){
    reset()
    if(playing!==null)stop()
    clips=null;playing=null
    $("precision-view").hidden=true
    $("resolve-detail").append($("fit-view"))
    $("precision-info").open=false
    for(const id of ["precision-title","precision-text","precision-small"])text(id,"")
  }
  // Project the last complete spatial cover. Duplicate squares can
  // arise from different offsets. Paint each once, without density shading.
  function layout(data){
    const half=10000/2**data.depth,time=30/2**data.depth
    const cells=new Map(),intervals=new Set(),times=new Set()
    let x0=Infinity,x1=-Infinity,y0=Infinity,y1=-Infinity,t0=Infinity,t1=-Infinity
    for(let i=0;i<data.retained;i++){
      const p=SkyCover.unpack(data.boxes,i)
      cells.set(4096*data.boxes[3*i]+data.boxes[3*i+1],p)
      x0=Math.min(x0,p.x-half);x1=Math.max(x1,p.x+half)
      y0=Math.min(y0,p.y-half);y1=Math.max(y1,p.y+half)
      t0=Math.min(t0,p.t-time);t1=Math.max(t1,p.t+time)
      intervals.add(p.t)
    }
    const fits=[]
    for(let j=0;j<data.witnesses;j++){
      const p=SkyCover.unpack(data.points,j)
      fits.push(p);times.add(p.t)
    }
    return {cells,intervals,times,fits,half,time,x:(x0+x1)/2,y:(y0+y1)/2,
      size:Math.max(680,1.24*Math.max(x1-x0,y1-y0)),t0,t1}
  }
  function spatial(highlight){
    const {cells,fits,half}=grid
    let {x,y,size}=grid
    const rings=$("fit-proof").hidden?null:grid.circles
    const metres=k=>k*SkyDisc.unit-10000
    const centre=d=>[metres(Number(d.x)/Number(d.den)),metres(Number(d.y)/Number(d.den))]
    if(rings){
      const focus=centre(rings.outer)
      x=focus[0];y=focus[1]
      size=Math.max(240,2.46*SkyDisc.metres(rings.outer))
    }
    const c=$("fit-where").getContext("2d"),scale=720/size
    const xx=t=>360+(t-x)*scale,yy=t=>360-(t-y)*scale
    c.fillStyle=ink;c.fillRect(0,0,720,720)
    const step=([50,100,200,250,500,1000,2000,5000,10000].find(v=>v*scale>=100)||10000)
    for(let i=Math.ceil((x-size/2)/step);i*step<x+size/2;i++){
      const u=xx(i*step)
      drawPath(c,[[u,0],[u,720]],"#203744",1.5)
    }
    for(let i=Math.ceil((y-size/2)/step);i*step<y+size/2;i++){
      const u=yy(i*step)
      drawPath(c,[[0,u],[720,u]],"#203744",1.5)
    }
    c.fillStyle="#3d515a"
    const side=2*half*scale
    for(const p of cells.values()){
      c.fillRect(xx(p.x-half),yy(p.y+half),side+.35,side+.35)
    }
    // Use the same unit scale on both axes. A focus ring is a visual
    // locator only and never a confidence region.
    for(const p of fits)dot(c,xx(p.x),yy(p.y),fits.length>1200?2.55:4.25,blue)
    if(highlight){
      const u=xx(highlight.x),v=yy(highlight.y)
      const key=new Set()
      for(let i=0;i<grid.data.retained;i++){
        const p=SkyCover.unpack(grid.data.boxes,i)
        if(Math.abs(p.t-highlight.t)<=grid.time)key.add(p.x+"/"+p.y)
      }
      c.strokeStyle=mint;c.lineWidth=Math.min(2.1,side*.29)
      for(const p of cells.values())if(key.has(p.x+"/"+p.y)){
        c.strokeRect(xx(p.x-half),yy(p.y+half),side,side)
      }
      dot(c,u,v,17,ink);dot(c,u,v,13,white);dot(c,u,v,8,ink);dot(c,u,v,4,white)
      const sweep=Math.min(45,scale*size*.10)
      for(const [a,b] of [[0,1],[1,0],[0,-1],[-1,0]])
        drawPath(c,[[u+a*21,v+b*21],[u+a*sweep,v+b*sweep]],white,2.4)
    }
    if(rings){
      for(const [a,colour] of [[rings.outer,amber],[rings.inner,blue]]){
        if(!a)continue
        const [u,v]=centre(a)
        c.save()
        c.setLineDash(colour===amber?[10,7]:[])
        c.beginPath();c.strokeStyle=colour;c.lineWidth=3
        c.arc(xx(u),yy(v),SkyDisc.metres(a)*scale,0,Math.PI*2);c.stroke()
        c.restore()
        for(const [mx,my] of a.points){
          c.lineWidth=3;c.strokeStyle=colour
          c.strokeRect(xx(metres(mx))-7,yy(metres(my))-7,14,14)
        }
      }
    }
    label(c,"N ↑",681,36,"right",26,white)
    const bar=step*scale
    drawPath(c,[[28,677],[28,687],[28+bar,687],[28+bar,677]],white,3)
    label(c,step<1000?step+" m":step/1000+" km",28,653,"left",23,white)
    label(c,"Position",26,36,"left",24,white)
  }
  function timeline(highlight){
    const c=$("fit-when").getContext("2d")
    const {intervals,times,t0,t1,time}=grid
    const x=t=>32+656*(t-t0)/(t1-t0)
    c.fillStyle=ink;c.fillRect(0,0,720,128)
    drawPath(c,[[32,47],[688,47]],base,2)
    c.fillStyle="#536b75"
    for(const t of intervals)c.fillRect(x(t-time),34,x(t+time)-x(t-time)+.3,26)
    for(const t of times)drawPath(c,[[x(t),30],[x(t),64]],blue,3)
    if(highlight){
      const u=x(highlight.t)
      drawPath(c,[[u,11],[u,79]],white,3)
      dot(c,u,46,9,white);dot(c,u,46,5,ink)
    }
    label(c,signed(Math.floor(t0*100)/100,2)+" s",27,99,"left",23,white)
    label(c,"Start shift",360,99,"center",21)
    label(c,signed(Math.ceil(t1*100)/100,2)+" s",693,99,"right",23,white)
  }
  function describe(j){
    const {fits,data}=grid,p=fits[j]
    spatial(p);timeline(p)
    $("fit-select").value=String(j)
    $("fit-prev").disabled=j<=0;$("fit-next").disabled=j>=fits.length-1
    text("fit-index",fits.length?fmt(j+1)+" / "+fmt(fits.length):"")
    const dots=fmt(fits.length)+" tested fits"
    const model=dots+" at "+fmt(grid.times.size)+" distinct start shifts. Remaining time boxes span "+
      signed(Math.floor(grid.t0*100)/100,2)+" to "+signed(Math.ceil(grid.t1*100)/100,2)+" seconds, including possible gaps."
    text("fit-metrics",model)
    const loc=p?Math.abs(p.x).toFixed(1)+" m "+(p.x<0?"west":"east")+" · "+Math.abs(p.y).toFixed(1)+" m "+(p.y<0?"south":"north"):""
    const when=p?signed(p.t,3)+" s":""
    const t=p?loc+" from the declared centre. Start correction "+when+".":"No tested fit. Remaining boxes have yet to be ruled out."
    text("fit-location",loc);text("fit-clock",when)
    text("fit-point",p?(j+1)+" of "+fits.length+". "+t:"No tested fit.")
    $("fit-select").setAttribute("aria-valuetext",$("fit-point").textContent)
    $("fit-where").setAttribute("aria-label","Map of "+grid.cells.size+" remaining spatial squares. "+t+
      ($("fit-proof").hidden?"":" "+$("fit-proof-values").textContent))
    $("fit-when").setAttribute("aria-label",model+(p?" Selected correction "+when+".":""))
  }
  function show(data,host){
    reset()
    if(!data.retained)return
    if(data.witnesses*3!==data.points.length||data.retained*3!==data.boxes.length)throw Error("Incomplete bounds")
    grid={...layout(data),data}
    $(host).append($("fit-view"))
    $("fit-view").hidden=false
    $("fit-actions").hidden=!grid.fits.length
    const pick=$("fit-select")
    pick.disabled=grid.fits.length<2
    pick.max=String(Math.max(0,grid.fits.length-1))
    describe(Math.floor(grid.fits.length/2))
  }
  function rings(){
    if(!grid)return
    const panel=$("fit-proof"),show=panel.hidden
    panel.hidden=!show
    $("fit-boundary").setAttribute("aria-expanded",String(show))
    text("fit-boundary",show?"Hide covering circles":"Show covering circles")
    try{
      if(show){
        const result=grid.circles??=SkyDisc.check(grid.data)
        const {inner,outer,state}=result
        const lo=inner?Math.floor(SkyDisc.metres(inner)*10)/10:0
        const hi=Math.ceil(SkyDisc.metres(outer)*10)/10
        const value=inner?
          "The blue circle covers the tested fits. The dashed amber circle covers every remaining square. The required radius for all explanations lies between "+fmt(lo)+" and "+fmt(hi)+" m.":
          "The dashed amber circle covers every remaining square within "+fmt(hi)+" m. No compatible point was confirmed."
        text("fit-proof-values",value)
        const key=state==="apart"?"One answer cannot cover every fit within 250 m and two seconds.":
          state==="bounded"?"One answer could cover all remaining fits within both limits.":
          "The remaining boxes leave the question open."
        text("fit-proof-state",key)
        const role=n=>n+" boundary point"+(n===1?"":"s")
        text("fit-proof-source","Square markers show which points fix each circle. "+
          (inner?"Blue uses "+role(inner.points.length)+". ":"")+"Amber uses "+role(outer.points.length)+
          ". The circle calculations use exact integers on the grid. The flight and pitch model still has uncertainty.")
      }
      describe(Number($("fit-select").value))
    }catch{
      grid.circles=null
      text("fit-proof-state","The geometry check could not confirm a circle.")
      text("fit-proof-values","");text("fit-proof-source","")
    }
  }
  function preview(i){
    const again=playing===i
    stop()
    if(again||!clips)return
    const key="precision-audio-"+i
    const before=$(key).textContent
    const lo=SkyMatch.rate*17,y=clips[i].slice(lo,lo+SkyMatch.rate*6)
    for(let j=0;j<140;j++){y[j]*=j/140;y[y.length-1-j]*=j/140}
    $(key).textContent="Stop pass "+(i+1)
    button(key,true);playing=i
    listen(y,()=>{button(key,false);text(key,before);playing=null})
  }
  function precision(swapped=true){
    stop()
    const {items}=SkySimulation.generate(111)
    clips=[items[0].y,swapped?SkySimulation.generate(112).items[1].y:items[1].y]
    $("precision-view").hidden=false
    const key=swapped?"swapped":"both",r=saved[key]
    button("precision-swap",swapped);button("precision-both",!swapped)
    text("precision-title",swapped?"A tight fit for the wrong pair":"Two passes from one recorder")
    text("precision-text",swapped?
      "These sounds come from different virtual recorders. Even so, one answer could cover all compatible fits within "+
      Math.ceil(r.space[1])+" m and "+(Math.ceil(r.time[1]*100)/100).toFixed(2)+" s. There is no shared recording site.":
      "The correct sounds leave competing fits. Any answer must miss at least one by "+
      Math.floor(r.space[0])+" m or more. Any clock estimate must miss at least one start by "+
      (Math.floor(r.time[0]*100)/100).toFixed(2)+" s or more.")
    text("precision-small","Case 111 · "+fmt(r.seen)+" space and time boxes checked · "+fmt(r.retained)+" retained")
    $("precision-title").dataset.state=key
    show(r,"precision-map")
  }
  function init(callbacks){
    stop=callbacks.stop;listen=callbacks.listen
    $("fit-boundary").onclick=rings
    $("fit-prev").onclick=()=>{if(grid)describe(Math.max(0,Number($("fit-select").value)-1))}
    $("fit-next").onclick=()=>{if(grid)describe(Math.min(grid.fits.length-1,Number($("fit-select").value)+1))}
    $("fit-select").oninput=()=>{if(grid)describe(Number($("fit-select").value))}
    $("precision-swap").onclick=()=>precision(true)
    $("precision-both").onclick=()=>precision(false)
    for(const i of [0,1])$("precision-audio-"+i).onclick=()=>preview(i)
  }
  return {init,clear,reset,show,precision}
})()
