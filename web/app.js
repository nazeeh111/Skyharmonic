/* Skyharmonic. No location permission, storage, analytics or study uploads. */
(() => {
  "use strict"
  const $=id=>document.getElementById(id)
  const {MapView,wrap,clamp,position,minute}=SkyMap
  const display=new Intl.NumberFormat("en",{maximumFractionDigits:0})
  const fmt=x=>x==null?"—":display.format(x)
  const pct=n=>n==null?"—":(n*100).toFixed(1)+"%"
  const esc=x=>String(x??"").replace(/[&<>"']/g,t=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"})[t])
  const icon=name=>'<svg class="icon" aria-hidden="true"><use href="#'+name+'-i"/></svg>'
  const iso=t=>new Date(t*1000).toISOString()
  const utc=t=>iso(t).slice(11,19)
  const stamp=t=>new Date(t*1000).toLocaleDateString("en-GB",{timeZone:"UTC",day:"numeric",month:"short",year:"numeric"})
  let localseed=window.SKY_START
  const labels=["ADS-B","ADS-B NT","ADS-R","MLAT","TIS-B"]
  const nameMode=code=>labels[code]||"Mixed"
  const dist=(a,b)=>Math.hypot(wrap(a[0]-b[0])*Math.cos(b[1]*Math.PI/180),a[1]-b[1])
  const line=(text,value)=>'<div class="subrow"><span>'+esc(text)+'</span><b>'+esc(value)+'</b></div>'
  const facts=(text,id)=>'<div><dt>'+text+'</dt><dd id="'+id+'">—</dd></div>'
  const airportLat=a=>a[6],airportLon=a=>a[5]
  let atlas,airports,airportByCode,view,catalog,index,focus=null,block=null,visible=[],active="explore"
  let clock=0,playing=false,lastTick=0,rate=15,raf=0,lastDraw=0,partial=false
  let live=false,liveStats=null,hub=null,lastAttempt=0,requestID=0,trackID=0,searchID=0
  let pending=null,cacheNext=null,delayedMove=0,pinnedSpan=false,booting=true,follow=false
  let storedClock=null,storedView=null,latestSeen=null
  const study={},dynamicFiles=new Map()
  let sound,watchUntil=0,watchTimer=null,watchRevision=0
  let timer=null,playbackRevision=0,frameTimes=new Map(),replyTimes=[]
  const blank=text=>'<p class="blank">'+esc(text)+'</p>'
  function tip(message,error=false,sticky=false){
    clearTimeout(timer)
    $("notice").hidden=!message
    $("notice").textContent=message||""
    $("notice").dataset.kind=error?"error":"info"
    if(!sticky)timer=setTimeout(()=>$("notice").hidden=true,error?8000:3500)
  }
  async function get(path,params={},options={}){
    const url=path+(Object.keys(params).length?"?"+new URLSearchParams(params):"")
    const res=await fetch(url,options)
    const body=await res.json()
    if(!res.ok)throw Error(body.error||"No reply from the local library.")
    return body
  }
  async function api(path,params={}){
    const data=dynamicFiles.get(index?.key)
    if(!data)return get("/api/"+path,{index:index.key,...params})
    if(data.windowAt){
      if(path==="track")return data.track(params.id)
      if(path==="find")return data.find(params.q.toUpperCase())
      if(path==="window")return data.windowAt(params.at,params.box)
    }
    if(path==="track"){
      const f=data.flights.find(t=>t.id===params.id)
      if(!f)throw Error("Track is outside this collection.")
      return f
    }
    if(path==="find"){
      const q=params.q.toUpperCase()
      return data.flights.filter(f=>[f.call,f.hex,f.reg,f.model].some(x=>x?.startsWith(q)))
          .sort((a,b)=>Number(b.call===q)-Number(a.call===q)||b.n-a.n).slice(0,40)
    }
    if(path==="window"){
      const start=60*Math.floor(params.at/60)
      const span=data.summary.source.frames?90:45
      const flights=data.flights.filter(f=>f.t0<=start+105&&f.t1>=start-span)
      return {start,end:start+60,flights,capped:false}
    }
    throw Error("Unsupported library query.")
  }
  function activeRows(){
    if(pinnedSpan&&focus&&!live)return [focus]
    if(!block)return []
    if(!focus)return block.flights
    return [...block.flights.filter(f=>f.id!==focus.id),focus]
  }
  function updateTime(){
    if(document.activeElement!==$("time"))$("time").value=utc(clock)
    $("seek").value=String(clock)
    $("seek").setAttribute("aria-valuetext",utc(clock)+" UTC")
  }
  function timeBounds(){
    const local=pinnedSpan&&focus&&focus.t1>focus.t0
    return local?[focus.t0,focus.t1]:[index.t0,index.t1]
  }
  function setRange(){
    const [a,b]=timeBounds()
    $("seek").min=a;$("seek").max=b;$("seek").step="any"
    $("span").textContent=pinnedSpan?"Show all":"Track span"
    $("span").setAttribute("aria-pressed",String(pinnedSpan))
    $("density").setAttribute("aria-label",pinnedSpan?"Selected flight intervals. Amber marks reporting gaps.":"Observation counts by time")
    if($("follow"))$("follow").textContent=pinnedSpan?"Show traffic":"Isolate track"
    $("span").disabled=!focus||focus.t1<=focus.t0
    const k=innerWidth<680?4:6
    $("ticks").innerHTML=Array.from({length:k+1},(_,i)=>'<span>'+minute(a+(b-a)*i/k)+'</span>').join("")
    updateTime()
  }
  function setView(next){
    if(next!=="explore"){stop();sound?.stop();endWatch();if(live)requestID++}
    active=next
    document.querySelectorAll(".view").forEach(el=>el.hidden=el.id!==next)
    document.querySelectorAll("#rail button[data-view]").forEach(el=>{
      if(el.dataset.view===next)el.setAttribute("aria-current","page")
      else el.removeAttribute("aria-current")
    })
    closeSearch()
    if(next==="fleet")table()
    if(next==="study")studyPage()
    if(next==="sources")sources()
    if(next==="explore"){
      $("explore").scrollTop=0
      if(index&&view){setRange();draw()}
    }
  }
  function mapMove(done){
    follow=false
    $("area").textContent=view.width>230?"World traffic":"Traffic map"
    $("recenter").setAttribute("aria-pressed","false")
    if(!raf)raf=requestAnimationFrame(()=>{raf=0;draw()})
    if(!live&&done){
      clearTimeout(delayedMove)
      delayedMove=setTimeout(()=>loadBlock(false,true),120)
    }
  }
  function selectRegion(x,y,width,name){
    setView("explore")
    if(pinnedSpan){pinnedSpan=false;setRange()}
    view.go(x,y,width);follow=false
    $("area").textContent=name
    draw()
    if(!live)loadBlock(true,true)
    else draw()
  }
  function have(rows,time){return rows&&time>=rows.start&&time<rows.end}
  async function loadBlock(autopick=false,force=false){
    if(live||!view||active!=="explore"||pinnedSpan)return
    if(!force&&have(block,clock))return draw()
    const id=++requestID
    const t=clock
    const box=view.box().join(",")
    pending=null;cacheNext=null
    try{
      const result=await api("window",{at:t,box})
      if(id!==requestID||live)return
      block=result;draw()
      if(autopick&&visible.length){
        const pick=visible.find(r=>!r.match.p[8]&&r.f.n>30&&r.f.t0<clock-30&&r.f.t1>clock+30)||visible[0]
        await selectTrack(pick.f,false,false)
      }
    }catch(e){if(id===requestID){stop();tip("Couldn’t open that interval. "+e.message,true);block=null;draw()}}
  }
  function prefetch(){
    if(!block||cacheNext||block.end>=index.t1||live)return
    const id=requestID
    const next=block.end
    pending=api("window",{at:next,box:view.box().join(",")}).then(result=>{
      if(id===requestID&&!live)cacheNext=result
    }).catch(()=>{}).finally(()=>{if(id===requestID)pending=null})
  }
  function stop(){
    playbackRevision++;playing=false;lastTick=0
    $("play").innerHTML=icon("play");$("play").setAttribute("aria-label","Play");$("play").title="Play"
  }
  function tick(ts,revision){
    if(!playing||revision!==playbackRevision)return
    if(!lastTick)lastTick=ts
    const next=Math.min(clock+Math.min(.25,(ts-lastTick)/1000)*rate,timeBounds()[1]);lastTick=ts
    if(have(cacheNext,next)){block=cacheNext;cacheNext=null}
    if(pinnedSpan||have(block,next)||next===timeBounds()[1]){
      clock=next
      if(ts-lastDraw>55||clock===timeBounds()[1]){draw();lastDraw=ts}
      if(!pinnedSpan&&block&&block.end-clock<Math.max(15,2*rate)&&!pending)prefetch()
    }else if(!pending){
      stop();clock=next
      const marker=playbackRevision
      loadBlock().then(()=>{if(playbackRevision===marker&&have(block,clock)&&active==="explore"&&!live)play()})
      return
    }
    if(clock>=timeBounds()[1])return stop()
    requestAnimationFrame(ts=>tick(ts,revision))
  }
  function play(){
    if(live||playing)return
    if(clock>=timeBounds()[1]-.001)seek(timeBounds()[0])
    playing=true
    $("play").innerHTML=icon("pause");$("play").setAttribute("aria-label","Pause");$("play").title="Pause"
    const revision=++playbackRevision
    requestAnimationFrame(ts=>tick(ts,revision))
  }
  function seek(t,manual=false){
    if(live||!Number.isFinite(t))return
    stop()
    if(manual&&pinnedSpan&&(t<focus.t0||t>focus.t1)){pinnedSpan=false;block=null;setRange()}
    clock=clamp(t,...timeBounds())
    if(!pinnedSpan&&!have(block,clock)){
      block=null;pending=null;cacheNext=null;requestID++
      clearTimeout(delayedMove);delayedMove=setTimeout(()=>loadBlock(),70)
    }
    draw()
  }
  function current(f){
    if(!f)return null
    const q=SkyMap.atCursor(f,clock,live,frameTimes.get(clock))
    if(live&&q)q.reportAge=clock-q.p[0]
    return q
  }
  function center(){
    if(!focus)return
    const p=current(focus)?.p||focus.points[Math.floor(focus.points.length/2)]
    follow=true
    $("recenter").setAttribute("aria-pressed","true")
    view.go(p[2],p[1],clamp(view.width,2,17))
    $("area").textContent=focus.call
    draw();if(!live)loadBlock(false,true)
  }
  async function selectTrack(f,jump=false,pan=false){
    const id=++trackID
    if(!f){
      const wasIsolated=pinnedSpan
      focus=null;pinnedSpan=false;follow=false;detail();setRange();draw()
      if(wasIsolated)loadBlock(false,true)
      return
    }
    if(jump)stop()
    try{
      const full=live?f:await api("track",{id:f.id})
      if(id!==trackID)return
      focus=full;pinnedSpan=false;follow=false
      if(jump&&!live){
        const points=full.points
        const mid=points[Math.floor(points.length/2)]
        const capture=[...frameTimes].find(([,lookup])=>lookup.has(full.id))
        clock=capture?capture[0]:mid[0]
        if(!have(block,clock))block=null
      }
      setView("explore")
      setRange();detail()
      if(pan)center();else draw()
      $("inspector").scrollTop=0
    }catch(e){tip(e.message,true)}
  }
  function closeSearch(){
    $("matches").hidden=true;$("search-count").textContent="";searchID++
  }
  function hover(f,x,y){
    const tip=$("map-tip")
    tip.hidden=!f
    if(f){
      const p=current(f)?.p
      tip.textContent=f.call+" · "+f.model+" · "+(p?.[8]?"Ground":fmt(p?.[3])+" ft")
      tip.style.left=clamp(x+16,6,Math.max(6,view.w-225))+"px"
      tip.style.top=clamp(y+16,6,view.h-45)+"px"
    }
  }
  function detail(){
    $("unselect").hidden=!focus
    $("recenter").disabled=!focus
    $("recenter").setAttribute("aria-pressed",String(follow))
    if(!focus){
      $("detail").innerHTML=blank("Choose an aircraft on the map or search for a callsign, airline code, registration or ICAO address.")
      return
    }
    const f=focus
    const model=(f.name||"").replace(/\s+/g," ").trim()
    const coverage=f.t1>f.t0?pct(f.covered/(f.t1-f.t0)):null
    $("detail").innerHTML='<div class="line"><div class="hero-call">'+esc(f.call)+'</div><span id="support" class="tag"></span></div>'+
      '<div class="name">'+esc(model||f.model)+'</div><div class="idline"><span>'+esc(f.model)+'</span><span>'+esc(f.reg||"Unlisted")+'</span><span>ICAO '+esc(f.hex)+'</span></div>'+
      '<dl class="facts">'+facts("Pressure altitude","alt")+facts("Ground speed","speed")+facts("True track","bearing")+facts("Position source","mode")+'</dl>'+
      (f.n>1?'<div class="line"><h3>Altitude</h3><small>ft · UTC</small></div><canvas id="profile" class="profile" aria-label="Observed and continuous altitude profile in feet"></canvas>':'')+
      '<div id="timing"></div>'+
      '<button class="plain" id="arrival-open" type="button" aria-haspopup="dialog" hidden>'+icon("headset")+'Sound arrival<span id="arrival-label"></span></button>'+
      (f.n>1&&f.gaps&&!live?'<button class="gap-control" id="gap" title="Skip to an unsupported interval">Inspect gap</button>':"")+
      (f.n>1?line("Observed reports",fmt(f.n))+line("Time supported",coverage||"—")+line("Track breaks",fmt(f.gaps))+line("Longest interval",fmt(f.max_gap)+" s"):"")+
      '<details><summary>Where this came from</summary><p>'+esc(live?"adsb.lol · public airport snapshot":index.source.provider+" · "+index.source.release)+'</p><p>'+(live?"Age uses the last position, which may predate the latest message.":'Supported time counts intervals up to 45 seconds with plausible movement and unchanged ground status. The dashed line is later archived history, never a forecast.')+'</p><div id="extra"></div></details>'+
      '<div class="track-actions"><button class="plain" id="jump-track">'+(live?"Center on map":"Go to first report")+'</button>'+(f.n>1&&!live?'<button class="plain" id="follow">'+(pinnedSpan?"Show traffic":"Isolate track")+'</button>':'')+'</div>'
    $("arrival-open").onclick=()=>{
      const point=current(focus)?.p
      if(!SkyArrival.usable(point))return
      const paused=!!watchUntil
      stop();sound?.stop()
      if(paused)endWatch()
      const source=live?(canHearNow({p:point})?"Live report":liveStats?.saved?"Saved report":"Last report"):
        (index.source.kind==="demo"||simulatedReplies())?"Simulated track":"Archived track"
      SkyArrival.open({modal,airports,hub:live?hub:null,flight:focus,point,source,paused})
    }
    $("jump-track").onclick=()=>{if(!live)seek(f.t0);center()}
    if($("follow"))$("follow").onclick=()=>toggleRange()
    if($("gap"))$("gap").onclick=()=>{
      const here=SkyMap.breakAt(f.points,clock)
      if(here){seek(here.b[0]);center();return}
      const pair=SkyMap.nextBreak(f.points,clock)
      if(!pair)return
      const [a,b]=pair
      seek((a[0]+b[0])/2);view.go(a[2],a[1],clamp(view.width,2,17))
      $("area").textContent=f.call
      draw();if(!pinnedSpan)loadBlock(false,true)
    }
    showPoint()
  }
  function toggleRange(){
    if(!focus||focus.t1<=focus.t0)return
    pinnedSpan=!pinnedSpan
    if(pinnedSpan){
      requestID++;pending=null;cacheNext=null
      if(clock<focus.t0||clock>focus.t1)clock=focus.points[0][0]
    }else block=null
    setRange();seek(clock)
    if(pinnedSpan)center()
  }
  function canHearNow(pos){
    return !!(live&&liveStats?.fresh&&!liveStats.saved&&pos?.p&&!focus?.outOfOrder&&
      Date.now()/1000-pos.p[0]<=60&&Date.now()/1000-pos.p[0]>=-5)
  }
  function pointTiming(point){
    const p=point.p
    let markup=line("Reported UTC",iso(p[0]).slice(11,23))+line("Age in snapshot",fixed(point.reportAge,1)+" s")
    if(!live&&frameTimes.has(clock)){
      const {before}=SkyReplies.locate(replyTimes,clock)
      const delta=SkyReplies.change(frameTimes.get(before),frameTimes.get(clock),focus.id)
      if(delta)markup+=line("From previous reply",delta)
    }
    if(!live||liveStats?.saved)return markup
    const elapsed=Date.now()/1000-p[0]
    markup+=line("Age now",elapsed<0?"Check device clock":fixed(elapsed,1)+" s")
    if(focus?.outOfOrder)markup+='<p class="gap-note">This report predates the previous position. The trail stops here. Live sound is paused.</p>'
    else if(!canHearNow(point))markup+='<p class="gap-note">Position or feed is stale. Live sound is paused.</p>'
    return markup
  }
  function showPoint(){
    if(!focus||!$("support"))return
    const point=current(focus),p=point?.p
    $("support").className="tag "+(!point?"warn":point.exact?"solid":"")
    $("support").textContent=!point?"No position":point.reportAge!=null?"Reported":point.exact?"Observed":"Interpolated"
    const put=(id,v,units)=>{$(id).innerHTML=v==null?"—":esc(v)+' <small>'+esc(units)+'</small>'}
    put("alt",p?.[8]?"On ground":p?.[3]!=null?fmt(p[3]):null,p?.[8]?"":"ft")
    put("speed",p?.[4]!=null?fmt(p[4]):null,"kt")
    put("bearing",p?.[5]!=null?String(Math.round(p[5])%360).padStart(3,'0'):null,"°")
    $("mode").textContent=!p?"—":(index.source.kind==="demo"||simulatedReplies())&&!live?"Simulated":nameMode(p[6])
    $("arrival-open").hidden=!SkyArrival.usable(p)
    $("arrival-label").textContent=live&&hub?" at "+hub[0]:""
    if($("profile"))SkyMap.profile($("profile"),focus,clock)
    const gap=!point&&!frameTimes.has(clock)?SkyMap.breakAt(focus.points,clock):null
    if($("gap"))$("gap").textContent=gap?"Resume at next report":focus.gaps===1?"Inspect gap":"Inspect next gap"
    $("timing").innerHTML=gap?
      line("Last report, UTC",utc(gap.a[0]))+line("Next report, UTC",utc(gap.b[0]))+
      '<p class="gap-note">'+esc(gap.reason)+' · '+fmt(gap.b[0]-gap.a[0])+' s. Position withheld.</p>':
      !point&&frameTimes.has(clock)?blank("The selected track is absent in this reply. Step to another reply or inspect the full timeline."):
      !point?'<p class="blank">Outside this flight’s reported times. Jump to a report to resume.</p>':
      point.reportAge!=null?pointTiming(point):
      point.exact?line("Observed UTC",iso(p[0]).slice(11,23)):
        line("Bracketing reports",utc(point.prior[0])+" – "+utc(point.next[0]))
    $("extra").innerHTML=(p?line("Geometric altitude",p[7]==null?"—":fmt(p[7])+" ft"):"")+
      (point&&!point.exact?line("Interval",(point.next[0]-point.prior[0]).toFixed(2)+" s")+line("Sources",nameMode(point.prior[6])+" / "+nameMode(point.next[6])):"")+
      (focus.n>1?line("Trace UTC",utc(focus.t0)+" – "+utc(focus.t1)):"")
  }
  function draw(){
    if(active!=="explore"||!view||!index)return
    const pos=current(focus)
    sound?.update(focus,pos?.p,canHearNow(pos)&&watchUntil?hub:null)
    if(follow&&pos&&!view.visible(view.project(pos.p[2],pos.p[1]),-35)){
      view.go(pos.p[2],pos.p[1],view.width)
      if(!live)queueMicrotask(()=>loadBlock(false,true))
    }
    const list=activeRows()
    const frame=live?null:frameTimes.get(clock)
    $("capture-tools").hidden=$("capture-picker").hidden=live||!frameTimes.size
    if(!live&&frameTimes.size){
      replyState()
      if(!frame&&$("area").textContent==="Empty response")$("area").textContent="Traffic map"
    }
    // Keep the selection ring on an exact reply without drawing a trail
    // through earlier or later data, especially on an empty response.
    const marker=frame&&focus?{id:focus.id,points:[]}:focus
    visible=view.draw(list,clock,marker,live,frame)
    const caveat=live?(liveStats?.saved?"Saved capture":liveStats?.fresh?"Live snapshot":"Last snapshot"):partial?"Partial archive":
      (index.source.kind==="demo"||simulatedReplies())?(frameTimes.size&&!frame?"Simulated timeline":"Simulated"):
      index.source.kind==="snapshot"?(frameTimes.size&&!frame?"Timeline":"Saved capture"):"Archive"
    const countText=caveat+" · "+(pinnedSpan?(pos?"Isolated track":"No position"):block?fmt(visible.length)+" in view":"Loading…")+(!pinnedSpan&&block?.capped?" · sample":"")
    const count=$("count")
    if(count.textContent!==countText){
      count.setAttribute("aria-live",playing?"off":"polite")
      count.textContent=countText
    }
    if(!live){
      updateTime()
      const [a,b]=timeBounds()
      if(pinnedSpan&&focus)SkyMap.trackIntervals($("density"),focus,clock)
      else SkyMap.density($("density"),index.histogram,clock,a,b)
    }
    showPoint()
    const near=visible.slice(0,8)
    // Preserve keyboard focus while a playing interval updates.
    if(!$("near").contains(document.activeElement)){
      $("near").innerHTML=near.map(({f,match},i)=>'<button class="plane-row" '+(focus?.id===f.id?'aria-current="true"':'')+' data-r="'+i+'"><span>'+esc(f.call)+'<small>'+esc(f.model)+'</small></span><span>'+fmt(match.p[4])+' kt</span><span>'+(match.p[8]?"Ground":fmt(match.p[3])+" ft")+'</span></button>').join("")||blank(pinnedSpan?"Only the selected track is shown. Use Show traffic to see the full map.":!block?"Loading observations…":"No supported positions here. Zoom out or change time.")
      for(const b of $("near").querySelectorAll("button"))b.onclick=()=>selectTrack(near[b.dataset.r].f)
    }
  }
  function searchLocations(q){
    q=q.toUpperCase()
    const names=airports.filter(([iata,icao,name,city])=>[iata,icao,city,name].some(a=>a?.toUpperCase().startsWith(q)))
      .sort((a,b)=>Number(b[0]===q||b[1]===q)-Number(a[0]===q||a[1]===q))
      .slice(0,5).map(a=>({title:a[0]+" · "+(a[3]||a[2]),sub:a[2],action:()=>{
        if(live)openHub(a[0]);else selectRegion(a[5],a[6],6,a[0]+" · "+(a[3]||a[4]))
      }}))
    if(!live)for(const c of atlas.cities.filter(c=>c[0].toUpperCase().startsWith(q)).slice(0,3)){
      names.push({title:c[0],sub:c[1],action:()=>selectRegion(c[2],c[3],10,c[0])})
    }
    return names
  }
  function selectResult(item){
    closeSearch();$("query").value="";$("query").blur();item.action()
  }
  async function search(){
    if(!index)return
    const id=++searchID,q=$("query").value.trim().toUpperCase()
    if(!q){closeSearch();return}
    const result=$("matches")
    result.hidden=false;result.innerHTML=blank("Searching locally…")
    const places=searchLocations(q)
    let rows
    try{
      rows=live?(block?.flights||[]).filter(f=>[f.call,f.hex,f.reg,f.model].some(x=>x.startsWith(q))):await api("find",{q})
    }catch(e){if(id===searchID)result.innerHTML=blank(e.message);return}
    if(id!==searchID)return
    const hits=rows.map(f=>({title:f.call+" · "+f.model,sub:(f.reg||"Unlisted")+" · "+f.hex,
      note:live?utc(f.t1):minute(f.t0)+" – "+minute(f.t1),action:()=>selectTrack(f,true,true)}))
    const items=[]
    const group=(title,list,sign)=>!list.length?"":"<h3>"+esc(title)+"</h3>"+list.map(item=>{
      const i=items.push(item)-1
      return '<button class="result" data-option="'+i+'">'+icon(sign)+'<span><strong>'+esc(item.title)+'</strong><small>'+esc(item.sub)+'</small></span><em>'+esc(item.note)+'</em></button>'
    }).join("")
    result.innerHTML=group(live?"Search another airport":"Airports and cities",places,"pin")+
      group(live?"Latest local snapshot":"Flight segments · "+stamp(index.t0)+" UTC"+(rows.length===40?" · first 40":""),hits,"plane")||
      blank(live?"No match in this snapshot. Try an airport code.":"No matches in this archive. Try a callsign, registration, ICAO address, aircraft type or city.")
    const buttons=[...result.querySelectorAll("button")]
    $("search-count").textContent=buttons.length?buttons.length+" results. Use the down arrow to choose.":"No matching results."
    for(const [i,b] of buttons.entries()){
      b.onclick=()=>selectResult(items[i])
      b.onkeydown=e=>{
        if(e.key==="ArrowDown"||e.key==="ArrowUp"){e.preventDefault();(buttons[i+(e.key==="ArrowDown"?1:-1)]||$("query")).focus()}
      }
    }
  }
  function table(){
    const q=$("filter").value.trim().toUpperCase(),mode=$("alt-filter").value,order=$("sort").value
    const data=visible.filter(({f,match})=>{
      const p=match.p
      return [f.call,f.hex,f.reg,f.model].some(x=>x.includes(q))&&
      (mode==="any"||mode==="ground"&&p[8]||mode==="low"&&!p[8]&&p[3]!=null&&p[3]<10000||mode==="high"&&p[3]>=10000)
    })
    const number=({match,f})=>order==="speed"?match.p[4]:order==="reports"?f.n:match.p[3]
    data.sort((a,b)=>order==="call"?a.f.call.localeCompare(b.f.call):(number(b)??-1e9)-(number(a)??-1e9))
    $("fleet-scope").textContent=fmt(data.length)+" of "+fmt(visible.length)+" · "+utc(clock)+" UTC · "+(live?"Last snapshot":index.source.provider)+(block?.capped?" · limited to map sample":"")
    if(!data.length){$("fleet-result").innerHTML=blank("No aircraft meet these filters in the visible area.");return}
    let size=80
    function rows(){
      const list=data.slice(0,size)
      $("fleet-result").innerHTML='<div class="tablebox"><table><thead><tr><th>Callsign</th><th>Type</th><th>Registration</th><th>ICAO</th><th>Altitude, ft</th><th>Speed, kt</th><th>Reports</th><th>Position</th></tr></thead><tbody>'+
      list.map(({f,match},i)=>'<tr><td><button data-idx="'+i+'">'+esc(f.call)+'</button></td><td>'+esc(f.model)+'</td><td>'+esc(f.reg||"—")+'</td><td>'+esc(f.hex)+'</td><td>'+(match.p[8]?"Ground":fmt(match.p[3]))+'</td><td>'+fmt(match.p[4])+'</td><td>'+fmt(f.n)+'</td><td>'+(match.exact?"Observed":"Interpolated")+'</td></tr>').join("")+'</tbody></table></div>'+(size<data.length?'<button id="more" class="plain">Show more</button>':"")
      for(const b of $("fleet-result").querySelectorAll("[data-idx]"))b.onclick=()=>selectTrack(list[b.dataset.idx].f,false,true)
      if($("more"))$("more").onclick=()=>{size+=80;rows()}
    }
    rows()
  }
  function modal(title,html){
    $("dialog-title").textContent=title;$("dialog-body").innerHTML=html
    if(!$("modal").open)$("modal").showModal()
  }
  const feedURL=a=>"https://api.adsb.lol/v2/point/"+airportLat(a).toFixed(2)+"/"+airportLon(a).toFixed(2)+"/80"
  function endWatch(){
    watchRevision++;watchUntil=0;clearTimeout(watchTimer)
    $("auto").textContent="Auto off";$("auto").setAttribute("aria-pressed","false")
    if(live)sound?.update(focus,current(focus)?.p,null)
  }
  function armWatch(){
    clearTimeout(watchTimer)
    if(!watchUntil)return
    if(!live||!liveStats.fresh||liveStats.saved||active!=="explore"||document.hidden){endWatch();return}
    if(Date.now()+20000>=watchUntil){endWatch();tip("Live session finished. Start Auto to keep updating.");return}
    $("auto").textContent="Stop auto";$("auto").setAttribute("aria-pressed","true")
    const rev=watchRevision
    watchTimer=setTimeout(()=>{
      if(rev!==watchRevision)return
      if(document.hidden||active!=="explore"||!live||Date.now()>=watchUntil){endWatch();return}
      if($("modal").open){armWatch();return}
      loadLive(hub,null,true)
    },20000)
  }
  function beginWatch(){
    endWatch()
    watchUntil=Date.now()+900000
    armWatch();draw()
  }
  function openHub(code="JFK",failure="",repeating=true){
    endWatch();sound?.stop()
    const route='<details class="file-option" '+(failure?'open':'')+'><summary>Open saved traffic</summary>'+
      '<p><a id="snapshot-link" target="_blank" rel="noreferrer">Open the airport feed</a> and copy the whole response. Paste it here to open one time, or keep it and reload the feed to build a replay.</p>'+
      '<textarea id="snapshot-text" autocapitalize="none" spellcheck="false" autocomplete="off" autocorrect="off" maxlength="12582912" aria-label="Paste an airport response" aria-describedby="snapshot-preview" placeholder="Paste airport JSON"></textarea>'+
      '<div class="snapshot-status" role="status" aria-atomic="true"><small id="snapshot-queue"></small><small id="snapshot-preview"></small></div>'+
      '<div class="import-actions"><button id="use-text" class="confirm" disabled>Open pasted data</button><button id="snapshot-stage" hidden>Keep for replay</button><button id="snapshot-clear" hidden>Clear all</button><button id="snapshot-open">Choose snapshot files</button></div>'+
      '<input type="file" id="snapshot-file" hidden multiple accept=".json,application/json,.txt"><small class="muted">Up to 60 responses in 24 hours · 12 MiB each · 48 MiB total</small></details>'
    const localHelp=localseed?'<p class="local-help">Browser blocked the feed? <a href="https://github.com/nazeeh111/Skyharmonic#live-on-your-computer" target="_blank" rel="noreferrer">Run the local app</a> for direct updates.</p>':""
    modal("Live flights",'<label>City, airport or code<input id="hub-code" list="airport-list" maxlength="80" autocomplete="off" value="'+esc(code)+'" placeholder="London or LHR"></label><datalist id="airport-list"></datalist>'+
      '<div id="quick-hubs"></div><p id="hub-note" class="muted"></p>'+
      '<label class="auto-check"><input id="auto-check" type="checkbox" '+(repeating?'checked':'')+'> Update every 20 seconds for 15 minutes</label>'+
      '<button id="connect" class="confirm">Get live traffic</button><p id="feed-error" role="alert" tabindex="-1" '+(failure?'':'hidden')+'>'+esc(failure)+'</p>'+
      '<small class="muted">adsb.lol · 80 nautical miles · one request per update. Only the public airport area is sent.</small>'+localHelp+route+
      '<button type="button" id="reply-example">Try a simulated replay</button>')
    $("reply-example").onclick=openReplyExample
    const input=$("hub-code")
    const check=()=>{
      const q=input.value.trim().toUpperCase(),a=airportByCode.get(q)
      const matches=q&&!a?airports.filter(r=>r.slice(0,4).some(t=>t?.toUpperCase().startsWith(q))).sort((a,b)=>Number(b[7])-Number(a[7])):[]
      const options=matches.length?matches.slice(0,5):["JFK","LHR","SFO","DXB","HND"].map(code=>airportByCode.get(code)).filter(Boolean)
      $("airport-list").innerHTML=matches.slice(0,12).map(r=>'<option value="'+esc(r[0])+'">'+esc(r[2])+'</option>').join("")
      $("quick-hubs").innerHTML=options.map(r=>'<button title="'+esc(r[2])+'" aria-pressed="'+(a===r)+'">'+esc(r[0])+'</button>').join("")
      $("quick-hubs").querySelectorAll("button").forEach((btn,i)=>btn.onclick=()=>{input.value=options[i][0];check();$("connect").focus()})
      $("hub-note").textContent=a?a[2]+" · "+a[4]:matches.length?"Choose a code above. "+matches[0][0]+" is "+matches[0][2]+".":"Try a city or a three-letter code."
      refreshPaste()
      if(a)$("snapshot-link").href=feedURL(a)
      else $("snapshot-link").removeAttribute("href")
    }
    input.oninput=check
    input.onkeydown=e=>{if(e.key==="Enter"){
      if($("connect").disabled)$("quick-hubs").querySelector("button")?.focus()
      else $("connect").click()
    }}
    $("connect").onclick=async()=>{
      const a=airportByCode.get(input.value.trim().toUpperCase())
      if(!a)return
      const wait=refreshWait()
      if(wait>0){
        $("feed-error").textContent="Wait "+wait+" s before refreshing, or open saved traffic."
        $("feed-error").hidden=false;$("feed-error").focus()
        return
      }
      const auto=$("auto-check").checked,rev=watchRevision
      $("modal").close()
      if(await loadLive(a,null,false,auto)&&auto&&rev===watchRevision)beginWatch()
    }
    const fileInput=$("snapshot-file"),paste=$("snapshot-text"),stage=$("snapshot-stage"),open=$("use-text")
    const preview=$("snapshot-preview"),queue=$("snapshot-queue"),clear=$("snapshot-clear")
    const kept=[],limit=12*1024*1024
    let total=0,reading=false,reply=null,pinned=""
    const chosen=()=>airportByCode.get(input.value.trim().toUpperCase())
    function refreshPaste(){
      const a=chosen(),count=kept.length,typed=!!paste.value.trim(),locked=!!(pinned&&pinned!==a?.[0])
      const busy=typed||count>0||reading
      $("reply-example").disabled=busy
      input.disabled=reading;paste.disabled=reading
      $("quick-hubs").querySelectorAll("button").forEach(btn=>btn.disabled=reading)
      $("snapshot-open").disabled=$("connect").disabled=!a||busy
      clear.hidden=!typed&&!count;clear.disabled=reading
      open.disabled=reading||!a||locked||(typed?!reply:!count)
      stage.disabled=reading||!a||locked||!reply||count>=60
      stage.hidden=!typed
      open.textContent=count+(reply?1:0)>1?"Open replay":"Open pasted data"
      queue.textContent=count?pinned+" · "+count+" saved here · "+utc(kept[count-1].stats.utc)+" UTC last added":""
      if(locked)preview.textContent="Return to "+pinned+" or clear these responses before switching airports."
      else if(typed&&!a)preview.textContent="Choose the matching airport above."
      else if(!typed)preview.textContent=count?"Paste another response or open what you have.":"Responses open as saved traffic. They stay in this tab."
      else if(reply)preview.textContent=stamp(reply.time)+" · "+utc(reply.time)+" UTC · "+fmt(reply.count)+" reports · saved traffic"
      else preview.textContent="Paste the complete airport JSON, up to 12 MiB."
      paste.setAttribute("aria-invalid",String(typed&&!reply))
    }
    function inspect(){
      reply=null
      if(paste.value.trim()){
        try{
          const bytes=new Blob([paste.value]).size
          if(bytes<=limit){
            const raw=JSON.parse(paste.value)
            reply={time:providerTime(raw),count:raw.ac.length,bytes}
          }
        }catch{}
      }
      refreshPaste()
    }
    function discard(){
      kept.length=0;total=0;pinned="";reply=null;paste.value=""
    }
    clear.onclick=()=>{discard();$("feed-error").hidden=true;refreshPaste();paste.focus()}
    paste.oninput=inspect
    $("modal").addEventListener("close",discard,{once:true})
    $("snapshot-open").onclick=()=>fileInput.click()
    function pasteFiles(keep){
      const raw=paste.value
      return importSnapshots(reply?[{size:reply.bytes,text:async()=>raw}]:[],keep)
    }
    open.onclick=()=>pasteFiles(false)
    stage.onclick=()=>pasteFiles(true)
    fileInput.onchange=()=>importSnapshots(Array.from(fileInput.files||[]))
    async function importSnapshots(files,keep=false){
      const a=chosen()
      if(reading||(!files.length&&!kept.length)||!a||(pinned&&a[0]!==pinned))return
      const id=++requestID
      const current=()=>id===requestID&&$("modal").open&&fileInput===$("snapshot-file")&&chosen()===a
      const problem=message=>{
        if(!current())return
        $("feed-error").textContent=message;$("feed-error").hidden=false
        $("feed-error").focus()
      }
      reading=true;refreshPaste()
      try{
        const bytes=files.reduce((n,f)=>n+f.size,0)
        if(files.length+kept.length>60||files.some(f=>!f.size||f.size>limit)||total+bytes>4*limit){
          return problem("Use up to 60 responses, each at most 12 MiB, totaling at most 48 MiB.")
        }
        const allowed=localseed?.eligibility||await get("/api/eligibility")
        const replies=[...kept]
        for(const file of files){
          const data=normalise(JSON.parse(await file.text()),allowed)
          if(!current())return
          if(data.flights.length&&!data.flights.some(f=>dist([f.points[0][2],f.points[0][1]],[a[5],a[6]])<=1.7))
            return problem("Saved traffic is outside this airport area. Select the matching airport.")
          data.stats.saved=true;data.stats.fresh=false
          if(kept.some(q=>q.stats.utc===data.stats.utc))return problem("That response time is already saved. Reload the feed for another time.")
          replies.push(data)
        }
        if(!current())return
        if(keep){
          if(replies.length>1){
            const times=replies.map(q=>q.stats.utc)
            if(Math.max(...times)-Math.min(...times)>86400)return problem("Choose responses from a single 24-hour window.")
          }
          kept.push(replies.at(-1));pinned=a[0];total+=bytes
          paste.value="";reply=null;$("feed-error").hidden=true
        }else if(replies.length===1){
          $("modal").close()
          await loadLive(a,replies[0])
        }else{
          let data
          try{data=SkyLibrary.series(replies,"saved-"+catalog.length+"-"+id,a[0],labels)}
          catch(e){return problem(e.message)}
          $("modal").close();setView("explore");stop()
          catalog.push(data.summary);dynamicFiles.set(data.summary.key,data)
          refreshPicker();await openIndex(data.summary)
          tip(data.summary.source.responses+" responses · Select a time under the map title")
        }
      }catch{
        problem("Choose an adsb.lol point response in JSON format, up to 12 MiB.")
      }finally{
        reading=false;fileInput.value=""
        if(current()){refreshPaste();if(keep&&$("feed-error").hidden)paste.focus()}
      }
    }
    check()
    if(failure)$("feed-error").focus();else input.select()
  }
  function providerTime(raw){
    const now=Number(raw?.now)/(raw?.now>1e12?1000:1)
    if(!Array.isArray(raw?.ac)||raw.ac.length>50000||typeof raw.now!=="number"||!Number.isFinite(now)||now<1e9||now>4102444800)throw Error("Unexpected snapshot.")
    return now
  }
  function normalise(raw,info=localseed.eligibility){
    const now=providerTime(raw),ac=raw.ac
    const received=Date.now()/1000,age=received-now,flights=[]
    const valid=(x,lo,hi)=>Number.isFinite(x)&&x>=lo&&x<=hi?x:null
    const modelPattern=new RegExp(info.pattern)
    for(const a of ac){
      if(!a||typeof a!=="object")continue
      const hex=String(a.hex||"").trim().toUpperCase(),model=String(a.t||"").trim().toUpperCase(),call=String(a.flight||"").trim().toUpperCase()
      const mode=info.modes.indexOf(a.type)
      if(mode<0||(a.dbFlags!==undefined&&a.dbFlags!==0)||!modelPattern.test(model)||
          !/^[A-F0-9]{6}$/.test(hex)||["000000","FFFFFF"].includes(hex)||
          !/^[A-Z]{3}[0-9][A-Z0-9]{0,4}$/.test(call)||!info.operators.includes(call.slice(0,3))||
          valid(a.lat,-90,90)==null||valid(a.lon,-180,180)==null||valid(a.seen_pos,0,90)==null)continue
      const t=now-a.seen_pos
      flights.push({id:hex+"-"+call,hex,reg:String(a.r||"").slice(0,16),name:String(a.desc||"").slice(0,64),model,call,
        t0:t,t1:t,n:1,covered:0,gaps:0,max_gap:0,
        points:[[t,a.lat,a.lon,valid(a.alt_baro,-2500,80000),valid(a.gs,0,800),valid(a.track,0,360),mode,valid(a.alt_geom,-2500,85000),a.alt_baro==="ground"]]})
    }
    return {flights,stats:{provider:"adsb.lol",utc:now,received,age_s:age,eligible:flights.length,reported:ac.length,fresh:age<=60&&age>=-5}}
  }
  function status(){
    $("live").classList.toggle("fresh",!!(live&&liveStats?.fresh))
    $("live").setAttribute("aria-pressed",String(live));$("archive").setAttribute("aria-pressed",String(!live))
    $("transport").hidden=live;$("live-bar").hidden=!live
    if(live&&liveStats){
      const ages=block.flights.map(f=>liveStats.utc-f.t1).sort((a,b)=>a-b)
      const mid=(ages.length-1)/2
      const median=ages.length?(ages[Math.floor(mid)]+ages[Math.ceil(mid)])/2:null
      $("live-summary").textContent=hub[0]+" · "+(liveStats.fresh?"":stamp(liveStats.utc)+" ")+utc(liveStats.utc)+" UTC · "+(liveStats.saved?"Saved":liveStats.fresh?"Live":"Stale")+" · "+liveStats.eligible+" eligible of "+liveStats.reported+
        (median===null?"":" · Median position age "+fixed(median,1)+" s at feed time")
    }
  }
  const refreshWait=()=>Math.max(0,Math.ceil(15-(Date.now()-lastAttempt)/1000))
  async function loadLive(a,saved=null,automatic=false,repeating=automatic){
    if(!automatic){setView("explore");stop()}
    const watchAtStart=watchRevision
    if(saved)endWatch()
    clearTimeout(watchTimer)
    const wait=refreshWait()
    if(!saved&&wait>0){armWatch();tip("Wait "+Math.ceil(wait)+" s before refreshing.",true);return false}
    if(!saved)lastAttempt=Date.now()
    const id=++requestID
    if(!automatic)tip(saved?"Opening saved snapshot…":"Requesting traffic near "+a[0]+"…",false,true)
    $("refresh").disabled=true
    try{
      let data
      if(saved)data=saved
      else if(localseed){
        const url=feedURL(a)
        const r=await fetch(url,{cache:"no-store",credentials:"omit",referrerPolicy:"no-referrer",signal:AbortSignal.timeout(15000)})
        if(!r.ok)throw Error(r.status===429?"Provider limit reached. Retry later.":"Provider returned "+r.status+".")
        data=normalise(await r.json())
      }else{
        const h={"X-Skyharmonic":"live"}
        data=await get("/api/live",{code:a[0]},{headers:h})
      }
      if(id!==requestID||(automatic&&watchAtStart!==watchRevision))return false
      if(!live){storedClock=clock;storedView=[view.x,view.y,view.width,$("area").textContent]}
      const sameFeed=live&&!saved&&!liveStats?.saved&&a[0]===hub?.[0]
      const old=sameFeed?block?.flights||[]:[]
      if(sameFeed&&data.stats.utc<liveStats.utc)throw Error("Provider returned an older snapshot.")
      const previous=new Map(old.map(f=>[f.id,f]))
      for(const f of data.flights){
        const history=previous.get(f.id)
        if(!history)continue
        // An update may revise a report or carry an earlier position.
        // Keep the provider's current values. Never copy later reports
        // into a past trail or infer a path through a repeated timestamp.
        f.latestPosition=Math.max(f.t1,history.latestPosition??history.t1)
        f.outOfOrder=f.t1<f.latestPosition
        f.points=[...history.points.filter(p=>p[0]<f.t1),...f.points].slice(-100)
        f.t0=f.points[0][0];f.n=f.points.length
        for(let i=1;i<f.n;i++){
          const p=f.points[i-1],q=f.points[i],dt=q[0]-p[0]
          f.max_gap=Math.max(f.max_gap,dt)
          if(SkyMap.canJoin(p,q))f.covered+=dt
          else f.gaps++
        }
      }
      live=true;liveStats=data.stats;hub=a;clock=liveStats.utc;block=data;trackID++
      focus=data.flights.find(f=>focus?.id===f.id)||null;follow=false;pinnedSpan=false
      if(!old.length)view.go(a[5],a[6],6)
      $("area").textContent=a[0]+" · "+(a[3]||a[4])
      status();detail();draw()
      if(!focus&&visible.length&&!automatic){
        const moving=visible.filter(r=>SkySound.parameters(r.match.p,r.f.model))
        const distance=r=>dist([r.match.p[2],r.match.p[1]],[a[5],a[6]])
        const choice=moving.sort((a,b)=>distance(a)-distance(b))[0]||visible[0]
        await selectTrack(choice.f)
      }
      if(saved)tip("Showing saved observations for "+a[0]+".")
      else if(!data.stats.fresh)tip("The feed clock is stale. Showing a saved snapshot.",true,true)
      else if(!data.flights.length)tip("The feed returned no eligible aircraft here.",false,true)
      else if(!automatic)tip("")
      if(!data.stats.fresh)endWatch()
      else if(watchUntil)armWatch()
      return !saved&&data.stats.fresh
    }catch(e){
      if(id===requestID&&(!automatic||watchAtStart===watchRevision)){
        endWatch()
        const message="Live feed unavailable. "+(live?"Last snapshot retained.":"Archive retained.")
        tip(message,true)
        if(!automatic&&!saved&&active==="explore"&&!$("modal").open){
          const reason=e.name==="TimeoutError"?"The request timed out.":e.name==="TypeError"?"The network or browser blocked the request.":e.message
          openHub(a[0],message+" "+reason,repeating)
        }else if(!saved)tip(message+" "+e.message,true)
      }
    }finally{$("refresh").disabled=false}
  }
  function returnArchive(){
    endWatch()
    requestID++;trackID++;stop();tip("")
    if(!live){setView("explore");return}
    live=false;clock=storedClock;focus=null;follow=false;pinnedSpan=false;block=null;pending=null
    view.go(...storedView.slice(0,3));$("area").textContent=storedView[3]
    status();setView("explore");detail();loadBlock(true,true)
  }
  function sources(){
    const s=index.source
    const counts=index.by_source||{}
    const day=study.report?.archive_check
    $("inventory").innerHTML='<div class="group"><h2>'+esc(s.provider)+" · "+esc(s.release)+'</h2>'+
      '<div class="study-grid"><section><h3>Local archive</h3>'+
      line("Window",stamp(index.t0)+(stamp(index.t0)===stamp(index.t1)?"":" – "+stamp(index.t1))+" UTC")+
      (s.frames?line(simulatedReplies()?"Simulated replies":"Provider replies",fmt(s.frames.length)):"")+line("Civil aircraft",fmt(index.aircraft))+line("Flight segments",fmt(index.flights))+
      line("Reports",fmt(index.positions))+line("Unsupported intervals",fmt(index.breaks))+'</section><section><h3>Report types</h3>'+
      (s.kind==="demo"||simulatedReplies()?blank("These are simulated traffic reports. Switch to Live for a provider snapshot."):Object.entries(counts).map(([k,v])=>line(k,fmt(v))).join(""))+'</section></div>'+
      '<p>'+(partial?"Partial archive. Results only cover the local extraction. ":s.kind==="archive"?"All archive files were read before filtering to listed civil services. ":"")+
      'A report count measures what reached this index. Missing aircraft, receiver outages and provider filtering can all reduce it.</p>'+
      (liveStats?line(liveStats.saved?"Saved snapshot":"Last snapshot",stamp(liveStats.utc)+" · "+utc(liveStats.utc)+" UTC")+line(liveStats.saved?"Age when opened":"Age when received",liveStats.age_s.toFixed(1)+" s")+line("Civil records",liveStats.eligible+" of "+liveStats.reported):"")+
      '</div>'+
      (day?'<section class="group"><h2>Full-day playback test · 15 Dec 2026 UTC</h2><p>This separate test indexed '+fmt(day.positions)+' positions from '+fmt(day.aircraft)+' civil-service aircraft. Supported intervals covered '+pct(day.support)+' of elapsed time inside retained segments. This excludes aircraft absent from the feed.</p>'+
      '<p>The reader opened '+fixed(day.opened/1e6)+' MB of a '+fmt(day.bytes/1e6)+' MB file and verified tracks in '+day.verified+' regions. You can <a target="_blank" rel="noreferrer" href="https://github.com/nazeeh111/Skyharmonic#index-a-real-day-locally">build the same day locally</a>. The public demo ships only simulated traffic.</p></section>':"")
  }
  function rhythm(canvas,caseData){
    const setup=SkyMap.fit(canvas)
    if(!setup)return
    const [c,w,h]=setup
    const {bins,times,z,curve}=caseData
    const dx=(w-48)/times,dy=(h-34)/bins
    const x=i=>37+i*dx,y=i=>h-24-i*dy
    c.fillStyle="#0f161b";c.fillRect(37,10,w-48,h-34)
    for(let i=0;i<bins;i++)for(let j=0;j<times;j++){
      const level=z[i*times+j]/255
      c.fillStyle="rgb("+[18+103*level,27+135*level,35+163*level].map(Math.round).join(",")+")"
      c.fillRect(x(j),y(i+1),dx+.5,dy+.5)
    }
    for(let i=0;i<=4;i++){
      const level=Math.round(caseData.low+(caseData.high-caseData.low)*i/4)
      SkyMap.label(c,String(level),31,y(bins*i/4),"#b8c1c9",11,"right")
      SkyMap.label(c,Math.round(caseData.seconds*i/4)+"s",x(times*i/4),h-8,"#b8c1c9",11,i===0?"left":i===4?"right":"center")
    }
    if($("overlay").checked){
      const path=curve.map((f,i)=>[x(i+.5),y(bins*(f-caseData.low)/(caseData.high-caseData.low))])
      SkyMap.stroke(c,path,"#75e3ce",1.5)
    }
  }
  const fixed=(x,n=1)=>x==null?"—":Number(x).toFixed(n)
  function comparePage(r){
    if(!r.replay?.length||!r.comparison)return ""
    const tr=r.replay,chosen=tr.find(x=>x.key==="uncertainty")
    const focus=r.background?.policy.uncertainty
    const data=tr.map(row=>{
      return '<tr><th scope="row">'+esc(row.label)+'</th><td>'+row.answers+' / '+row.n+'</td><td>'+fmt(row.median_m)+'</td><td>'+fmt(row.p90_m)+'</td><td>'+fixed(row.area_km2,2)+'</td><td>'+pct(row.coverage)+'</td><td>'+row.false_confident+'</td></tr>'
    }).join("")
    return '<section class="group"><h2>Which passes help?</h2><p>Each of 20 virtual sessions lasts 45 minutes. Forecasts arrive six seconds late. The first three policies can inspect three passes, including discards. The last uses every eligible pass. These opportunities were constructed around selected passages.</p>'+
      '<div class="tablebox"><table><caption>At each rule’s usual threshold, for accepted answers only</caption><thead><tr><th>Policy</th><th>Answers</th><th>Median, m</th><th>P90, m</th><th>Median area, km²</th><th>Coverage</th><th>Outside region</th></tr></thead><tbody>'+data+'</tbody></table></div>'+
      '<p>Coverage counts how often the nominal 90% region includes the virtual listener. The uncertainty rule made '+chosen.inspections+' inspections, discarded '+chosen.discards+' and had no eligible pass in '+chosen.empty+' sessions.</p>'+
      '<p class="experiment-note">With the same rule, wrong times yielded '+r.controls.wrong+' answers, swaps yielded '+r.controls.swap+' and missing tracks yielded '+r.controls.missing+'. Every answer in these controls is a false match.</p>'+
      '<div class="switcher"><h3>At matched answer rates and coverage</h3><label>Answers <select id="match-rate" aria-label="Matched answer rate">'+(r.rates||[r.comparison]).map((item,i)=>'<option value="'+i+'">'+item.uncertainty.k+' of 20 · '+pct(item.uncertainty.rate)+'</option>').join('')+'</select></label></div>'+
      '<div class="tablebox"><table><caption id="match-caption">Mean area at 90% empirical coverage</caption><thead><tr><th>Policy</th><th>Mean area, km²</th><th>Median wait, min</th><th>Median CPU, ms</th><th>All inspections</th></tr></thead><tbody id="match-rows"></tbody></table></div>'+
      '<p class="meta">This comparison uses the revealed virtual positions to align coverage. It cannot set a threshold for new sites. Wait and CPU are medians for the selected answers. Inspections count every attempt across all 20 sessions.</p></section>'+
      (focus?'<section class="group"><h2>What changes with independent traffic?</h2><p>The second simulation used a full day of real traffic, frozen before placing virtual listeners. All 32 windows count, even if no pass was eligible. Out of '+fmt(r.background.forecasts)+' forecasts, the uncertainty rule inspected '+focus.inspections+', discarded '+focus.discards+' and answered '+focus.answers+' of 32 windows. The all-pass rule answered once and missed by 8.42 km. Select G20 below to see the four decisions. No positive answer rate was shared by all four policies. The sound was simulated. The longer forecast rule answered '+(r.long_forecast?.policy.uncertainty.answers??"—")+' of the same 32 windows. Compare the two below.</p></section>':"")+
      '<section class="group"><div class="switcher"><h2>Inspect a session</h2><label>Set <select id="case-set" aria-label="Session set"><option value="V">Virtual checks</option><option value="D">Development simulation</option><option value="A">Published schedule</option>'+(focus?'<option value="G">Traffic · short forecast</option><option value="L">Traffic · long forecast</option>':"")+'</select></label><div class="jump"><button id="case-prev" class="plain" aria-label="Previous session">‹</button><select aria-label="Session" id="case-id"></select><button id="case-next" class="plain" aria-label="Next session">›</button></div></div><div id="case-result" aria-live="polite"></div><p class="meta" id="case-note"></p><p><a target="_blank" rel="noreferrer" href="https://github.com/nazeeh111/Skyharmonic/tree/main/results">Read the complete trial ledgers</a></p></section>'
  }
  function attachSessions(r){
    if(!$("case-set"))return
    const levels=r.rates||[r.comparison]
    const updateComparison=()=>{
      const i=Number($("match-rate").value)
      study.match=i
      const panel=levels[i]
      $("match-caption").textContent=panel.uncertainty.k+" of 20 virtual sessions per policy · 90% empirical coverage"
      $("match-rows").innerHTML=r.replay.map(row=>{
        const x=panel[row.key]
        return '<tr><th scope="row">'+esc(row.label)+'</th><td>'+fixed(x.mean_area_km2,3)+'</td><td>'+fixed(x.median_wait_min)+'</td><td>'+fixed(x.median_cpu_ms)+'</td><td>'+x.inspections_all+'</td></tr>'
      }).join("")
    }
    $("match-rate").value=String(study.match??levels.length-1)
    $("match-rate").onchange=updateComparison
    updateComparison()
    const category=$("case-set"),number=$("case-id")
    let series=[]
    const choose=(i)=>{
      if(!series[i])return
      number.value=String(i)
      study.caseId=i;study.set=category.value
      $("case-prev").disabled=i===0
      $("case-next").disabled=i===series.length-1
      const example=series[i]
      const rows=r.replay.map(policy=>{
        const o=example.arms[policy.key]
        const outcome=o.answer?(o.excluded?'Truth outside region':'Accepted'):o.reason
        const metrics=[["Inspected",o.inspections],["Discarded",o.discards],["Error, m",fmt(o.error_m)],["Wait, min",fixed(o.wait_s/60)],["CPU, ms",fixed(o.cpu_ms)]]
        return '<tr><th scope="row">'+esc(policy.label)+'</th><td class="'+(o.excluded?"exception":"")+'">'+esc(outcome)+'</td>'+metrics.map(([label,value])=>'<td data-label="'+esc(label)+'">'+esc(value)+'</td>').join("")+'</tr>'
      }).join("")
      const n=example.arms.uncertainty.eligible
      $("case-result").innerHTML='<div class="tablebox"><table><caption>'+esc(example.id)+' · '+n+' eligible '+(n===1?"pass":"passes")+' · simulated sound</caption><thead><tr><th>Policy</th><th>Decision</th><th>Inspected</th><th>Discarded</th><th>Error, m</th><th>Wait, min</th><th>CPU, ms</th></tr></thead><tbody>'+rows+'</tbody></table></div>'
      $("case-note").textContent=({A:"Only windows with published passages are shown. The 263 windows without uploaded clips have unknown sound. Flight geometry and listener positions are constructed.",D:"The 12 development scenarios use two virtual sites.",V:"Twenty scenarios use four virtual sites, including two new sites. They exercise the scoring process. They are not field measurements.",G:"Short forecasts on a full day of archived traffic. Sound and listeners are simulated.",L:"Long forecasts for the same 32 windows. Sound and listeners are simulated."})[category.value]
    }
    const refresh=(i=0)=>{
      series=category.value==="L"?r.long_sessions:r.sessions.filter(x=>x.id.startsWith(category.value))
      number.innerHTML=series.map((x,j)=>'<option value="'+j+'">'+esc(x.id)+'</option>').join("")
      choose(i)
    }
    category.onchange=()=>refresh()
    number.onchange=()=>choose(+number.value)
    $("case-prev").onclick=()=>choose(+number.value-1)
    $("case-next").onclick=()=>choose(+number.value+1)
    category.value=study.set||"V"
    refresh(study.caseId||0)
  }
  function figureResults(f){
    if(!f)return ""
    const c=f.controls
    return '<section class="group"><h2 id="missing-evidence">When the right track is missing</h2>'+
      '<p>We compared the middle 24 seconds of each measured frequency curve against all '+f.n+' published flight profiles at the supplied references. A low error let many alternatives through.</p>'+
      '<div class="study-grid"><section><h3>Initial rule · '+f.n+' cases</h3>'+
      line("Correct first choices",c.correct+" / "+f.n)+line("Answers with true profile removed",c.missing_answer+" / "+f.n)+line("Answers on swapped curves",c.swapped_answer+" / "+f.n)+line("Other passing profiles, median",c.median_accepted_alternatives)+
      '<p>Any answer after removing the correct profile is a false match. A stricter exploratory rule kept '+c.strict_hit+' correct choice and still returned '+c.strict_omit+' false match.</p></section>'+
      '<section><h3>Predicting the missing middle</h3>'+line("Constant tone",fixed(f.constant,2)+" Hz")+line("Without travel time",fixed(f.instantaneous,2)+" Hz")+line("With travel time",fixed(f.propagation,2)+" Hz")+
      '<p>Median prediction error for the middle fifth of each curve. Lower is better. Allowing travel time reduced error in '+f.lower+' of '+f.n+' cases.</p></section></div>'+
      '<p class="meta">We recovered '+fmt(f.points)+' plotted frequency measurements. All markers matched the 40 original frequency tables. The initial check also covered '+f.original.interior_knots+' profile points against '+f.validation.curves+' original tracks. These are published measurements, separate from waveform detection.</p></section>'
  }
  function eventPanel(arms){
    if(!arms)return ""
    return '<section class="group"><div class="switcher"><h2>How much does sound add after timing?</h2>'+
      '<label>Clock uncertainty <select id="event-clock" aria-label="Fitted arrival clock uncertainty"><option value="30">±30 seconds</option><option value="0">Exact UTC</option></select></label></div>'+
      '<p>Five candidates share a clip midpoint. The timing rule already gets the closest-approach sound arrival from the measured curve. Keep that clue fixed and change which spectral measurements it receives.</p>'+
      '<div id="event-rows"></div><p id="event-gain" aria-live="polite"></p>'+
      '<p>Correct first choices for 40 published passages, regrouped 512 times. Chance is 20%. Each group contains the answer. The missing-track check below shows the risk when that assumption fails.</p></section>'
  }
  function attachEvent(arms){
    if(!arms)return
    const clockInput=$("event-clock")
    const refresh=()=>{
      study.clock=clockInput.value
      const groups=arms[study.clock],curve=groups.curve
      const labels={clock:"Shared clock alone",event:"Event time",endpoint:"+ Endpoint estimates",speed:"+ Fitted speed",slant:"+ Fitted distance",curve:"+ Both fitted values",swap:"+ Both values swapped"}
      $("event-rows").innerHTML=Object.entries(labels).map(([key,label])=>{
        const rate=pct(groups[key].rate)
        return '<div class="event-bar '+key+'"><span>'+label+'</span><span class="bar-base"><i></i></span><b>'+rate+'</b></div>'
      }).join("")
      for(const [k,row] of Object.keys(labels).map(k=>[k,$("event-rows").querySelector("."+k+" i")])){
        row.style.width=pct(groups[k].rate)
      }
      $("event-gain").textContent="Adding speed and distance improved first choices by "+curve.gain_pp.toFixed(1)+
        " percentage points over event time. The gain was positive on "+curve.positive_days+" of the 6 source days."
    }
    clockInput.value=study.clock||"30"
    clockInput.onchange=refresh;refresh()
  }
  function pairingPanel(data){
    if(!data)return ""
    const d=data.example,n=d.places.length*d.times.length
    const panel=(id,title,count)=>'<section><h3>'+title+'</h3><p>'+fmt(count)+' combinations</p>'+
      '<canvas id="'+id+'" width="684" height="344" role="img" aria-label="'+title+', '+fmt(count)+' combinations"></canvas>'+
      '<div class="pair-ticks"><span>'+d.lo+' s</span><span>Start offset</span><span>+'+d.hi+' s</span></div></section>'
    return '<section class="group" id="pairs-study"><h2>Do the place and time fit together?</h2>'+
      '<p>One simulated pass. Each row is the same shaded map cell in both charts, ordered from east to west. Each column is one possible start second. The map and time interval together hold '+pct(d.share)+' of the fitted weight.</p>'+
      '<div class="study-grid">'+panel("pair-product","Treat them as independent",n)+
      panel("pair-observed","Keep the actual pairs",d.pairs.length)+'</div>'+
      '<label class="pair-scrub">Test a start time<input id="pairs-clock" type="range" min="'+d.lo+'" max="'+d.hi+'" value="0" step="1"></label>'+
      '<output id="pairs-read" for="pairs-clock"></output>'+
      '<p class="meta">Each chart scales to its own peak. Dark cells have zero weight. The slider tests just the shaded map cells in the example. Field accuracy is unknown.</p>'+
      '<div class="switcher"><h3>Two groups of simulations</h3><label>Cases <select id="pairs-set"><option value="701">701–712 · additional</option><option value="101">101–112 · earlier</option></select></label></div>'+
      '<div id="pairs-results" aria-live="polite"></div>'+
      '<p class="meta">The generating flight was always lower than the other candidate. Try the equal-height example to see how a missing flight can still lead to a false match.</p>'+
      '<p><a href="Skyharmonic-Match.html#pair-check">Inspect a pair</a> · <a href="Skyharmonic-Match.html#swap">Replay a false match</a> · <a href="Skyharmonic-Match.html#mirror">Equal-height flights</a> · <a href="https://github.com/nazeeh111/Skyharmonic/blob/main/docs/pair-check.md" target="_blank" rel="noreferrer">Method and ledger</a></p></section>'
  }
  function attachPairs(data){
    if(!data)return
    const d=data.example,bar=$("pairs-clock"),set=$("pairs-set")
    const product=d.places.flatMap((p,i)=>d.times.map((t,j)=>[i,j,p*t]))
    function draw(canvas,rows,column){
      const c=canvas.getContext("2d"),dx=canvas.width/d.times.length,dy=canvas.height/d.places.length
      const high=rows.reduce((v,e)=>Math.max(v,e[2]),0)
      c.fillStyle="#0e171c";c.fillRect(0,0,canvas.width,canvas.height)
      for(const [i,j,w] of rows)if(w>0){
        c.fillStyle="rgba(138,240,216,"+(.28+.72*Math.sqrt(w/high))+")"
        c.fillRect(j*dx,i*dy,dx-1,dy)
      }
      c.lineWidth=3;c.strokeStyle="#ffcf84"
      c.strokeRect(column*dx+1.5,1.5,dx-3,canvas.height-3)
    }
    function update(){
      const offset=Number(bar.value),col=offset-d.lo
      draw($("pair-product"),product,col)
      draw($("pair-observed"),d.pairs,col)
      const n=d.pairs.filter(p=>p[1]===col).length
      const value=(offset>0?"+":"")+offset+" s"
      bar.setAttribute("aria-valuetext",value)
      $("pairs-read").textContent="At "+value+", "+n+" of the "+d.places.length+" shaded cells have support."
    }
    function summary(){
      const g=data.groups[set.value],n=g.first.sessions
      const compare=(name,s)=>'<section><h3>'+name+'</h3>'+
        line("Answers",s.answers+" / "+n)+line("Median share of pairs with support",pct(s.median_supported_fraction))+
        line("Median weight in both summaries",pct(s.median_display_share))+
        line("Simulated truth in both",s.in_display+" / "+n)+'</section>'
      $("pairs-results").innerHTML='<div class="study-grid">'+compare("First pass",g.first)+compare("Two passes",g.both)+'</div>'+
        '<p class="experiment-note">The swapped clip qualified in '+g.swapped.qualified+' of '+n+' cases. The combined fit accepted '+g.swapped.answered+' of those swaps. It also accepted '+g.missing.answered+' cases with the source missing and '+g.shifted.answered+' with the wrong time.</p>'
    }
    bar.oninput=update;set.onchange=summary;update();summary()
  }
  function predictionPanel(data){
    if(!data)return ""
    return '<section class="group" id="predict-study"><div class="switcher"><h2>Can pitch recover a flight and its time?</h2>'+
      '<label>Clock uncertainty <select id="predict-clock"><option value="30">±30 seconds</option><option value="0">Exact UTC</option></select></label></div>'+
      '<p>We shifted the clock on 40 recordings. Each contest includes the paired flight and four alternatives. The reference position is already known. The test never searches for a recorder.</p>'+
      '<div class="line-ranking"><div id="order-bars"></div><div id="order-timing" aria-live="polite"></div></div>'+
      '<p id="order-limit" class="experiment-note"></p>'+
      '<details id="day-sensitivity"><summary>Inspect by recording day</summary><div class="tablebox" tabindex="0" role="region" aria-label="Ordered pitch results by source day"><table><caption>Correct first choices and clock recovery at the supplied flight</caption><thead><tr><th>Day</th><th>Files</th><th>Spectrum</th><th>Ordered</th><th>Reversed</th><th>Within 2 s</th><th>Files answered</th></tr></thead><tbody id="order-days"></tbody></table></div><p class="meta">B1–B5 informed the error measure. B6 is one later source day on the same familiar corpus. Forced ranking includes all recordings. Files answered counts unique recordings under a separate strict rule.</p></details>'+
      '<h3>What if the middle is hidden?</h3>'+
      '<p>Hold back the middle eight seconds. Track up to eight tones per frame. The right motion model should bring the frequencies back together when we remove its Doppler shift.</p>'+
      '<div id="predict-bars"></div><p class="meta">First choices out of five at known references. The same 40 recordings are regrouped 512 times. Chance is 20%.</p>'+
      '<div class="study-grid"><section><h3>Combining three sections</h3><div id="predict-meaning" aria-live="polite"></div></section>'+
      '<section><h3>When the source is missing</h3><div id="predict-controls"></div></section></div>'+
      '<p id="predict-days" class="meta"></p>'+
      '<p><a href="Skyharmonic-Match.html">Try the simulated example</a> · <a href="https://github.com/nazeeh111/Skyharmonic/blob/main/docs/clock-check.md" target="_blank" rel="noreferrer">Methods and every decision</a></p></section>'
  }
  function attachPrediction(data){
    if(!data)return
    const selector=$("predict-clock")
    const labels={peak:"Peak energy time",spectrum:"Earlier spectrum",strongest:"Strongest peak",outside:"Outer sections only",
      middle:"Middle against ends",pooled:"All three comparisons",reversed:"Middle reversed"}
    function update(){
      const s=data[selector.value],q=s.ranking_percent
      study.predictionClock=selector.value
      $("predict-bars").innerHTML=Object.entries(labels).map(([id,label])=>{
        const rate=q[id].toFixed(1)+"%"
        const style=id==="reversed"?" swap":id==="pooled"?" curve":""
        return '<div class="event-bar'+style+'"><span>'+label+'</span><span class="bar-base"><i style="width:'+rate+'"></i></span><b>'+rate+'</b></div>'
      }).join("")
      const t=s.ordered
      const rate=n=>n.toFixed(1)+"%"
      const measure=(label,percent,kind="")=>'<div class="event-bar '+kind+'"><span>'+label+'</span><span class="bar-base"><i style="width:'+rate(percent)+'"></i></span><b>'+rate(percent)+'</b></div>'
      $("order-bars").innerHTML=measure("Earlier spectrum",q.spectrum)+measure("Pitch in order",t.forced,"curve")+
        measure("Order reversed",t.reversed,"swap")+
        '<p class="meta">First choices among five. Dashed mark at 20% chance. All 512 partitions reuse the same 40 files.</p>'
      $("order-timing").innerHTML=selector.value==="30"?
        line("Supplied time within 2 s",t.initial2+" / "+t.n)+line("After fitting the paired path",t.within2+" / "+t.n)+
        line("Right path and within 2 s",rate(t.paired2))+line("Right path and within 5 s",rate(t.paired5)):
        line("Paired path supported",t.supported_files+" / "+t.n)+'<p>With the unperturbed clock supplied, there is no clock error to recover.</p>'
      $("order-limit").textContent="With abstentions, the ordered rule answered for "+t.answered_files+" of 40 recordings. "+
        fmt(t.correct)+" of "+fmt(t.answered)+" accepted choices were correct. It made "+t.omitted+" false matches with the paired path removed and "+
        t.swapped+" after swapping recordings. All correct accepted choices came from one recording."
      $("order-days").innerHTML=s.ordered_by_day.map((row,i)=>'<tr><th scope="row">B'+(i+1)+'</th>'+
        [row.n,rate(row.earlier),rate(row.forced),rate(row.reversed),selector.value==="30"?row.within2:"—",row.answered_files]
        .map(v=>'<td>'+v+'</td>').join("")+'</tr>').join("")
      const change=q.pooled-q.outside,against=q.pooled-q.reversed
      const delta=v=>Math.abs(v).toFixed(1)+" points "+(v>0?"above":"below")
      $("predict-meaning").innerHTML=line("Pooled vs outer sections",delta(change))+
        line("Pooled vs reversed middle",delta(against))+
        '<p>The multi-tone rule answered for '+s.answered_files+' of '+s.files+' recordings. It picked correctly in '+
        fmt(s.correct)+' of '+fmt(s.answered)+' answers across repeated groups. This does not measure location accuracy.</p>'
      $("predict-controls").innerHTML=line("False · source removed",fmt(s.omitted)+" / "+fmt(s.omitted_supported))+
        line("False · swapped sound",fmt(s.swapped)+" / "+fmt(s.swapped_supported))+
        line("False · two hours late",fmt(s.late)+" / "+fmt(s.late_supported))+
        '<p>Denominators count groups with a supported candidate. The acceptance threshold uses mismatched signals from other days.</p>'
      $("predict-days").textContent="Across the six recording days, the changes were "+
        s.day_delta_pp.map(v=>(v>0?"+":"")+v.toFixed(1)).join(", ")+
        " percentage points compared with the earlier spectrum search. The same 40 recordings appear below."
    }
    selector.value=study.predictionClock||"30"
    selector.onchange=update;update()
  }
  function recordingsPanel(r){
    if(!r)return ""
    const a=r.signals,c=r.counts
    return '<section class="group"><div class="switcher"><h2>Starting from the recording</h2>'+
      '<label>Clock uncertainty <select id="wave-clock" aria-label="Recording clock uncertainty"><option value="30">±30 seconds</option><option value="0">Exact UTC</option></select></label></div>'+
      '<p>A flight can leave a sliding tone in the recording. Can an automatic method pick the right track from five without being told which tone to follow?</p>'+
      '<div id="wave-bars"></div><p class="meta">First choice in a group of five. The dashed mark is chance (20%). The same 40 recordings appear in 512 groupings. A detector miss receives a random order.</p>'+
      '<div class="study-grid"><section><h3>Allowing no match</h3><div id="wave-control" aria-live="polite"></div></section>'+
      '<section><h3>How often did the detector find a tone?</h3>'+line("Full recording",a.candidate+" / "+r.n)+
      line("Middle 24 seconds",a.short_candidate+" / "+r.n)+line("Reversed recording",a.reversed+" / "+r.n)+
      line("Random phase",a.phase+" / "+r.n)+'<p>The two timing rules use either peak energy or the tone’s fitted arrival. The spectrum rule checks the middle 24 seconds against each flight directly.</p></section></div>'+
      '<p class="experiment-note">Using the publisher’s selected tones with the original tracks gave '+c.correct+' correct choices among all 40. The same rule still answered '+c.missing_answer+' times with the true track missing. With a two-hour shift, '+c.wrong_time_supported+' tracks had support and '+c.wrong_time_answer+' pairs passed.</p>'+
      '<p class="meta">Audio and tracks come from the first research release. Timing and references come from version 2. No recording or real flight path is embedded here. These checks use known references and cannot establish field accuracy.</p></section>'
  }
  function attachRecordings(r){
    if(!r)return
    const el=$("wave-clock")
    const refresh=()=>{
      study.waveClock=el.value
      const rec=r.by_clock[el.value]
      const labels={clock:"Shared midpoint",support:"Track support",peak:"Peak energy time",event:"Tone arrival time",features:"Arrival, speed, distance",spectrum:"Direct spectrum"}
      $("wave-bars").innerHTML=Object.entries(labels).map(([key,label])=>{
        const rate=pct(rec.rates[key])
        return '<div class="event-bar '+(key==="spectrum"?"curve":"")+'"><span>'+label+'</span><span class="bar-base"><i style="width:'+rate+'"></i></span><b>'+rate+'</b></div>'
      }).join("")
      const count=k=>fmt(rec[k])+" / "+fmt(rec.queries)
      $("wave-control").innerHTML=line("Answers",count("answers"))+line("Correct among answers",fmt(rec.correct)+" / "+fmt(rec.answers))+
        line("False · track removed",count("omitted"))+line("False · audio swapped",count("swapped"))+
        line("False · two hours late",fmt(rec.late)+" / "+fmt(rec.late_supported))+
        '<p>Only two recordings, both from one day, received answers. A winner must beat mismatched pairs from other days. The late test counts groups with shifted support. All counts include repeat groupings.</p>'
    }
    el.value=study.waveClock||"30";el.onchange=refresh;refresh()
  }
  function studyPage(){
    const r=study.report
    if(r&&study.rendered===r){
      study.redraw?.()
      return
    }
    if(!r){$("research").innerHTML=blank("The offline study report is not installed. See the reproduction guide.");return}
    const path=r.pathak,align=path.alignment
    const W=r.witness.fresh
    const k=path.signatures.methods
    const info=method=>'<tr><td>'+method+'</td>'+["P","W","A"].map(a=>'<td>'+W[method][a].hits+" / "+W[method][a].answers+'</td>').join("")+'</tr>'
    const curve=r.demo
    const control=comparePage(r)
    const gate=align.held_day_gate
    const signals=r.signals
    const manuscript=localseed&&window.location?.protocol==="file:"?"https://nazeeh111.github.io/Skyharmonic/output/pdf/Skyharmonic.pdf":(localseed?"output/pdf/Skyharmonic.pdf":"/output/pdf/Skyharmonic.pdf")
    $("research").innerHTML=SkyResearch.html(r)+predictionPanel(r.prediction)+pairingPanel(r.pairing)+recordingsPanel(r.recordings)+'<div class="study-grid"><section><h2>When the clock is enough</h2><p><span class="metric">'+k.traffic_time.recorded_window_hits+' / 40</span> selected windows identified by time alone</p><p>These published clips were selected around separate passes. The timestamp test compares those windows only. It cannot tell us how well the method works in continuous traffic.</p></section>'+
      '<section><h2>When five passes share a time</h2>'+
      line("Traffic and time",pct(k.traffic_time.tied_five_top1))+line("Endpoint Doppler",pct(k.MI.tied_five_top1))+line("Full-curve Doppler",pct(k.MII.tied_five_top1))+line("Full curve, swapped",pct(k.MII.tied_five_swapped_top1))+
      '<p>Correct pairings across 512 randomized groupings of published measurements. These overlapping times are simulated.</p></section></div>'+
      eventPanel(r.event)+figureResults(r.figures)+
      '<section class="group"><h2>Checks against the original track files</h2><p>'+align.association_hits+' of '+align.n+' measured ridges selected their paired trajectory in a shape-only comparison. Without the paired track, '+align.missing_track_answers+' still returned an answer. A stricter test set aside each day in turn. It answered '+gate.answers+' of '+align.n+' positive cases and still answered '+gate.missing_answers+' with the correct track removed.</p>'+
      (signals?'<p>The detector found candidate tones in '+signals.original.candidates+' of 12 anonymous waveforms, '+signals.reversed.candidates+' reversed and '+signals.random_phase.candidates+' phase-randomized versions. The preliminary subset used '+align.n_waveforms+' paired '+(align.n_waveforms===1?'waveform':'waveforms')+'. The larger 40-recording check above includes that passage.</p>':"")+'</section>'+
      (curve?'<div class="study-grid"><section><div class="line"><h2>Frequency over time</h2><label class="muted"><input id="overlay" type="checkbox" checked> Doppler curve</label></div><canvas id="spectro" aria-label="Simulated spectrogram with the estimated arrival frequency in hertz"></canvas><p>Simulated sound · Hz by seconds. The line accounts for travel time from the moving source.</p></section><section><h2>Where a pass leaves doubt</h2><canvas id="regions" aria-label="Alternative regions in a simulated 20 by 20 kilometre square"></canvas><p id="region-text"></p><div class="track-actions"><button id="first-pass" class="plain">One pass</button><button id="combined" class="plain">Two passes</button></div></section></div>':"")+
      control+
      '<section class="group"><h2 id="witness-heading">AircraftWitness controls</h2><p>Correct within 1 km / answers from 73 selected clips per arm. The original study used a wider clock allowance. We rescored the released rows.</p><div class="tablebox"><table><thead><tr><th>Method</th><th>Recorded</th><th>Wrong time</th><th>Swapped audio</th></tr></thead><tbody>'+["reference","dopplerprint","unheard","consensus"].map(info).join("")+'</tbody></table></div></section>'+
      '<section class="group"><h2 id="field-heading">Field study · awaiting enrollment</h2><p>0 of 12 development sessions and 0 of 20 blind trials completed here. No GPS accuracy claim has been established. The study workflow accepts only enrolled, consenting stationary sites and keeps all identifying material local.</p><p>Sources include <a target="_blank" rel="noreferrer" href="https://zenodo.org/records/24075029">Pathak’s 40 passages</a> and <a target="_blank" rel="noreferrer" href="https://arxiv.org/abs/2611.08791">AircraftWitness</a>.</p>'+
      (r.paper?'<a href="'+manuscript+'" target="_blank" rel="noreferrer">Open the manuscript</a>':"")+'</section>'
    attachSessions(r)
    attachRecordings(r.recordings)
    SkyResearch.attach(r,line)
    attachPrediction(r.prediction)
    attachPairs(r.pairing)
    const sections=[
      ["bench-size","Benchmarks"],["exchange-cohort","Swap sounds"],["pitch-budget","Pitch limits"],["learn-day","Missing flights"],["spectrum-method","Spectrum"],["finite-setting","Grid limits"],["proof-set","Proof checks"],["choice-policy","Pass selection"],["assign-measure","Site and time"],
      ["predict-clock","Flight and clock"],["pairs-clock","Place and time"],["wave-clock","Recordings"],["event-clock","Timing"],["missing-evidence","Missing tracks"],
      ["spectro","Spectrogram"],["match-rate","Policy comparison"],["case-set","Sessions"],
      ["witness-heading","AircraftWitness"],["field-heading","Field protocol"]
    ].filter(([id])=>$(id))
    const jumps=$("study-jump")
    jumps.innerHTML='<option disabled value="">Jump to a section</option>'+sections.map(([id,label])=>'<option value="'+id+'">'+label+'</option>').join("")
    jumps.value=""
    jumps.onchange=()=>{
      SkyResearch.jumpTo(jumps.value)
      const el=$(jumps.value)
      if(!el)return
      const target=el.closest(".group")||el.closest(".study-grid")||el
      target.tabIndex=-1
      // Keep the global toolbar and navigation fixed on small screens.
      const pane=$("study"),bar=pane.querySelector(".study-nav")
      const dy=target.getBoundingClientRect().top-pane.getBoundingClientRect().top
      pane.scrollTop+=dy-bar.getBoundingClientRect().height-8
      target.focus({preventScroll:true})
      jumps.value=""
    }
    $("study-top").onclick=()=>{$("study").scrollTop=0;jumps.focus({preventScroll:true})}
    $("study-paper").hidden=!r.paper
    if(r.paper)$("study-paper").href=manuscript
    attachEvent(r.event)
    for(const el of $("research").querySelectorAll(".tablebox")){
      if(el.scrollWidth>el.clientWidth){el.tabIndex=0;el.setAttribute("role","region");el.setAttribute("aria-label","Scrollable comparison table")}
    }
    if(curve){
      const redraw=()=>{study.overlay=$("overlay").checked;rhythm($("spectro"),curve)}
      $("overlay").checked=study.overlay??true
      const show=k=>{
        study.passes=k
        const set=curve.regions[k],el=$("regions"),setup=SkyMap.fit(el)
        if(!setup)return
        const [c,w,h]=setup
        const side=Math.min(w-54,h-8),dx=(w-side)/2,d=side/set.n
        c.fillStyle="#1b242a";c.fillRect(dx,2,side,side)
        for(let i=0;i<set.values.length;i++)if(set.values[i]){
          c.fillStyle="rgba(117,227,206,"+(.25+.75*set.values[i]/255)+")"
          c.fillRect(dx+i%set.n*d,2+side-(Math.floor(i/set.n)+1)*d,d+.4,d+.4)
        }
        c.strokeStyle="#637682";c.strokeRect(dx,2,side,side)
        const x=dx+curve.truth[0]*side,y=2+(1-curve.truth[1])*side
        SkyMap.stroke(c,[[x-4,y],[x+4,y]],"#fff",1.5)
        SkyMap.stroke(c,[[x,y-4],[x,y+4]],"#fff",1.5)
        $("region-text").textContent=set.area+" km² in the 90% region · simulated 20 km square. The cross marks the virtual listener."
        $("first-pass").disabled=k===0;$("combined").disabled=k===1
      }
      $("overlay").onchange=redraw;$("first-pass").onclick=()=>show(0);$("combined").onclick=()=>show(1)
      study.redraw=()=>{redraw();show(study.passes??0)}
      study.redraw()
    }
    study.rendered=r
  }
  function refreshPicker(){
    $("day").innerHTML=catalog.map((r,i)=>'<option value="'+esc(r.key)+'">'+esc(r.key==="reply-example"?"Simulated replies":r.source.kind==="demo"?"Offline example":(r.source.kind==="snapshot"?"Saved · ":"")+stamp(r.t0)+(r.key.startsWith("disk-")?" · local "+i:r.key.startsWith("saved-")?" · "+r.source.release.slice(0,3)+" #"+i:""))+'</option>').join("")
    $("day").disabled=catalog.length===1
    if(index)$("day").value=index.key
  }
  async function addLocal(file){
    setView("explore");stop();tip("Checking the archive directory…",false,true)
    try{
      const data=await SkyLibrary.open(file)
      if(!dynamicFiles.has(data.summary.key)){
        catalog.push(data.summary);dynamicFiles.set(data.summary.key,data)
      }
      refreshPicker()
      booting=true;await openIndex(data.summary)
      tip("Opened "+fmt(data.summary.positions)+" local observations")
    }catch(e){tip("Couldn’t open that archive. "+e.message,true,true)}
  }
  function setupControls(){
    $("open-file").onclick=()=>$("disk-file").click()
    $("disk-file").onchange=async e=>{const f=e.target.files[0];if(f)await addLocal(f);e.target.value=""}
    document.querySelectorAll("#rail [data-view]").forEach(b=>b.onclick=()=>setView(b.dataset.view))
    document.querySelectorAll(".return").forEach(b=>b.onclick=()=>setView("explore"))
    $("capture-picker").onchange=e=>e.target.value===""?undefined:goReply(Number(e.target.value))
    $("reply-back").onclick=()=>stepReply(-1)
    $("reply-next").onclick=()=>stepReply(1)
    $("reply-info").onclick=()=>compareReply()
    $("archive").onclick=()=>{sound?.stop();returnArchive()}
    $("live").onclick=()=>openHub(hub?.[0])
    $("refresh").onclick=()=>loadLive(hub)
    $("auto").onclick=()=>{
      if(watchUntil){endWatch();tip("Auto updates stopped.");return}
      if(!liveStats?.fresh||liveStats?.saved){openHub(hub[0]);return}
      beginWatch();tip("Updating every 20 seconds for 15 minutes.")
    }
    $("choose-hub").onclick=()=>openHub(hub?.[0])
    $("play").onclick=()=>playing?stop():play()
    $("back").onclick=()=>seek(clock-60)
    $("next").onclick=()=>seek(clock+60)
    $("time").onfocus=e=>{stop();e.target.select()}
    $("time").onkeydown=e=>{
      if(e.key==="Escape"||e.key==="Enter"){
        e.stopPropagation();e.preventDefault()
        if(e.key==="Escape")e.target.value=utc(clock)
        e.target.blur()
      }
    }
    $("time").onchange=e=>{
      const match=/^([01]?\d|2[0-3]):?([0-5]\d)(?::?([0-5]\d))?$/.exec(e.target.value.trim())
      if(!match){tip("Use 24-hour UTC, such as 16:17:30 or 161730.",true);e.target.value=utc(clock);return}
      const [hh,mm,ss=0]=match.slice(1).map(x=>Number(x||0))
      let at=86400*Math.floor(index.t0/86400)+3600*hh+60*mm+ss
      if(at<index.t0&&at+86400<=index.t1)at+=86400
      if(at<index.t0||at>index.t1)tip("That time falls outside the local window. Showing its nearest edge.")
      seek(at,true)
    }
    $("time").onblur=()=>{$("time").value=utc(clock)}
    $("seek").oninput=e=>seek(+e.target.value)
    $("rate").onchange=e=>rate=+e.target.value
    $("span").onclick=toggleRange
    $("zoom-in").onclick=()=>view.zoom(.6);$("zoom-out").onclick=()=>view.zoom(1/.6)
    $("world").onclick=()=>selectRegion(0,0,360,"World traffic")
    $("recenter").onclick=center
    $("unselect").onclick=()=>selectTrack(null)
    $("show-all").onclick=()=>setView("fleet")
    $("query").oninput=search;$("query").onfocus=()=>{if($("matches").hidden)search()}
    $("query").onkeydown=e=>{
      if(e.key==="Enter"||e.key==="ArrowDown"){
        const btn=$("matches").querySelector("button")
        if(!btn||$("matches").hidden)return
        e.preventDefault();if(e.key==="Enter")btn.click();else btn.focus()
      }
    }
    $("filter").oninput=table;$("alt-filter").onchange=table;$("sort").onchange=table
    $("dismiss").onclick=()=>$("modal").close()
    $("help").onclick=()=>modal("Explore the sky",
      '<p>Search for an airport like JFK or SIN, an aircraft type like A320, or the callsign shown on a flight. Select a row or aircraft to open the full track.</p>'+
      '<p><b>Hear flight</b> plays a 10-second stereo illustration based on speed, height and heading. With Auto on, <b>Hear live</b> instead follows each selected flight report relative to the public airport. The listening point is imaginary. Time is compressed and loudness normalized. <b>Local mic</b> shows ambient frequency levels with permission. It never identifies a plane.</p>'+
      '<p><b>Sound arrival</b> in Track detail estimates travel time to a virtual public airport. A continuous segment lets you hear a fixed tone shift along the reported path. A single position gives timing only. The exercise uses no recording.</p>'+
      '<p>Use the folder to open an indexed .sky archive from disk. Isolate track hides other flights. Amber marks breaks on the isolated time strip. Inspect gap moves to a break, and Resume goes to its next report. A filled plane marks a report. A hollow plane is between two reports. Bright trails show earlier observations. Dashes show later archive history. Pan by dragging, or use two fingers to zoom.</p>'+
      line("Focus search","/")+line("Play or pause","Space")+line("Move one minute","[ or ]")+line("Pan the focused map","Arrow keys")+line("Zoom","− or +")+line("Close selection","Esc")+
      '<p>In Live, choose <b>Try a simulated replay</b> to see five replies. Step with the arrows beside the time, then choose <b>What changed?</b> to compare two replies. The timeline between replies can interpolate.</p>'+
      '<p>Live refreshes a public airport area every 20 seconds while Auto is on. Stop Auto or leave the tab to pause updates. No coverage or navigation guarantee.</p>')
    document.addEventListener("pointerdown",e=>{if(!e.target.closest(".finder"))closeSearch()})
    document.addEventListener("keydown",e=>{
      if($("modal").open||e.ctrlKey||e.altKey||e.metaKey)return
      if(e.key==="Escape"){
        if(!$("matches").hidden){e.preventDefault();$("query").focus();closeSearch()}
        else if(active!=="explore"){setView("explore");$("chart").focus()}
        else if(focus)selectTrack(null)
        return
      }
      if(["INPUT","SELECT","TEXTAREA","BUTTON"].includes(e.target.tagName))return
      if(e.key==="/"){e.preventDefault();$("query").focus();return}
      if(active==="explore"&&!live&&[" ","[","]"].includes(e.key)){
        e.preventDefault();if(e.key===" ")playing?stop():play()
        else seek(clock+(e.key==="["?-60:60))
      }
    })
    $("day").onchange=e=>openIndex(catalog.find(i=>i.key===e.target.value))
    document.addEventListener("visibilitychange",()=>{if(document.hidden){stop();endWatch()}})
    window.addEventListener("pagehide",endWatch)
    window.addEventListener("resize",()=>{
      if(active==="study")study.redraw?.()
      if(active==="explore"){setRange();draw();if(!live)loadBlock(false,true)}
    })
    setInterval(()=>{
      if(!live||liveStats?.saved||!liveStats?.fresh)return
      const age=Date.now()/1000-liveStats.utc
      if(age>60||age< -5){
        endWatch();liveStats.fresh=false;status();draw()
        tip(age>60?"Last snapshot is over a minute old. Refresh to check for new data.":"Feed time is ahead of the device clock. Check the clock and refresh.",false,true)
      }else if(active==="explore"&&focus){
        const row=current(focus)
        if(row&&$("timing"))$("timing").innerHTML=pointTiming(row)
        if(!canHearNow(row))sound?.update(focus,row?.p,null)
      }
    },5000)
  }
  async function openIndex(info){
    endWatch();sound?.stop()
    stop();requestID++;trackID++;searchID++
    index=info;focus=null;follow=false;pending=null;cacheNext=null;block=null;pinnedSpan=false;live=false
    partial=!!info.source.member_limit
    frameTimes=new Map((info.source.frames||[]).map(([ts,pairs])=>[ts,new Map(pairs)]))
    replyTimes=[...frameTimes.keys()]
    $("capture-picker").setAttribute("aria-label",simulatedReplies()?"Simulated response":"Saved provider snapshot")
    $("capture-picker").innerHTML='<option value="" disabled>Timeline</option>'+
      replyTimes.map((ts,i)=>'<option value="'+ts+'">#'+(i+1)+' · '+(stamp(info.t0)===stamp(info.t1)?'':iso(ts).slice(5,10)+' ')+captureTime(ts)+' UTC</option>').join("")
    clock=frameTimes.size?replyTimes.at(-1):info.source.kind==="snapshot"?info.t1:info.preferred??info.t0+(info.t1-info.t0)*(info.source.kind==="demo"?.5:.6875)
    if(booting&&!frameTimes.size){
      const start=info.start||[-74.05,40.7,info.source.kind==="demo"?13:partial?30:9,"New York"]
      view.go(...start);$("area").textContent=start[3];booting=false
    }
    $("day").value=info.key
    $("day").disabled=catalog.length===1
    status();detail();setRange();draw()
    const disk=dynamicFiles.get(info.key)
    if(disk?.find?.prepare){
      // Yield between chunks and cancel stale warm-ups. A query before
      // completion still scans the full segment list in the same order.
      let until=0
      const pause=()=>{
        if(index!==info||live)return false
        if(performance.now()<until)return true
        return new Promise(resolve=>{
          const next=()=>{until=performance.now()+6;resolve(index===info&&!live)}
          if(window.requestIdleCallback)window.requestIdleCallback(next,{timeout:180})
          else setTimeout(next,5)
        })
      }
      disk.find.prepare(pause).catch(()=>{})
    }
    if(frameTimes.size){
      booting=false
      await centerCapture()
    }else await loadBlock(true,true)
  }
  const simulatedReplies=()=>index?.key==="reply-example"
  const captureTime=t=>iso(t).slice(11,Number.isInteger(t)?19:23)
  function replyState(){
    const state=SkyReplies.locate(replyTimes,clock)
    const exact=state.current>=0
    $("reply-back").disabled=state.before===null
    $("reply-next").disabled=state.after===null
    $("reply-info").disabled=!exact
    const text=!exact?(state.before===null?"Before first reply":"Between replies"):
      state.current===0?"Inspect first reply":"What changed?"
    if($("reply-info").textContent!==text)$("reply-info").textContent=text
    const label=exact?"Reply "+(state.current+1)+" of "+replyTimes.length+" · "+fmt(frameTimes.get(clock).size)+" reported":text
    if($("reply-status").textContent!==label)$("reply-status").textContent=label
    $("capture-picker").title=exact?stamp(clock)+" · "+captureTime(clock)+" UTC":text
    $("capture-picker").value=exact?String(clock):""
  }
  async function goReply(t){
    if(live||!frameTimes.has(t))return
    if(pinnedSpan){pinnedSpan=false;block=null;setRange()}
    follow=false;trackID++
    seek(t,true)
    clearTimeout(delayedMove)
    await centerCapture(true)
  }
  function stepReply(dir){
    const state=SkyReplies.locate(replyTimes,clock)
    return goReply(dir<0?state.before:state.after)
  }
  function compareReply(pressed=""){
    if(live||!frameTimes.has(clock))return
    stop()
    const {current:i,before,after}=SkyReplies.locate(replyTimes,clock)
    const previous=frameTimes.get(before),frame=frameTimes.get(clock)
    const v=SkyReplies.compare(previous,frame,clock)
    const older=SkyReplies.largestReversal(previous,frame)
    const cell=(label,value,cls="")=>'<div class="'+cls+'"><dt>'+label+'</dt><dd>'+esc(value)+'</dd></div>'
    const start=simulatedReplies()?"Simulated":"Saved"
    const label=start+" reply "+(i+1)+" of "+replyTimes.length+" · "+stamp(clock)+" · "+captureTime(clock)+" UTC"
    const difference=before===null?"There is no earlier reply in this set.":
      Number((clock-before).toFixed(3))+" s after the previous reply."
    const warning=!v.count?"No eligible reports in this reply. The sky may still be busy.":
      v.older?"The largest change backward was a position "+SkyReplies.change(previous,frame,older)+" than before.":
      v.missing?"Some tracks in the previous reply are missing here.":""
    modal(before===null?"First response":"What changed?",
      '<p class="reply-intro" id="reply-current" role="status">'+esc(label)+'</p>'+
      '<p>'+esc(difference)+' Counts include all eligible tracks, even outside the map.</p>'+
      '<dl class="reply-summary">'+cell("Present now",fmt(v.count))+
      cell("Median position age",v.median===null?"—":fixed(v.median,1)+" s")+
      (before===null?"":cell("New to this reply",fmt(v.added))+cell("Missing now",fmt(v.missing),v.missing?"absent":"")+
      cell("Newer position",fmt(v.newer))+cell("Repeated time",fmt(v.repeated))+
      cell("Older position",fmt(v.older),v.older?"late":"")+cell("Present in both",fmt(v.count-v.added)))+
      '</dl>'+(warning?'<p class="reply-tip">'+esc(warning)+'</p>':"")+
      (older===null?"":'<button id="reply-older">Inspect older position</button>')+
      '<p class="muted">Compare position timestamps for the same track in adjacent replies. A missing track alone cannot confirm a departure. The map can interpolate between replies.</p>'+
      '<div class="reply-step"><button id="reply-prev-detail" '+(before===null?"disabled":"")+'>Previous reply</button>'+
      '<button id="reply-next-detail" '+(after===null?"disabled":"")+'>Next reply</button></div>')
    const prev=$("reply-prev-detail"),next=$("reply-next-detail")
    const move=async(dir,el)=>{
      if(el.disabled)return
      const from=index
      prev.disabled=next.disabled=true
      if($("reply-older"))$("reply-older").disabled=true
      await stepReply(dir)
      if($("modal").open&&$("reply-prev-detail")===prev&&from===index)compareReply(dir<0?"prev":"next")
    }
    if(older!==null)$("reply-older").onclick=async()=>{
      if(live||frame!==frameTimes.get(clock))return
      $("modal").close()
      const chosen=++trackID
      try{
        const f=await api("track",{id:older})
        if(live||frame!==frameTimes.get(clock)||chosen!==trackID)return
        if(!current(f))throw Error()
        focus=f;follow=false;pinnedSpan=false;setRange();detail();center()
        $("chart").focus({preventScroll:true})
        $("inspector").scrollTop=0
        tip("Selected report · "+SkyReplies.change(previous,frame,older)+" than in the previous reply.")
      }catch{
        if(chosen===trackID)tip("Couldn’t inspect this report.",true)
      }
    }
    prev.onclick=()=>move(-1,prev)
    next.onclick=()=>move(1,next)
    if(pressed){
      const chosen=pressed==="prev"?prev:next
      const target=chosen.disabled?(pressed==="prev"?next:prev):chosen
      if(!target.disabled)target.focus({preventScroll:true})
    }
  }
  async function openReplyExample(){
    if($("modal").open)$("modal").close()
    endWatch();stop();sound?.stop()
    setView("explore")
    const key="reply-example"
    let sample=dynamicFiles.get(key)
    if(!sample){
      sample=SkyLibrary.series(SkyReplies.example(),key,"Demo",labels)
      Object.assign(sample.summary.source,{provider:"Skyharmonic simulation",release:"Five simulated replies",license:"Generated example"})
      dynamicFiles.set(key,sample);catalog.push(sample.summary);refreshPicker()
    }
    await openIndex(sample.summary)
    if(!live&&simulatedReplies())$("reply-info").focus({preventScroll:true})
  }
  async function centerCapture(retain=false){
    const frame=frameTimes.get(clock)
    if(!frame||live||pinnedSpan)return
    // A saved flight may be on any continent. Start from an eligible report
    // and retain empty responses even if no nearby aircraft were observed.
    const id=++requestID
    const selected=retain&&focus
    try{
      if(frame.size){
        const f=selected&&frame.has(selected.id)?selected:await api("track",{id:frame.keys().next().value})
        if(id!==requestID||frame!==frameTimes.get(clock)||live)return
        const p=current(f)?.p
        if(!p)throw Error("Missing saved report")
        view.go(p[2],p[1],simulatedReplies()?2.4:11)
      }
      follow=false
      $("area").textContent=frame.size?(simulatedReplies()?"Simulated replies":"Saved traffic"):"Empty response"
      await loadBlock(!selected,true)
    }catch{
      if(id===requestID)tip("Couldn’t read the saved response.",true)
    }
  }
  async function boot(){
    if(typeof localseed==="string"){
      $("count").textContent="Opening map and timeline…"
      localseed=await SkyLibrary.unpack(localseed)
      delete window.SKY_START
    }
    if(localseed){
      atlas=localseed.atlas;airports=localseed.airports;catalog=[localseed.data.summary]
      dynamicFiles.set(catalog[0].key,localseed.data);study.report=localseed.report
    }else{
      ;[atlas,airports,catalog]=await Promise.all([get("/assets/atlas.json"),get("/assets/airports.json"),get("/api/index")])
      study.report=await get("/results/study.json").catch(()=>null)
    }
    if(!catalog.length)throw Error("No index was loaded.")
    airportByCode=new Map(airports.map(a=>[a[0],a]))
    view=new MapView($("chart"),atlas,airports,{
      pick:f=>selectTrack(f),move:mapMove,hover,
      scale:(km,pixels)=>{$("scale").style.setProperty("--ruler",pixels+"px");$("scale").textContent=km+" km"}
    })
    refreshPicker()
    setupControls()
    sound=SkySound.create({element:$,notify:tip,redraw:()=>{
      const target=visible.find(x=>SkySound.parameters(x.match.p,x.f.model))
      if(target)selectTrack(target.f)
      else tip("No airborne flight with speed and height in view. Try a wider map or a different time.")
    },consent:start=>{
      modal("Listen locally",'<p>See the frequencies around you alongside the map. The microphone cannot tell which plane made a sound.</p>'+
        '<p>Use only at your own fixed site with permission from everyone present. Keep conversations out of range.</p>'+
        '<p>Sound stays on this device. No recording, upload or location lookup. The mic stops after 15 minutes or when you leave the map.</p>'+
        '<label class="auto-check"><input id="mic-audio" type="checkbox"> I’m wearing headphones. Play mic audio too.</label>'+
        '<small class="muted">Off by default. Start with low volume. Stop before unplugging to avoid feedback.</small>'+
        '<button id="mic-start" class="confirm">I have permission · Start mic</button><button id="mic-back">Cancel</button>')
      $("mic-start").onclick=()=>{const output=$("mic-audio").checked;$("modal").close();start(output)}
      $("mic-back").onclick=()=>$("modal").close()
    }})
    $("mic").disabled=false
    await openIndex(catalog[0])
    if(window.location.hash==="#live")openHub()
    if(window.location.hash==="#replies")await openReplyExample()
    if(window.location.hash==="#arrival"&&index.source.kind==="demo"){
      // Pick an audible example only in the simulated library. Opening
      // this view never starts sound, a microphone or a feed request.
      let best=null,change=-1
      for(const {f,match} of visible){
        if(!SkyArrival.usable(match.p))continue
        const [a]=SkyArrival.choices(match.p,airports)
        if(!a)continue
        const v=SkyArrival.prepare(f.points,match.p,a)
        if(!v?.duration)continue
        const delta=Math.abs(SkyArrival.sample(v,0).pitch-SkyArrival.sample(v,v.duration).pitch)
        if(delta>change){change=delta;best=f}
      }
      if(best)await selectTrack(best)
      if($("arrival-open")&&!$("arrival-open").hidden)$("arrival-open").click()
    }
    const studies={"#benchmarks":"bench-size","#exchange":"exchange-cohort","#lineup":"exchange-cohort","#prediction":"predict-clock","#pairs":"pairs-clock","#allowance":"pitch-budget",
      "#learning":"learn-day","#spectrum":"spectrum-method","#finite":"finite-setting","#proofs":"proof-set","#choice":"choice-policy","#assignment":"assign-measure"}
    function openStudy(){
      if(!Object.hasOwn(studies,window.location.hash)||$("modal").open)return
      setView("study")
      const section=studies[window.location.hash]
      if(section==="exchange-cohort"&&$("exchange-all"))$(window.location.hash==="#lineup"?"exchange-all":"exchange-two").click()
      if($(section)){$("study-jump").value=section;$("study-jump").onchange()}
    }
    window.addEventListener("hashchange",openStudy)
    openStudy()
    if(document.fonts)document.fonts.ready.then(()=>{view.cacheKey="";draw()})
    if(window.SKY_TEST_READY)window.SKY_TEST_READY({addLocal,view,selectTrack,normalise,loadBlock,seek,draw,go:setView,api,clock:()=>clock,focus:()=>focus,onscreen:()=>visible})
  }
  boot().catch(e=>{tip("Couldn’t load the local library. "+e.message,true,true);$("count").textContent="No archive loaded";console.error(e)})
})()
