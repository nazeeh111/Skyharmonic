/* Chart state is disposable. Selecting a region or a clock second changes
   the illustrated trajectory, never the weights computed by the solver. */
const SkyResults=(()=>{
  "use strict"
  const M=SkyMatch,$=id=>document.getElementById(id)
  const pct=w=>w<.0005?"<0.1%":(w*100).toFixed(1)+"%"
  const areaText=a=>a.toFixed(2)+" km²"
  const peak=xs=>xs.reduce((a,b)=>Math.max(a,b),0)
  const fmt=t=>new Date(t*1000).toISOString().slice(0,19).replace("T"," ")
  const signed=x=>(x>0?"+":"")+x+" s"
  const preset={x:1240,y:1550,offset:7}
  let example=preset
  function slipText(){
    return "The second flight's timestamps are shifted by "+signed(view.slip)+
      ". "+(view.result.reason?"The comparison declined.":view.joined?"There is no correct shared clock.":"This path uses a shifted clock.")
  }
  function swapText(){
    return "Pass 2 uses the second sound from case "+view.swap+" with a different set of flights. "+
      (view.joined?"The two recordings come from different sites. ":"The true path is absent. ")+
      (view.result.reason?"The comparison declined.":"The answer is a false match.")
  }
  function answerText(){
    const direction=(v,a,b)=>(Math.abs(v)/1000).toFixed(2)+" km "+(v>=0?a:b)
    return "Simulated recorder · "+direction(example.x,"east","west")+", "+direction(example.y,"north","south")+" · "+
      (Number.isInteger(example.offset)?fmt(view.utc+example.offset).slice(11):new Date((view.utc+example.offset)*1000).toISOString().slice(11,23))+" UTC ("+signed(Number(example.offset.toFixed(3)))+"). "
  }
  function omissions(){
    const indices=view.joined?view.items.map((_,j)=>j):[view.items.indexOf(view.item)]
    if(!example.sources)return ""
    const unavailable=indices.find(j=>example.sources[j]===null)
    if(unavailable!==undefined)return "Pass "+(unavailable+1)+" is missing its real source. "+
      (view.result.reason?"The comparison declined.":"Any answer here is a false match.")
    const lost=indices.find(j=>!view.items[j].result.matches?.some(m=>m.id===example.sources[j]))
    return lost!==undefined?"The actual source for pass "+(lost+1)+" did not survive.":
      view.single&&view.single.id!==example.sources[indices[0]]?"This is a different path from the source.":""
  }
  let checkExample=false,audition=null,stop=()=>{}
  const colors=["#ffcb7d","#96b6ff","#f0aed6"]
  let topHz=0
  let view=null,clock=null,focused=0,zoom=false,current=null,map=null,seconds=0
  const pen=id=>{const a=$(id);return [a.getContext("2d"),a.width,a.height]}
  function clearCanvas(id){
    const [c,w,h]=pen(id)
    c.clearRect(0,0,w,h)
  }
  function line(c,points,stroke,width=2,dash=[]){
    c.strokeStyle=stroke;c.lineWidth=width;c.setLineDash(dash);c.beginPath()
    points.forEach(([x,y],i)=>i?c.lineTo(x,y):c.moveTo(x,y));c.stroke();c.setLineDash([])
  }
  function colour(r){
    const b=Math.max(0,r-.68)/.32
    return "rgb("+[15+61*r+171*b,28+205*r+14*b,35+185*r-67*b].map(Math.round).join(",")+")"
  }
  const [key,keyWidth,keyHeight]=pen("scale")
  for(let j=0;j<12;j++){
    key.fillStyle=colour(Math.sqrt(j/11))
    key.fillRect(j*keyWidth/12,0,keyWidth/12-1,keyHeight)
  }
  function spectrum(data,model){
    const {frames,trace,y}=data,[c,w,h]=pen("spectrum")
    const duration=y.length/M.rate
    const top=Math.min(frames[0].length,Math.max(450,Math.ceil(peak(trace.path.map(p=>p.hz))*1.25/100)*100))
    topHz=top
    const guides=$("show-pitch").checked
    // Centre each column at the true STFT window midpoint. The leading
    // and trailing unsampled portions of the signal have no inferred pitch.
    const image=c.createImageData(w,h)
    for(let x=0;x<w;x++){
      const row=frames[Math.round((x*duration/w-.375)*4)]
      for(let j=0;j<h;j++){
        const k=Math.floor((h-j-1)*top/h),p=4*(j*w+x)
        const v=row?Math.pow(Math.min(1,Math.max(0,(row[k]+7)/40)),1.28):0
        image.data[p]=10+133*v;image.data[p+1]=20+158*v;image.data[p+2]=31+213*v;image.data[p+3]=255
      }
    }
    c.putImageData(image,0,0)
    c.font="500 26px 'Public Sans', sans-serif";c.fillStyle="#d3dde6"
    for(let k=100;k<top-20;k+=top>820?300:top>510?200:100){
      const yy=h-k*h/top
      line(c,[[0,yy],[w,yy]],"#d1e6ef26",1)
      c.fillText(k+" Hz",14,yy-8)
    }
    const t=trace.path
    if(model&&guides){
      let run=[]
      function stroke(){
        if(run.length>1){
          line(c,run,"#061b26",10)
          line(c,run,"#74efd2",5,[14,9])
        }
        run=[]
      }
      for(let i=0;i<t.length;i++){
        if(i&&t[i].t-t[i-1].t>.75)stroke()
        run.push([t[i].t/duration*w,h-model.fit[i]*h/top])
      }
      stroke()
    }
    c.fillStyle="#ffe2a4"
    if(guides)for(const p of t)c.fillRect(p.t/duration*w-2.5,h-p.hz*h/top-2.5,5,5)
    $("middle").textContent=(duration/2).toFixed(1)+" s";$("end").textContent=duration.toFixed(1)+" s"
    $("quality").textContent=(t.length?Math.round(t[0].hz)+" → "+Math.round(t.at(-1).hz)+" Hz · ":"")+
      "Pitch tracked in "+Math.round(t.length/frames.length*100)+"% of frames"+
      (model?" · Fit error "+(100*model.rms).toFixed(2)+"%":"")
    $("forecast").hidden=!model||!guides
    $("measured-label").hidden=!guides||!t.length
    $("guide-toggle").hidden=!t.length
    $("forecast").textContent=model?"Path "+(model.id+1)+" prediction":""
  }
  function times(stat){
    const [c,w,h]=pen("histogram"),bar=w/stat.time.length,biggest=peak(stat.time),base=view.utc
    c.clearRect(0,0,w,h)
    for(const [i,mass] of stat.time.entries()){
      const height=Math.max(1,h*mass/biggest)
      c.fillStyle=i-30>=stat.lo&&i-30<=stat.hi?"#78e8d0":"#4b5a66"
      c.fillRect(i*bar,h-height,bar-4,height)
    }
    if(view.demo&&checkExample&&!view.swap&&!view.slip){
      const x=(30.5+example.offset)*bar
      line(c,[[x,0],[x,h]],"#efb0dc",5,[12,5])
    }
    if(clock!==null){
      const x=(clock+30.5)*bar
      line(c,[[x,0],[x,h]],"#ffcb83",6)
    }
    const lo=fmt(base+stat.lo),hi=fmt(base+stat.hi)
    $("range").textContent=lo.slice(11)+(hi===lo?"":" – "+(hi.slice(0,10)===lo.slice(0,10)?hi.slice(11):hi))
    $("anchor").textContent=fmt(base)+" UTC"
    $("timing").textContent="Start date "+lo.slice(0,10)+". "+(stat.hi-stat.lo>=48?
      "Most of the time window remains plausible.":stat.lo===stat.hi?
      "Model weight concentrates on one second. Real clock error could be larger.":
      "The bars show relative weight. Multiple peaks can fit.")
  }
  function project(stat){
    const side=M.G
    if(!zoom)return {x:0,y:0,side}
    let left=side,right=0,top=0,bottom=side
    for(let i=0;i<stat.region.length;i++){
      if(!stat.region[i])continue
      const x=i%side,y=Math.floor(i/side)
      left=Math.min(left,x);right=Math.max(right,x+1)
      top=Math.max(top,y+1);bottom=Math.min(bottom,y)
    }
    // Fit both ends of the delay line around closest approach. Derive
    // bounds from the fit once, never from the moving playback cursor.
    function include(q){
      if(!q||Math.abs(q.x)>10000||Math.abs(q.y)>10000)return
      const x=(q.x+10000)/M.step,y=(q.y+10000)/M.step
      left=Math.min(left,Math.floor(x));right=Math.max(right,Math.ceil(x))
      top=Math.max(top,Math.ceil(y));bottom=Math.min(bottom,Math.floor(y))
    }
    const centre=nearest()
    if(centre!==null)for(const t of [centre-5,centre,centre+5]){
      if(t<0||t>view.item.y.length/M.rate)continue
      const p=M.soundAt(current.track,current,t)
      if(!p)continue
      include(p)
      include(SkyEvidence.atReception(current.track,current,t))
    }
    const n=Math.min(side,Math.max(10,Math.max(right-left,top-bottom)+6))
    const low=(a,b)=>Math.max(0,Math.min(side-n,Math.floor((a+b-n)/2)))
    return {x:low(left,right),y:low(bottom,top),side:n}
  }
  function fitHere(item,p,offset){
    const samples=item.trace.path
    let best=null
    const candidates=view.single?[view.single]:item.result.matches
    for(const {id} of candidates){
      const track=item.tracks[id]
      for(const c of M.speeds){
        const param={c,offset,x:p.x,y:p.y}
        const ratios=samples.map(o=>M.soundAt(track,param,o.t)?.ratio)
        if(!ratios.every(r=>r>1/1.93&&r<1/.07))continue
        const residual=samples.map((o,i)=>Math.log(o.hz/ratios[i]))
        const tone=residual.reduce((s,x)=>s+x,0)/samples.length
        const rms=Math.sqrt(residual.reduce((s,x)=>s+(x-tone)**2,0)/samples.length)
        if(rms>item.result.limit+1e-9||best&&best.rms<=rms)continue
        const hz=Math.exp(tone)
        best={...param,hz,id,rms,track,fit:ratios.map(r=>r*hz)}
      }
    }
    return best
  }
  function drawMap(stat){
    const [c,w,h]=pen("surface"),bounds=project(stat)
    const s=w/bounds.side,span=M.step*bounds.side
    map={cell:s,x:v=>s*((v+10000)/M.step-bounds.x),y:v=>h-s*((v+10000)/M.step-bounds.y)}
    const px=map.x,py=map.y,highest=peak(stat.mass)
    c.fillStyle="#0e1a22";c.fillRect(0,0,w,h)
    for(let k=0;k<stat.mass.length;k++){
      if(!stat.region[k])continue
      const v=Math.sqrt(stat.mass[k]/highest)
      const x=k%M.G,y=Math.floor(k/M.G)
      c.fillStyle=colour(v)
      const left=Math.round((x-bounds.x)*s),top=Math.round(h-(y+1-bounds.y)*s)
      c.fillRect(left,top,Math.round((x+1-bounds.x)*s)-left,Math.round(h-(y-bounds.y)*s)-top)
    }
    const unit=span>=10000?2000:span>=5000?1000:500
    for(let t=-10000;t<=10000;t+=unit){
      line(c,[[px(t),0],[px(t),h]],"#ccdfea25")
      line(c,[[0,py(t)],[w,py(t)]],"#ccdfea25")
    }
    const items=view.joined?view.items:[view.item]
    if(!view.joined)for(const [i,track] of view.item.tracks.entries()){
      if(i!==current?.id)line(c,track.map(p=>[px(p[1]),py(p[2])]),"#ccdae13b")
    }
    for(const [i,fit] of view.fits.entries()){
      if(!fit)continue
      line(c,fit.track.map(p=>[px(p[1]),py(p[2])]),colors[i],fit===current?4:2.5,[14,10])
    }
    c.font="600 26px 'Public Sans', sans-serif";c.fillStyle="#d2dee4"
    c.fillText("N ↑",w-68,40)
    const mark=span>=10000?2000:span>=5000?1000:500
    c.fillText(mark<1000?mark+" m":mark/1000+" km",22,h-38)
    line(c,[[22,h-20],[22+w*mark/span,h-20]],"#d2dee4",4)
    const labels=stat.parts.slice(0,12).map((_,i)=>i)
    if(focused>=12)labels.push(focused)
    for(const i of labels){
      const p=stat.parts[i]
      const x=Math.min(w-24,Math.max(24,px(p.x))),y=Math.min(h-24,Math.max(24,py(p.y)-35))
      c.fillStyle=i===focused?"#a9f0de":"#0a161e";c.strokeStyle="#acece0";c.lineWidth=2
      c.beginPath();c.arc(x,y,21,0,Math.PI*2);c.fill();c.stroke()
      c.fillStyle=i===focused?"#0c2525":"#ddfaf6";c.textAlign="center";c.fillText(String(i+1),x,y+8);c.textAlign="left"
    }
    if(view.demo&&checkExample&&!view.swap&&!view.slip){
      const x=px(example.x),y=py(example.y)
      const draw=(stroke,size)=>{
        line(c,[[x-15,y],[x+15,y]],stroke,size)
        line(c,[[x,y-15],[x,y+15]],stroke,size)
      }
      draw("#03121d",10);draw("#efb0dc",5)
    }
    $("zoom").textContent=zoom?"Full 20 km":"Zoom to fit"
    $("zoom").setAttribute("aria-pressed",String(zoom))
    $("zoom").disabled=false
    SkyPairs.bind(view,clock,focused,map)
    const hint=clock!==null?"Assumed second only. ":stat.area<.1?
      "One grid cell. Accuracy within it is unknown. ":"Model estimates only. "
    $("hint").textContent=hint+"Shading marks the 90% model area. "+(items.length>1?"Each dashed line shows one pass at this common position and clock.":"Dashes show the path at this position and clock.")
  }
  function nearest(){
    if(!current)return null
    let best=null
    const last=view.item.y.length/M.rate
    for(const segment of M.prepare(current.track)){
      const {t,x,y,z,u,v,w,speed,end}=segment
      const a=x-current.x,b=y-current.y
      const dt=Math.min(end-t,Math.max(0,-(a*u+b*v+z*w)/speed))
      const distance=Math.hypot(a+u*dt,b+v*dt,z+w*dt)
      const time=t+dt+distance/current.c-current.offset
      if(time<0||time>last||best&&distance>=best.distance)continue
      best={distance,time}
    }
    return best?.time??null
  }
  function motion(t){
    seconds=t
    const o=view?.item.trace.path.find(a=>Math.abs(a.t-t)<=.125)
    const pointer=$("cursor-pitch")
    pointer.hidden=!o||!topHz||!$("show-pitch").checked
    if(!pointer.hidden)pointer.style.top=100*(1-o.hz/topHz)+"%"
    const [c,w,h]=pen("marker");c.clearRect(0,0,w,h)
    $("readout").hidden=!current||!map
    $("delay-legend").hidden=!current||!map
    $("lag-note").hidden=!current||!map||!$("delay").checked
    if(!current||!map){$("flight-displacement").textContent="";return}
    const p=M.soundAt(current.track,current,t)
    const first=view.item.trace.path[0]
    $("frequency").textContent=o?"Measured "+Math.round(o.hz)+" Hz":
      t<first.t?"First pitch sample at "+first.t.toFixed(1)+" s":"No pitch near this time"
    $("travel").textContent=p?"Model "+Math.round(p.hz)+" Hz · "+p.delay.toFixed(1)+" s travel":"No flight support at cursor"
    const change=p?Math.round(100*(p.ratio-1)):0
    $("direction").textContent=!p?"":!change?"Little pitch shift":
      (change>0?"Approaching · +":"Receding · ")+change+"%"
    const arrival=p&&SkyEvidence.atReception(current.track,current,t)
    const visible=$("delay").checked
    $("flight-displacement").textContent=!visible?"":!arrival?"No arrival bracket":
      Math.round(Math.hypot(arrival.x-p.x,arrival.y-p.y))+" m travelled in "+p.delay.toFixed(1)+" s"
    if(!p){$("lag-note").hidden=true;return}
    const x=map.x(p.x),y=map.y(p.y),rx=map.x(current.x),ry=map.y(current.y)
    line(c,[[rx,ry],[x,y]],"#a0dce0b0",2,[6,6])
    c.beginPath();c.arc(rx,ry,6,0,Math.PI*2)
    c.fillStyle="#13212a";c.fill();c.strokeStyle="#fbf5ce";c.lineWidth=2;c.stroke()
    // The entire symbol, including its stroke, has to fit. Never move an
    // out-of-frame plane onto the edge, which would imply a false position.
    const inView=(px,py)=>px>=31&&px<=w-31&&py>=31&&py<=h-31
    const pts=[[27,0],[19,5],[5,6],[-7,23],[-13,23],[-6,5],[-18,4],[-22,11],[-26,11],[-24,0],[-26,-11],[-22,-11],[-18,-4],[-6,-5],[-13,-23],[-7,-23],[5,-6],[19,-5]]
    function plane(q,px,py,filled){
      if(!inView(px,py))return
      const a=Math.atan2(-q.v,q.u)
      c.beginPath()
      for(const [j,[u,v]] of pts.entries()){
        const xx=px+u*Math.cos(a)-v*Math.sin(a),yy=py+u*Math.sin(a)+v*Math.cos(a)
        if(!j)c.moveTo(xx,yy);else c.lineTo(xx,yy)
      }
      c.closePath()
      c.fillStyle=filled?"#f6fafb":"#101820";c.fill()
      c.strokeStyle=filled?"#0d171c":"#ffc77d";c.lineWidth=filled?2:3;c.stroke()
    }
    if(visible&&arrival){
      const px=map.x(arrival.x),py=map.y(arrival.y)
      const small=Math.hypot(px-x,py-y)<42
      line(c,[[x,y],[px,py]],"#ffcb83",2,[4,4])
      if(!small)plane(arrival,px,py,false)
      $("lag-note").textContent=!inView(x,y)?"The emission marker falls at or beyond the edge of this view.":
        !inView(px,py)?"The arrival marker falls at or beyond the edge of this view.":
        small?"Positions overlap at this zoom.":"Solid at emission, outline when heard"
    }else if(!arrival)$("lag-note").textContent="The reception position is outside the track’s time span."
    plane(p,x,y,true)
  }
  function listenMode(fit){
    stop()
    audition=fit?SkyListening.correction(fit,view.item.y.length/M.rate):null
    $("correct").hidden=!audition
    $("correct").setAttribute("aria-pressed","false")
    $("adjusted").hidden=true
  }
  function illustrate(stat,i){
    focused=i
    const p=stat.parts[i],offset=p.offset
    view.fits=(view.joined?view.items:[view.item]).map(item=>fitHere(item,p,offset))
    current=view.fits[view.joined?view.items.indexOf(view.item):0]
    if(i>=4)moreRegions(true)
    for(const [j,b] of [...$("regions").children].entries())b.setAttribute("aria-pressed",String(j===i))
    listenMode(current)
    drawMap(stat);spectrum(view.item,current);motion(seconds)
    const individual=view.single?"The area and time now use only this path. ":""
    let who="The selected pass does not bracket this time. "
    if(current){
      const t=current.track
      const gap=t.slice(1).reduce((g,p,i)=>Math.max(g,p[0]-t[i][0]),0)
      who="Path "+(current.id+1)+" · "+Math.round(current.hz)+" Hz source · "+current.c+" m/s sound speed · "+
        t.length+" positions · "+gap.toFixed(1)+" s largest gap. "
    }
    const describe="Region "+(i+1)+" at "+signed(offset)+". "+who+
      "The plane marks emission time, with interpolation between reports."
    $("detail").textContent=individual+describe
    $("nearest").disabled=nearest()===null
    SkyReadout.describe(view,current,clock,focused)
    SkyAdjustment.prepare(view,p,clock,i,example)
  }
  function moreRegions(open){
    const list=$("regions").children
    for(let i=4;i<list.length;i++)list[i].hidden=!open
    const button=$("more-regions")
    button.hidden=list.length<=4
    button.setAttribute("aria-expanded",String(open))
    button.textContent=open?"Show first four":"Show all "+list.length+" regions"
  }
  $("more-regions").onclick=()=>{
    const expanding=$("more-regions").getAttribute("aria-expanded")!=="true"
    if(!expanding&&focused>=4)illustrate(view.shown,0)
    moreRegions(expanding)
  }
  function estimate(){
    const stat=view.single||view.result.all,base=view.utc
    $("nearest").disabled=true
    times(stat)
    $("histogram").className=view.single?"":"interactive"
    $("reveal").hidden=!view.demo
    $("reveal").textContent=checkExample?"Hide answer":"Check example"
    $("reveal").setAttribute("aria-pressed",String(checkExample))
    $("answer").hidden=!view.demo||!checkExample
    $("whatif").hidden=!!view.single;$("restore").disabled=clock===null
    $("time-heading").textContent=view.continuous?"Recording start":view.joined?"First clip start":"Possible start time"
    $("place-heading").className=$("conditional").className=clock===null?"":"pinned"
    $("place-heading").textContent=clock===null?"Possible recording area":"If this time is correct"
    $("conditional").textContent=clock===null?"Tap a bar or move the slider to test a start time.":"Assuming "+fmt(base+clock)+" UTC · "+signed(clock)
    $("offset").setAttribute("aria-valuetext",clock===null?"Showing all times":fmt(base+clock)+" UTC")
    const shown=clock===null?stat:M.atOffset(view.result,clock)
    view.shown=shown;$("regions").replaceChildren()
    $("more-regions").hidden=true
    if(view.slip&&checkExample)$("answer").textContent=slipText()
    else if(view.swap&&checkExample)$("answer").textContent=swapText()
    else if(view.demo&&checkExample){
      const k=Math.floor((example.x+10000)/M.step)+M.G*Math.floor((example.y+10000)/M.step)
      const inside=shown?.region[k],time=stat.lo<=example.offset&&example.offset<=stat.hi
      const paired=clock===null&&!view.single&&M.supports(view.result,k,Math.round(example.offset))
      const align=Number.isInteger(example.offset)?"":"Pair checks use the nearest whole second. "
      const status=clock!==null?"Testing a single assumed time.":
        paired?"The known pair has joint support.":view.single?"Viewing one path only.":"The cell and second have no joint support."
      $("answer").textContent=answerText()+
        "The map "+(inside?"includes":"excludes")+" its cell. The interval "+
        (time?"includes":"excludes")+" its start. "+align+status+" "+omissions()
    }
    if(!shown){
      SkyPairs.reset();SkyAdjustment.reset()
      const [c,w,h]=pen("surface")
      c.fillStyle="#0e1a22";c.fillRect(0,0,w,h)
      c.fillStyle="#ffcf84";c.font="28px sans-serif";c.textAlign="center"
      c.fillText("Very little support at this time",w/2,h/2);c.textAlign="left"
      $("area").textContent="No area shown";$("zoom").disabled=true
      $("hint").textContent="Choose a time near a taller bar or return to All times."
      $("detail").textContent="This time has too little weight to illustrate."
      current=map=null;listenMode(null);motion(seconds);spectrum(view.item,null)
      SkyReadout.describe(view,null,clock,0)
      return
    }
    $("area").textContent=areaText(shown.area)+(shown.parts.length===1?" in 1 region":" across "+shown.parts.length+" regions")
    for(const [j,p] of shown.parts.entries()){
      const km=t=>(Math.abs(t)/1000).toFixed(1)+" km "
      let point=km(p.x)+(p.x<0?"W":"E")+" · "+km(p.y)+(p.y<0?"S":"N")
      if(view.item.area){
        const loc=M.coordinates(view.item.area,p.x,p.y)
        point=loc.lat.toFixed(3)+"°, "+loc.lon.toFixed(3)+"°"
      }
      const b=document.createElement("button"),percent=document.createElement("b")
      const number=document.createElement("span")
      number.className="ordinal";number.textContent=String(j+1)
      if(shown.parts.length===1){
        const count=Math.round(shown.area/(M.step/1000)**2)
        percent.textContent=count+(count===1?" cell":" cells")
      }else{
        const unit=document.createElement("small")
        unit.textContent="weight";percent.textContent=pct(p.weight);percent.append(unit)
      }
      const label=document.createElement("span"),when=document.createElement("small")
      const a=fmt(base+p.lo),z=fmt(base+p.hi)
      when.textContent=(a.slice(0,10)===fmt(base).slice(0,10)?a.slice(11):a)+(a===z?"":" – "+(a.slice(0,10)===z.slice(0,10)?z.slice(11):z))+" UTC"
      label.textContent=point;label.append(when)
      b.append(number,label,percent);b.onclick=()=>illustrate(shown,j)
      $("regions").append(b)
    }
    moreRegions(false)
    illustrate(shown,Math.min(focused,shown.parts.length-1))
  }
  function checks(items){
    const list=$("checks-list")
    list.replaceChildren()
    for(const [i,item] of items.entries()){
      const el=document.createElement("p")
      const {reason,reject,limit,matches}=item.result
      const count=item.tracks?.length||0
      let detail=reason||matches.length+" of "+count+" paths qualified."
      if(reject?.coverage)detail+=" "+reject.coverage+" could not cover the start and end of the measured tone."
      if(reject?.shape)detail+=" "+reject.shape+" lacked a full pitch fit over the available reports."
      if(matches)detail+=" Best flight error "+(100*Math.min(...matches.map(m=>m.best.check))).toFixed(2)+"%."
      if(limit){
        const alt=Math.min(item.result.smooth,item.result.simple)
        detail+=" A smooth curve without flights gives "+(100*alt).toFixed(2)+"% error. Required error at most "+(100*limit).toFixed(2)+"% in log frequency."
      }
      el.textContent="Pass "+(i+1)+" · "+detail
      list.append(el)
    }
  }
  function clear(){
    view=null;current=map=null;focused=seconds=0;clock=null;zoom=checkExample=false
    SkyReadout.clear();SkyPairs.reset();SkyAdjustment.reset()
    $("answer-miss").textContent=""
    $("reveal-miss").hidden=$("answer-miss").hidden=true
    example=preset;topHz=0
    $("show-pitch").checked=true
    $("cursor-pitch").hidden=true
    $("nearest").disabled=true
    listenMode(null)
    $("answer").textContent="";$("reveal").hidden=$("answer").hidden=true
    $("results").hidden=true;$("checks").open=false
    $("more-regions").hidden=true;$("more-regions").textContent=""
    for(const id of ["histogram","spectrum","surface","marker"])clearCanvas(id)
    for(const id of ["anchor","timing","regions","area","quality","range","reason","hint","detail","forecast","middle","end","conditional","checks-list","frequency","direction","travel"])$(id).textContent=""
    $("offset").value="0";$("offset").removeAttribute("aria-valuetext")
  }
  function show(config){
    const keep=view&&view.joined&&config.joined&&view.items===config.items
    if(!keep){
      const retain=view&&view.items===config.items&&config.demo&&checkExample
      clear()
      checkExample=!!retain
    }
    view=config
    example=view.demo&&view.answer?view.answer:preset
    const {result,item,items}=view
    const no=!!result.reason
    $("results").hidden=false;$("results").className=no?"empty":""
    $("no").hidden=!no
    $("reason").textContent=no&&view.demo&&$("mode").value==="steady"?
      "A steady tone has no passing pitch change. Try a recording that includes the approach and departure.":result.reason||""
    checks(items)
    if(no){
      SkyPairs.reset();SkyAdjustment.reset()
      current=map=null
      spectrum(item,null);motion(0)
      $("reveal-miss").hidden=!view.answer
      if(view.answer)showMiss()
      $("spectrum").setAttribute("aria-label",$("quality").textContent||"Insufficient pitch data")
      $("nearest").disabled=true
    }else estimate()
  }
  function showMiss(){
    $("answer-miss").hidden=!checkExample
    $("answer-miss").textContent=checkExample?(view.slip?slipText():view.swap?swapText():answerText()+omissions()):""
    $("reveal-miss").textContent=checkExample?"Hide answer":"Check example"
    $("reveal-miss").setAttribute("aria-pressed",String(checkExample))
  }
  $("reveal-miss").onclick=()=>{if(view?.demo&&view.answer&&view.result.reason){checkExample=!checkExample;showMiss()}}
  $("reveal").onclick=()=>{
    if(!view?.demo||view.result.reason)return
    checkExample=!checkExample;estimate()
  }
  $("histogram").onclick=e=>{
    if(!view||view.single||view.result.reason)return
    const box=$("histogram").getBoundingClientRect()
    const b=Math.floor((e.clientX-box.left)/box.width*61)
    if(b>=0&&b<61){$("offset").value=String(b-30);$("offset").oninput()}
  }
  $("offset").oninput=()=>{if(view&&!view.result.reason){clock=Number($("offset").value);focused=0;estimate()}}
  $("restore").onclick=()=>{clock=null;$("offset").value="0";focused=0;estimate()}
  $("zoom").onclick=()=>{if(view?.shown){zoom=!zoom;drawMap(view.shown);motion(seconds)}}
  $("surface").onclick=e=>{
    if(!map||!view?.shown)return
    const box=$("surface").getBoundingClientRect()
    const x=(e.clientX-box.left)*$("surface").width/box.width,y=(e.clientY-box.top)*$("surface").height/box.height
    if(SkyPairs.pick(x,y))return
    let best=-1,d=60
    for(const [i,p] of view.shown.parts.entries()){
      const dist=Math.hypot(x-map.x(p.x),y-map.y(p.y)+35)
      if(dist<d){best=i;d=dist}
    }
    if(best>=0)illustrate(view.shown,best)
  }
  $("delay").onchange=()=>motion(seconds)
  $("show-pitch").onchange=()=>{
    if(!view)return
    spectrum(view.item,current)
    motion(seconds)
  }
  return {show,clear,motion,areaText,pct,nearest,compare:SkyReadout.influence,
    onChange(fn){stop=fn},
    correction(){return $("correct").getAttribute("aria-pressed")==="true"?audition:null}
  }
})()
