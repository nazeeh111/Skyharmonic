(()=>{
  "use strict"
  const $=id=>document.getElementById(id),M=SkyMatch
  const peak=xs=>xs.reduce((a,b)=>Math.max(a,b),0)
  const fmt=t=>new Date(t*1000).toISOString().slice(0,19).replace("T"," ")
  const pc=w=>w<.0005?"<0.1%":(w*100).toFixed(1)+"%"
  const pause=()=>new Promise(resolve=>setTimeout(resolve,0))
  let epoch=0,clip=null,active=null,ctx=null,raf=0
  const status=(s,problem=false)=>{$("state").textContent=s;$("state").className=problem?"bad":""}
  const need=(test,message)=>{if(!test)throw Error(message)}
  const pen=id=>{const canvas=$(id);return [canvas.getContext("2d"),canvas.width,canvas.height]}
  function drawLine(c,points,stroke,width=2,dash=[]){
    c.strokeStyle=stroke;c.lineWidth=width;c.setLineDash(dash);c.beginPath()
    points.forEach(([x,y],i)=>i?c.lineTo(x,y):c.moveTo(x,y));c.stroke();c.setLineDash([])
  }
  function spectrum(data,match){
    const {frames,trace,y}=data,[c,w,h]=pen("spectrum")
    const seconds=y.length/M.rate
    const top=Math.min(1000,Math.max(420,Math.ceil(peak(trace.path.map(p=>p.hz))*1.25/100)*100))
    const image=c.createImageData(w,h)
    for(let x=0;x<w;x++)for(let i=0;i<h;i++){
      const z=frames[Math.min(frames.length-1,Math.floor(x/w*frames.length))][Math.floor((h-i-1)*top/h)]
      const v=Math.pow(Math.min(1,Math.max(0,(z+6)/40)),1.28)
      image.data.set([10+152*v,20+151*v,33+201*v,255],4*(i*w+x))
    }
    c.putImageData(image,0,0)
    c.font="500 19px 'Public Sans', sans-serif";c.fillStyle="#c0cdd5"
    for(let k=100;k<top-20;k+=top>510?200:100){
      const yy=h-k*h/top
      drawLine(c,[[0,yy],[w,yy]],"#d1e6ef26",1)
      c.fillText(k+" Hz",11,yy-7)
    }
    if(match){
      const points=trace.path.map((p,i)=>[p.t/seconds*w,h-match.fit[i]*h/top])
      drawLine(c,points,"#06202a",8)
      drawLine(c,points,"#80ffe6",5,[10,6])
    }
    c.fillStyle="#ffe19b"
    for(const p of trace.path)c.fillRect(p.t/seconds*w-1.7,h-p.hz*h/top-2,3.4,4)
    $("middle").textContent=(seconds/2).toFixed(1)+" s";$("end").textContent=seconds.toFixed(1)+" s"
    const head=trace.path[0],tail=trace.path.at(-1)
    $("quality").textContent=(head&&tail?"Measured "+head.hz+" → "+tail.hz+" Hz. ":"")+
      (match?"Fit error "+(100*match.best.check).toFixed(2)+"% vs "+(100*data.result.simple).toFixed(2)+"% for a simple sweep.":"")+
      " Pitch detected in "+Math.round(trace.path.length/frames.length*100)+"% of frames."
    $("forecast").textContent=match?"Path "+(match.id+1)+" prediction":""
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
  function plotMap(stat,selected,data){
    const [c,w,h]=pen("surface"),s=w/M.G,scale=peak(stat.mass)
    const px=x=>w*(x/20000+.5)
    c.fillStyle="#0e1a22";c.fillRect(0,0,w,h)
    for(let k=0;k<stat.mass.length;k++){
      const x=k%M.G,y=Math.floor(k/M.G)
      const r=Math.sqrt(stat.mass[k]/scale)
      if(r<.007)continue
      c.fillStyle=colour(r)
      c.fillRect(Math.round(x*s),Math.round(h-(y+1)*s),Math.ceil(s),Math.ceil(s))
    }
    for(let k=1;k<10;k++){
      const p=w*k/10
      drawLine(c,[[p,0],[p,h]],"#ccdfea22",1);drawLine(c,[[0,p],[w,p]],"#ccdfea22",1)
    }
    if(isJoint()){
      for(const [j,item] of clips.entries()){
        const track=item.tracks[item.result.matches[0].id]
        drawLine(c,track.map(p=>[px(p[1]),px(-p[2])]),["#ffc97d","#98b5ff","#f4a2ce"][j],3,[12,9])
      }
    }else for(const [id,track] of data.tracks.entries()){
      const focus=id===selected.id
      drawLine(c,track.map(p=>[px(p[1]),px(-p[2])]),focus?"#ffc97d":"#bed0da40",focus?3:1.5,focus?[13,8]:[])
    }
    c.font="600 22px 'Public Sans', sans-serif";c.fillStyle="#d2dee4"
    c.fillText("N ↑",w-61,36);c.fillText("4 km",20,h-30)
    drawLine(c,[[20,h-17],[20+w*.2,h-17]],"#d2dee4",3)
    for(const [i,p] of stat.parts.slice(0,12).entries()){
      const x=Math.min(w-21,Math.max(21,px(p.x))),y=Math.min(h-21,Math.max(21,px(-p.y)-26))
      c.fillStyle="#0a161e";c.strokeStyle="#acece0";c.lineWidth=2
      c.beginPath();c.arc(x,y,18,0,Math.PI*2);c.fill();c.stroke()
      c.fillStyle="#ddfaf6";c.textAlign="center";c.fillText(String(i+1),x,y+7);c.textAlign="left"
    }
    $("area").textContent=areaText(stat.area)+(stat.parts.length===1?" in 1 region":" across "+stat.parts.length+" regions")
    $("regions").replaceChildren()
    for(const [i,p] of stat.parts.entries()){
      const km=t=>(Math.abs(t)/1000).toFixed(1)+" km "
      let point=km(p.x)+(p.x<0?"W":"E")+" · "+km(p.y)+(p.y<0?"S":"N")
      if(data.area){
        const loc=M.coordinates(data.area,p.x,p.y)
        point=loc.lat.toFixed(3)+"°, "+loc.lon.toFixed(3)+"°"
      }
      const div=document.createElement("div"),b=document.createElement("b")
      b.textContent=pc(p.weight);const label=document.createElement("span"),clock=document.createElement("small")
      const stamp=offset=>fmt(nowUTC()+offset)
      const a=stamp(p.lo),z=stamp(p.hi)
      clock.textContent=(a.slice(0,10)===fmt(nowUTC()).slice(0,10)?a.slice(11):a)+(a===z?"":" – "+(a.slice(0,10)===z.slice(0,10)?z.slice(11):z))+" UTC"
      label.textContent=(i+1)+".  "+point;label.append(clock);div.append(label,b);$("regions").append(div)
    }
    $("hint").textContent=(pinned!==null?"Hypothetical area at the chosen second. The full time estimate is unchanged. ":"Numbers mark peak cells. Times depend on the region. ")+
      (isJoint()?"Dashes show the strongest path per pass.":"Dashes show path "+(selected.id+1)+".")
  }
  function timing(stat,t0){
    const [c,w,h]=pen("histogram"),length=w/stat.time.length
    const top=peak(stat.time)
    c.clearRect(0,0,w,h)
    for(const [i,mass] of stat.time.entries()){
      const bar=Math.max(1,h*mass/top)
      c.fillStyle=i-30>=stat.lo&&i-30<=stat.hi?"#75e3ce":"#475c68"
      c.fillRect(i*length,h-bar,length-3,bar)
    }
    const lo=fmt(t0+stat.lo),hi=fmt(t0+stat.hi)
    $("range").textContent=lo.slice(11)+" – "+(hi.slice(0,10)===lo.slice(0,10)?hi.slice(11):hi)
    $("anchor").textContent=fmt(t0)+" UTC"
    $("timing").textContent="Start date "+lo.slice(0,10)+". "+(stat.hi-stat.lo>=48?
      "Most of the clock window remains plausible.":"The highlighted interval holds the central 90% of the time weight.")
  }
  let clips=[],combined=null,focus=0,pinned=null,extra=0
  const isJoint=()=>focus===-1
  const evidence=()=>isJoint()?combined:active.result
  const nowUTC=()=>isJoint()?clips[0].utc:active.utc
  const areaText=a=>a.toFixed(a<1?2:1)+" km²"
  function drawEstimate(){
    const result=evidence(),i=Number($("candidate").value)
    const selected=active.result.matches[i>=0?i:0]
    const singlePath=!isJoint()&&i>=0
    const stat=singlePath?selected:result.all
    const base=nowUTC()
    timing(stat,base)
    $("whatif").hidden=singlePath
    $("restore").disabled=pinned===null
    $("time-heading").textContent=isJoint()?"First clip start":"Possible start time"
    $("place-heading").className=$("conditional").className=pinned===null?"":"pinned"
    $("place-heading").textContent=pinned===null?"Possible recording area":"If this time is correct"
    $("conditional").textContent="Move the slider to see which locations fit a particular second."
    $("offset").setAttribute("aria-valuetext","Showing all times")
    let shown=stat
    if(pinned!==null){
      shown=M.atOffset(result,pinned)
      const t=fmt(base+pinned)+" UTC"
      $("conditional").textContent="Assuming "+t+" · "+(pinned>0?"+":"")+pinned+" s"
      $("offset").setAttribute("aria-valuetext",t)
      const [c,w,h]=pen("histogram"),x=(pinned+30.5)*w/61
      drawLine(c,[[x,0],[x,h]],"#ffcb83",5)
    }
    if(shown)plotMap(shown,selected,active)
    else{
      const [c,w,h]=pen("surface")
      c.clearRect(0,0,w,h)
      c.fillStyle="#ffd58f";c.font="25px sans-serif";c.textAlign="center"
      c.fillText("Very little support at this time",w/2,h/2);c.textAlign="left"
      $("area").textContent="No area shown";$("regions").replaceChildren()
      $("hint").textContent="Choose a time near a taller bar or return to All times."
    }
  }
  function paint(){
    if(!active)return
    const data=active,result=evidence(),no=!!result.reason
    $("results").hidden=false;$("results").className=no?"empty":""
    $("no").hidden=!no;$("reason").textContent=result.reason||""
    const i=Number($("candidate").value)
    const selected=data.result.matches?.[i>=0?i:0]||null
    spectrum(data,selected)
    status(no?"No match":result.all.parts.length>1?"Multiple possible regions":"Candidate region",no)
    if(no){
      $("regions").replaceChildren()
      for(const id of ["area","range","anchor","timing","detail","hint","conditional"])$(id).textContent=""
      for(const id of ["histogram","surface"]){const [c,w,h]=pen(id);c.clearRect(0,0,w,h)}
      return
    }
    drawEstimate()
    if(isJoint()){
      $("detail").textContent="The graph shows the individual fit for the pass you’re hearing. The map combines all qualifying paths at a shared location and clock offset. A smaller area can still be wrong."
      return
    }
    const name="Path "+(selected.id+1)
    const weight=result.matches.length===1?name+" was the only path to pass the fit check out of "+data.tracks.length+". ":
      name+" accounts for "+pc(selected.weight)+" of the weight among qualifying paths. "+result.matches.length+" of "+data.tracks.length+" passed the fit check. "
    $("detail").textContent=weight+(i<0?"The area and time combine all candidates.":"The area and time now use only this path.")+
      " The source tone is estimated at "+Math.round(selected.best.hz)+" Hz. A straight flight can fit either side of its path."
  }
  function show(index){
    stop();focus=index;pinned=null;$("offset").value="0"
    active=clips[index<0?Number($("listen").value):index]
    $("listen").hidden=!isJoint()
    $("candidate").hidden=isJoint()
    $("compare").querySelector("h2").textContent=isJoint()?"How the passes agree":"Compare flight paths"
    $("candidate").replaceChildren()
    if(!active.result.reason){
      $("candidate").add(new Option("All paths","-1"))
      for(const [i,m] of active.result.matches.entries())$("candidate").add(new Option("Path "+(m.id+1)+(active.result.matches.length>1?" · "+pc(m.weight):""),i))
      $("candidate").value="-1"
    }
    for(const b of $("views").children)b.setAttribute("aria-pressed",String(Number(b.value)===index))
    $("seek").disabled=false;$("seek").max=String(active.y.length/M.rate)
    seek(0);paint()
  }
  function display(items){
    clips=items
    combined=clips.length>1?M.combine(clips.map(c=>c.result)):null
    $("setup").hidden=true;$("edit").hidden=!clip
    $("extend").hidden=!!clip||clips.length>=3||$("mode").value!=="crossing"
    $("extend").textContent=clips.length===1?"+ Add a crossing flight":"+ Add third flight"
    $("play").disabled=false
    $("session").hidden=clips.length<2
    $("listen").replaceChildren();$("views").replaceChildren()
    function tab(i,name){
      const b=document.createElement("button")
      b.textContent=name;b.value=String(i);b.onclick=()=>show(i)
      $("views").append(b)
    }
    if(combined){
      tab(-1,"Combined")
      clips.forEach((c,i)=>{
        tab(i,"Pass "+(i+1));$("listen").add(new Option("Pass "+(i+1),i))
      })
      $("listen").value="0"
      $("gain").textContent=combined.reason?"Check individual passes":
        "First pass "+areaText(clips[0].result.all.area)+"  ·  Combined "+areaText(combined.all.area)
    }
    show(combined?-1:0)
  }
  function seek(t){
    const duration=active.y.length/M.rate
    $("seek").value=String(t)
    $("elapsed").textContent=t.toFixed(1)+" s"
    $("cursor").hidden=t<=0
    $("cursor").style.left=Math.min(100,t/duration*100)+"%"
  }
  function stop(){
    if(ctx)ctx.close().catch(()=>{})
    ctx=null;cancelAnimationFrame(raf);$("cursor").hidden=true;$("play").textContent="▶  Play"
    $("play").setAttribute("aria-label","Play recording")
  }
  function wipe(){
    epoch++;stop();active=null;clips=[];combined=null;pinned=null
    $("edit").hidden=true;$("extend").hidden=true;$("session").hidden=true
    $("listen").replaceChildren();$("views").replaceChildren()
    $("offset").removeAttribute("aria-valuetext")
    $("whatif").hidden=true
    $("offset").value="0";$("seek").value="0";$("seek").max="0"
    for(const id of ["gain","elapsed","conditional"])$(id).textContent=""
    $("listen").hidden=true;$("results").hidden=true;$("cancel").hidden=true;$("candidate").replaceChildren()
    for(const id of ["histogram","spectrum","surface"]){const [c,w,h]=pen(id);c.clearRect(0,0,w,h)}
    for(const id of ["anchor","timing","regions","area","quality","range","reason","hint","detail","forecast","middle","end"])$(id).textContent=""
    $("analyze").disabled=false;$("add").disabled=false;$("remove").disabled=false
  }
  function reset(){
    wipe();clip=null;extras(0);$("setup").reset();$("audio").value="";$("setup").hidden=true
    $("source").textContent="";$("source").hidden=true;$("reset").hidden=true;$("examples").hidden=false
    $("choose").lastChild.textContent=" Open recording"
    status("")
  }
  async function play(){
    if(ctx){stop();return}
    if(!active)return
    const {y}=active
    try{
      const audio=ctx=new AudioContext()
      await audio.resume()
      if(audio!==ctx)return
      const b=audio.createBuffer(1,y.length*2,8192)
      const p=b.getChannelData(0)
      for(let i=0;i<y.length;i++){p[2*i]=y[i]*.55;p[2*i+1]=(y[i]+(y[i+1]||0))*.275}
      const node=audio.createBufferSource()
      node.buffer=b;node.connect(audio.destination);node.onended=()=>{if(ctx===audio){stop();seek(0)}}
      const t=audio.currentTime
      const duration=active.y.length/M.rate
      const position=Number($("seek").value)
      const from=position>=duration-.05?0:position
      node.start(0,from);$("play").textContent="■  Stop";$("play").setAttribute("aria-label","Stop recording")
      $("cursor").hidden=false
      function move(){
        if(ctx!==audio)return
        seek(Math.min(duration,from+audio.currentTime-t))
        raf=requestAnimationFrame(move)
      }
      move()
    }catch{stop();status("Playback unavailable here. You can still compare paths.",true)}
  }
  async function decode(file){
    need(file&&file.size>0&&file.size<=64*1024*1024,"Choose a recording up to 64 MiB.")
    const raw=await file.arrayBuffer()
    const type=String.fromCharCode(...new Uint8Array(raw,0,Math.min(4,raw.byteLength)))
    if(type==="RIFF")return M.pcm(raw)
    need(raw.byteLength<=8*1024*1024,"For compressed audio over 8 MiB, export a short PCM WAV first.")
    try{
      const decoder=new OfflineAudioContext(1,1,8192)
      const buffer=await decoder.decodeAudioData(raw)
      need(buffer.duration<=120.001&&buffer.duration>=12,"Choose a 12–120 second clip.")
      const mono=new Float32Array(buffer.length)
      for(let k=0;k<buffer.numberOfChannels;k++){
        const channel=buffer.getChannelData(k)
        for(let j=0;j<mono.length;j++)mono[j]+=channel[j]/buffer.numberOfChannels
      }
      return M.resample(mono,buffer.sampleRate)
    }catch{throw Error("Couldn’t decode this clip. Try 12–120 seconds of PCM WAV.")}
  }
  function extras(n){
    extra=n
    for(const k of [2,3]){
      const used=k<=n+1
      $("row"+k).hidden=!used
      for(const field of [$("gap"+k),$("clip"+k)]){
        field.required=used;field.disabled=!used
        if(!used)field.value=""
      }
    }
    $("add").hidden=n===2;$("remove").hidden=!n
  }
  function choose(file){
    if(!file)return
    reset();clip=file;$("setup").hidden=false;$("examples").hidden=true
    $("choose").lastChild.textContent=" Change recording"
    $("source").hidden=false;$("source").textContent="Local recording";$("reset").hidden=false
    status("Enter the archive window and region.")
  }
  async function compare(local,more=false){
    const prior=more?clips.slice():[]
    wipe()
    status(local?"Checking files…":"Preparing the example…")
    const id=epoch,alive=()=>{if(id!==epoch)throw Error("Cancelled")}
    $("cancel").hidden=false;$("analyze").disabled=true;$("add").disabled=true;$("remove").disabled=true
    try{
      const items=[]
      let db,indexFile
      if(local){
        const file=clip,receipt=$("receipt").files[0]
        indexFile=$("archive").files[0]
        need(file&&$("permit").checked&&receipt&&receipt.size>0&&receipt.size<=1048576&&indexFile,
          "Provide the enrolled site receipt, archive and your authorization.")
        const area={lat:$("latitude").valueAsNumber,lon:$("longitude").valueAsNumber,
          height:$("height").valueAsNumber,utc:Date.parse($("utc").value+"Z")/1000}
        need(Object.values(area).every(Number.isFinite),"Complete the region and UTC fields.")
        const text=new TextDecoder("utf-8",{fatal:true}).decode(await receipt.arrayBuffer())
        need(text.trim()&&!text.includes("\0"),"Choose the original non-empty text receipt.")
        alive()
        for(let k=1;k<=extra+1;k++){
          status("Reading pass "+k+" locally…")
          const offset=k===1?0:$("gap"+k).valueAsNumber
          const y=await decode(k===1?file:$("clip"+k).files[0]);alive()
          const utc=area.utc+offset
          items.push({y,utc,area:{...area,utc}})
        }
      }else{
        const data=more?M.examplePass(prior.length):M.example($("mode").value)
        items.push(data)
        $("examples").lastElementChild.textContent=more?(prior.length+1)+" passes · 8 min apart":"42 s · "+data.tracks.length+" paths"
      }
      M.validateSession([...prior,...items])
      for(const [j,data] of items.entries()){
        const label=items.length+prior.length>1?"Pass "+(j+1+prior.length)+" · ":""
        status(label+"Tracing the pitch…");await pause();alive()
        data.frames=M.spectrum(data.y);data.trace=M.trace(data.frames)
        if(!data.trace.reason){
          $("results").className="empty";$("results").hidden=false;$("no").hidden=true
          $("play").disabled=true;$("seek").disabled=true;spectrum(data,null)
          if(local){
            if(!db){
              status("Opening your local index…");await pause();alive()
              db=await SkyLibrary.open(indexFile);alive()
            }
            data.tracks=await M.nearby(db,data.area,data.y.length/M.rate,s=>{alive();status(label+s)})
          }
        }
        alive()
        data.result=await M.rank(data.trace,data.tracks,async(i,total,f)=>{
          alive();status(label+"Comparing "+(i+1)+" of "+total+" paths · "+Math.floor((i+f)*100/total)+"%")
          await pause();alive()
        })
        alive()
      }
      display([...prior,...items])
    }catch(e){
      if(id!==epoch)return
      wipe()
      status(e instanceof TypeError?"Check the file format. Use PCM WAV, a text receipt and a .sky archive.":e.message,true)
    }finally{if(id===epoch){$("cancel").hidden=true;$("analyze").disabled=false;$("add").disabled=false;$("remove").disabled=false}}
  }
  function demo(){reset();return compare(false)}
  $("choose").onclick=()=>$("audio").click()
  $("audio").onchange=()=>choose($("audio").files[0])
  $("setup").oninput=()=>{if($("analyze").disabled){wipe();status("Settings changed. Run the comparison again.")}}
  $("setup").onsubmit=e=>{e.preventDefault();compare(true)}
  $("candidate").onchange=()=>{pinned=null;$("offset").value="0";paint()}
  $("offset").oninput=()=>{
    if(!active||evidence().reason)return
    pinned=Number($("offset").value);drawEstimate()
  }
  $("restore").onclick=()=>{pinned=null;$("offset").value="0";drawEstimate()}
  $("seek").oninput=()=>{if(active){stop();seek(Number($("seek").value))}}
  $("listen").onchange=()=>show(-1)
  $("extend").onclick=()=>compare(false,true)
  $("add").onclick=()=>extras(Math.min(extra+1,2))
  $("remove").onclick=()=>extras(Math.max(0,extra-1))
  $("edit").onclick=()=>{wipe();$("setup").hidden=false;status("Edit the inputs or add another pass.")}

  $("mode").onchange=demo
  $("reset").onclick=$("clear").onclick=()=>{$("mode").value="crossing";demo()}
  $("cancel").onclick=()=>{wipe();status("Comparison stopped.");$("reset").hidden=false}
  $("play").onclick=play
  $("help").onclick=()=>$("guide").showModal()
  $("close").onclick=()=>$("guide").close()
  if(location.protocol!=="file:")$("map-link").href="./explorer.html"
  document.addEventListener("dragover",e=>{e.preventDefault();$("drop").hidden=false})
  document.addEventListener("dragleave",e=>{if(!e.relatedTarget)$("drop").hidden=true})
  document.addEventListener("drop",e=>{
    e.preventDefault();$("drop").hidden=true
    if(e.dataTransfer.files.length===1)choose(e.dataTransfer.files[0])
  })
  document.addEventListener("visibilitychange",()=>{if(document.hidden)stop()})
  window.addEventListener("pagehide",reset)
  window.addEventListener("pageshow",e=>{if(e.persisted)demo()})
  demo()
})()
