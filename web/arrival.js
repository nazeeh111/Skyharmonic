/* A public airport is the only virtual listener. This module has no
   recording, microphone, geolocation, clock lookup or network interface.
   Model pitch is illustrative, never an acoustic observation. */
const SkyArrival=(()=>{
  "use strict"
  const speed=340,carrier=219,rate=12000,rad=Math.PI/180,earth=6371008.8
  const clamp=(v,a,b)=>Math.max(a,Math.min(b,v))
  function horizontal(p,a){
    const lat=p[1]*rad,ref=a[6]*rad,d=(p[2]-a[5])*rad
    const u=Math.cos(lat)*Math.sin(d)
    const v=Math.cos(ref)*Math.sin(lat)-Math.sin(ref)*Math.cos(lat)*Math.cos(d)
    const w=Math.sin(ref)*Math.sin(lat)+Math.cos(ref)*Math.cos(lat)*Math.cos(d)
    const norm=Math.hypot(u,v),r=earth*Math.atan2(norm,w)
    return {x:norm?r*u/norm:0,y:norm?r*v/norm:0,r}
  }
  function choices(p,airports,hub){
    if(hub)return [hub]
    return airports.map(a=>[a,horizontal(p,a).r]).filter(([,r])=>r<=160000)
      .sort((a,b)=>a[1]-b[1]).slice(0,6).map(([a])=>a)
  }
  const altitude=p=>p?.[7]??p?.[3]
  function usable(p){
    return !!p&&!p[8]&&Number.isFinite(altitude(p))&&altitude(p)>0&&altitude(p)<=60000&&
      Number.isFinite(p[0])&&Number.isFinite(p[1])&&Number.isFinite(p[2])
  }
  function project(p,airport,base){
    if(!usable(p))return null
    const {x,y,r}=horizontal(p,airport)
    const z=altitude(p)*.3048
    if(r>170000)return null
    const t=p[0]-base,range=Math.hypot(x,y,z)
    return {t,x,y,z,range,arrival:t+range/speed,geometric:p[7]!=null}
  }
  function segment(prev,next,a,b){
    if(!a||!b||!SkyMap.canJoin(prev,next)||a.geometric!==b.geometric)return null
    const dt=b.t-a.t,u=(b.x-a.x)/dt,v=(b.y-a.y)/dt,w=(b.z-a.z)/dt
    const v2=u*u+v*v+w*w
    if(v2>313*313||v2<20*20||b.arrival<=a.arrival)return null
    return {a,b,u,v,w,v2}
  }
  // Retarded time on each observed segment. Work near the chosen
  // observation to avoid a large phase argument at Unix timestamps.
  function at(s,t){
    const dt=t-s.a.t,x=s.a.x+s.u*dt,y=s.a.y+s.v*dt,z=s.a.z+s.w*dt
    const dot=x*s.u+y*s.v+z*s.w,r2=x*x+y*y+z*z,den=speed*speed-s.v2
    const discr=Math.sqrt(dot*dot+den*r2)
    const delay=(discr-dot)/den
    return {emission:t-delay,arrival:t,range:speed*delay,delay,
      pitch:carrier*speed*speed*delay/discr,east:x-s.u*delay,north:y-s.v*delay,
      gap:s.b.t-s.a.t}
  }
  function prepare(points,point,airport){
    if(!usable(point))return null
    const base=point[0]
    const anchor=project(point,airport,base)
    if(!anchor)return null
    const single={base,geometric:anchor.geometric,duration:0,marker:0,
      sample:{emission:0,arrival:anchor.arrival,range:anchor.range,delay:anchor.arrival,pitch:null}}
    let run=[],found=null,prior=null
    for(const [i,p] of points.entries()){
      if(p[0]<base-360)continue
      if(p[0]>base+360)break
      const q=project(p,airport,base)
      const s=prior?segment(points[i-1],p,prior,q):null
      prior=q
      if(!s){
        if(found)break
        run=[];continue
      }
      run.push(s)
      if(!found&&s.a.t<=0&&s.b.t>=0)found=s
    }
    if(!found)return single
    const k=-found.a.t
    const marker=Math.hypot(found.a.x+k*found.u,found.a.y+k*found.v,found.a.z+k*found.w)/speed
    const end=Math.min(run.at(-1).b.arrival,Math.max(run[0].a.arrival+24,marker+12))
    const start=Math.max(run[0].a.arrival,end-24)
    const duration=end-start
    if(duration<2)return single
    const route=run.filter(s=>s.b.arrival>start&&s.a.arrival<end)
    return {base,start,duration,route,marker:clamp(marker-start,0,duration),geometric:found.a.geometric}
  }
  function sample(d,t){
    if(!d.duration)return d.sample
    const time=d.start+clamp(t,0,d.duration)
    const seg=d.route.find(s=>s.b.arrival>=time)||d.route.at(-1)
    return at(seg,time)
  }
  function render(d,left,right){
    if(!d?.duration||left.length!==right.length||left.length!==Math.floor(d.duration*rate))
      throw Error("Missing continuous track.")
    let n=0
    const times=[]
    for(let j=0;j<=200;j++)times.push(sample(d,d.duration*j/200).range)
    const closest=Math.min(...times)
    for(let i=0;i<left.length;i++){
      const t=d.start+i/rate
      while(n+1<d.route.length&&t>d.route[n].b.arrival)n++
      const m=at(d.route[n],t)
      const pan=(1+clamp(m.east/m.range,-1,1))*Math.PI/4
      const fade=Math.min(1,i/(rate*.09),(left.length-i-1)/(rate*.09))
      const pressure=.22*fade*fade*Math.min(1,closest/m.range)*Math.sin(2*Math.PI*carrier*m.emission)
      left[i]=pressure*Math.cos(pan);right[i]=pressure*Math.sin(pan)
    }
  }
  const body=`<section id="arrival-panel">
    <p id="arrival-summary"></p>
    <label for="arrival-airport">Virtual airport listener</label>
    <select id="arrival-airport"></select>
    <div id="arrival-facts">
      <div><span>Leaves aircraft</span><strong id="arrival-from"></strong></div>
      <div><span>Travel time</span><strong id="arrival-delay"></strong></div>
      <div><span>At airport</span><strong id="arrival-to"></strong></div>
    </div>
    <div id="arrival-player">
     <canvas id="arrival-plot" role="img" width="1160" height="344" aria-label="Modelled arrival pitch in hertz"></canvas>
     <input id="arrival-cursor" type="range" min="0" step="0.02" aria-label="Received sound time">
     <div class="line"><span>0 s</span><span>Time at the airport</span><span id="arrival-end"></span></div>
     <p id="arrival-tone"></p>
     <div id="arrival-actions">
      <button type="button" id="arrival-play" class="confirm" aria-pressed="false">Play track</button>
      <button type="button" id="arrival-mark">Selected instant</button>
      <label>Volume<input type="range" id="arrival-volume" min="0" max="100" step="1" value="32"></label>
     </div>
    </div>
    <p id="arrival-support"></p>
    <p id="arrival-warning" role="status"></p>
    <details><summary>What am I hearing?</summary>
     <p>A steady 219 Hz tone follows the selected flight path at actual elapsed speed. Its pitch shifts with radial motion. Stereo places east on the right. Loudness is normalized for this illustration.</p>
     <p>The virtual listener is at sea level at the airport. This model assumes flat terrain and 340 m/s sound speed. Reports can arrive late. Actual engine sound, weather, airport elevation and obstacles can change what reaches the ground. No airport audio or microphone is used.</p>
    </details>
   </section>`
  function chart(el,d,marker){
    const c=el.getContext("2d"),w=el.width,h=el.height
    const path=Array.from({length:301},(_,i)=>sample(d,d.duration*i/300).pitch)
    const lo=Math.min(carrier-10,...path)-4,hi=Math.max(carrier+10,...path)+4
    const X=v=>124+(w-148)*v,Y=v=>28+(h-57)*(hi-v)/(hi-lo)
    const line=(x,y,u,v,color,width,dash=[])=>{
      c.beginPath();c.moveTo(x,y);c.lineTo(u,v);c.lineWidth=width
      c.strokeStyle=color;c.setLineDash(dash);c.stroke();c.setLineDash([])
    }
    c.fillStyle="#0b1821";c.fillRect(0,0,w,h)
    c.font="500 30px 'Public Sans',sans-serif";c.textBaseline="middle"
    for(const v of [lo,hi]){
      c.fillStyle="#c1d2dd";c.fillText(Math.round(v)+" Hz",10,Y(v))
      line(X(0),Y(v),X(1),Y(v),"#385360",2)
    }
    for(const s of d.route){
      const r=(s.a.arrival-d.start)/d.duration
      if(r>=0&&r<=1)line(X(r),16,X(r),h-16,"#3b5460",2)
    }
    line(X(0),Y(carrier),X(1),Y(carrier),"#ffca89",4,[10,9])
    c.beginPath()
    for(let j=0;j<path.length;j++){
      const x=X(j/300),y=Y(path[j])
      if(!j)c.moveTo(x,y);else c.lineTo(x,y)
    }
    c.strokeStyle="#81efd1";c.lineWidth=6;c.stroke()
    const x=X(marker/d.duration)
    line(x,0,x,h,"#f5fafc",4)
    c.beginPath();c.arc(x,Y(sample(d,marker).pitch),10,0,2*Math.PI);c.fillStyle="#fff";c.fill()
    el.setAttribute("aria-label","Received frequency from "+Math.min(...path).toFixed(1)+" to "+
      Math.max(...path).toFixed(1)+" Hz over "+d.duration.toFixed(1)+" seconds. The dashed line is 219 Hz.")
  }
  function open({modal,airports,hub,flight,point,source,paused}){
    if(!usable(point))return
    const stations=choices(point,airports,hub)
    if(!stations.length){
      modal("Sound arrival","<p>No listed airport within 160 km of this position. Try another part of the track.</p>")
      return
    }
    modal("Sound arrival",body)
    const get=id=>document.getElementById("arrival-"+id)
    const select=get("airport"),cursor=get("cursor"),play=get("play"),volume=get("volume")
    let d,offset=0,ctx=null,player=null,gain=null,frame=null,revision=0,manual=false
    const dialog=document.getElementById("modal")
    const label=(id,str)=>{if(get(id))get(id).textContent=str}
    label("summary",source+" · "+flight.call+" · UTC"+(paused?". Auto updates paused.":""))
    for(const [i,a] of stations.entries()){
      const opt=document.createElement("option")
      opt.value=String(i);opt.textContent=a[0]+" · "+(a[3]||a[2])
      select.append(opt)
    }
    select.value="0"
    function stop(){
      revision++
      if(frame!==null)cancelAnimationFrame(frame)
      if(player){
        player.onended=null
        try{player.stop()}catch{}
        player.disconnect()
      }
      if(ctx)ctx.close().catch(()=>{})
      player=ctx=gain=frame=null
      play.setAttribute("aria-pressed","false");play.textContent="Play track"
    }
    function show(t){
      offset=clamp(t,0,d.duration)
      const m=sample(d,offset)
      const iso=x=>new Date(Math.round((d.base+x)*1000)).toISOString()
      const from=iso(m.emission),to=iso(m.arrival)
      label("from",from.slice(11,21));label("to",to.slice(11,21))
      label("delay",m.delay.toFixed(1)+" s")
      label("support",from.slice(0,10)+(to.slice(0,10)!==from.slice(0,10)?" to "+to.slice(0,10):"")+
        " UTC · "+(m.range/1000).toFixed(2)+" km slant range · "+(d.geometric?"geometric":"pressure")+" altitude."+
        (d.duration?" Motion from reports "+m.gap.toFixed(1)+" s apart.":" No continuous segment of at least two seconds here. Delay only."))
      if(!d.duration)return
      const pitch=m.pitch.toFixed(1)+" Hz"
      label("tone","Emitted 219 Hz · Received "+pitch+" · "+(Math.abs(m.pitch-carrier)<.5?"Crossing":m.pitch>carrier?"Approaching":"Receding"))
      cursor.value=String(offset)
      cursor.setAttribute("aria-valuetext",offset.toFixed(2)+" seconds. Received "+pitch+" after "+m.delay.toFixed(1)+" seconds.")
      chart(get("plot"),d,offset)
    }
    function choose(){
      stop();manual=false;label("warning","")
      d=prepare(flight.points,point,stations[Number(select.value)])
      get("player").hidden=!d?.duration
      get("facts").hidden=!d
      if(!d){label("support","Outside the local model. Choose a nearer airport or another track.");return}
      cursor.max=String(d.duration)
      label("end",d.duration.toFixed(1)+" s")
      show(d.marker)
    }
    select.onchange=choose
    cursor.oninput=()=>{stop();manual=true;show(Number(cursor.value))}
    get("mark").onclick=()=>{stop();manual=true;show(d.marker)}
    volume.oninput=()=>{if(gain)gain.gain.setTargetAtTime(clamp(Number(volume.value)/100,0,1),ctx.currentTime,.02)}
    play.onclick=async()=>{
      if(ctx){stop();manual=true;return}
      if(!d?.duration)return
      const id=++revision
      const from=manual&&offset<d.duration-.05?offset:0
      manual=false;label("warning","")
      play.setAttribute("aria-pressed","true");play.textContent="Pause"
      try{
        const API=window.AudioContext||window.webkitAudioContext
        const context=ctx=new API()
        await context.resume()
        if(id!==revision)return
        if(!dialog.open||document.hidden){stop();return}
        const buffer=ctx.createBuffer(2,Math.floor(rate*d.duration),rate)
        render(d,buffer.getChannelData(0),buffer.getChannelData(1))
        player=ctx.createBufferSource();player.buffer=buffer
        gain=ctx.createGain();gain.gain.value=Number(volume.value)/100
        player.connect(gain);gain.connect(ctx.destination)
        player.onended=()=>{if(id===revision){stop();if(dialog.open)show(d.duration)}}
        const start=ctx.currentTime
        player.start(0,from);show(from)
        let last=-Infinity
        const next=now=>{
          if(id!==revision)return
          if(!dialog.open||document.hidden){stop();return}
          if(now-last>75){last=now;show(from+ctx.currentTime-start)}
          frame=requestAnimationFrame(next)
        }
        frame=requestAnimationFrame(next)
      }catch{
        if(id===revision){stop();label("warning","Playback unavailable. You can still explore the timing with the slider.")}
      }
    }
    function hide(){if(document.hidden)stop()}
    function release(){
      stop()
      document.removeEventListener("visibilitychange",hide)
      window.removeEventListener("pagehide",release)
      dialog.removeEventListener("close",release)
      if(select===get("airport"))document.getElementById("dialog-body").replaceChildren()
      d=null
    }
    document.addEventListener("visibilitychange",hide)
    window.addEventListener("pagehide",release)
    dialog.addEventListener("close",release)
    choose()
  }
  return {usable,choices,prepare,sample,render,rate,carrier,open}
})()
