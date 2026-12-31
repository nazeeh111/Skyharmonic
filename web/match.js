/* File selection and presentation. No persisted sessions, automatic device
   access, remote data requests or inference before local authorization. */
(()=>{
  "use strict"
  const $=id=>document.getElementById(id)
  const M=SkyMatch,S=SkyScan,R=SkyRecording,V=SkyResults
  const need=(test,message)=>{if(!test)throw Error(message)}
  let epoch=0,clip=null,recording=null,scene=null,items=[],combined=null,active=null,focus=0,extra=0
  let ctx=null,raf=0,previewEnd=null
  V.onChange(stop)
  SkyAdjustment.init(stop)
  const editor=R.createEditor({stop,listen:(y,done)=>playAudio(y,0,null,done)})
  SkyRegion.setTiming(()=>{
    if(!clip)return null
    if(recording)return editor.timing()
    const gap=extra?$("gap"+(extra+1)).valueAsNumber:0
    return Number.isFinite(gap)?{start:0,end:gap+12,exact:false}:null
  })
  SkyLab.init({stop,listen:(y,done)=>playAudio(y,0,null,done)})
  SkyUnheard.init({stop,listen:(y,done)=>playAudio(y,0,null,done)})
  const sampleIds=new WeakMap()
  SkyStudio.init({stop,listen:(y,done)=>playAudio(y,0,null,done)})
  const joint=()=>focus===-1
  const speak=text=>{$("announce").textContent=text}
  const jump=id=>{const el=$(id);if(el&&!el.hidden)el.focus()}
  let progressKey=""
  const demoSource=()=>!clip&&$("mode").value==="recording"
  function status(text,error=false){
    $("state").textContent=text
    $("state").className=error?"bad":!$("results").hidden?"sr":""
    if(error||$("progress").hidden||!text.includes("%"))speak(text)
    $("form-note").textContent=$("setup").hidden?"":text
    $("form-note").className=error?"bad":"muted"
  }
  function busy(value){
    $("cancel").hidden=!value;$("progress").hidden=!value
    $("setup").setAttribute("aria-busy",String(value))
    $("editor").inert=value
    $("scene-go").disabled=$("scene-false").disabled=$("scene-turn").disabled=value
    for(const name of ["scan","analyze","add","remove"])$(name).disabled=value
    if(value){$("progress").value=0;progressKey=""}
    $("rerun").disabled=value
    $("twins-open").disabled=value
  }
  function progress(text,fraction){
    $("progress").value=Math.min(1,Math.max(0,fraction))
    const step=Math.floor(4*fraction)
    if(step!==progressKey){speak(text+" · "+step*25+"%");progressKey=step}
    status(text+" · "+Math.floor(100*fraction)+"%")
  }
  function stop(){
    cancelAnimationFrame(raf)
    if(ctx){ctx.close().catch(()=>{});ctx=null}
    $("play-text").textContent="Play"
    $("play-shape").setAttribute("href","#play-i")
    $("play").setAttribute("aria-label","Play recording")
    if(previewEnd){const done=previewEnd;previewEnd=null;done()}
  }
  function seek(t){
    const duration=active.y.length/M.rate
    $("seek").value=String(t)
    $("elapsed").textContent=t.toFixed(1)+" s"
    $("seek").setAttribute("aria-valuetext",t.toFixed(1)+" seconds")
    $("cursor").hidden=t<=0
    $("cursor").classList.toggle("flip",t>.76*duration)
    $("cursor").style.left=Math.min(100,t/duration*100)+"%"
    R.cursor(recording,(active.elapsed||0)+t)
    V.motion(t)
    if(!ctx)$("seek").setAttribute("aria-valuetext",t.toFixed(1)+" seconds"+
      ($("readout").hidden?"":". "+$("frequency").textContent+". "+$("travel").textContent))
  }
  async function playAudio(y,start,onTick,onEnd,model=null){
    // Never play the whole session automatically. The longest playable
    // unit is one operator-selected 120 s pass.
    const id=epoch
    let audio
    previewEnd=onEnd
    try{
      audio=ctx=new AudioContext()
      await audio.resume()
      if(audio!==ctx||id!==epoch)return
      const samples=SkyListening.render(y,model)
      const b=audio.createBuffer(1,samples.length,SkyListening.rate)
      b.getChannelData(0).set(samples)
      const node=audio.createBufferSource()
      node.buffer=b;node.connect(audio.destination)
      node.onended=()=>{if(ctx===audio){stop();if(onTick)onTick(0)}}
      const t=audio.currentTime,duration=y.length/M.rate
      const from=start>=duration-.05?0:model?model.from(start):start
      node.start(0,from)
      if(!onTick)return
      $("play-text").textContent="Pause";$("play-shape").setAttribute("href","#stop-i")
      $("play").setAttribute("aria-label","Pause recording")
      let last=-100
      function move(now){
        if(ctx!==audio)return
        if(now-last>=50){
          last=now
          const pos=from+audio.currentTime-t
          onTick(model?model.cursor(pos):Math.min(duration,pos))
        }
        raf=requestAnimationFrame(move)
      }
      raf=requestAnimationFrame(move)
    }catch{
      if(id===epoch&&(!audio||audio===ctx)){stop();status("Playback unavailable here. The comparison still works.",true)}
    }
  }
  // Bind each consented decision to one file, never to its name or timestamps.
  const mixes=new Map()
  let pendingMix=null
  const passFile=k=>k===1?clip:$("clip"+k).files[0]
  function dismissMix(){
    pendingMix=null
    $("mix-review").hidden=true
  }
  function channelLabels(){
    const parts=[]
    for(let k=1;k<=extra+1;k++){
      const choice=mixes.get(k)
      if(!choice||choice.file!==passFile(k))continue
      const label={left:"Left channel",right:"Right channel",mix:"Original mix"}[choice.side]
      parts.push((extra?"Clip "+k+" · ":"")+label)
    }
    $("mix-used").hidden=!parts.length
    $("mix-summary").textContent=parts.join(" · ")
    $("mix-reset").textContent=recording?"Reset channels and clear cuts":"Reset channels"
    if(clip)$("source").textContent=["Local recording",...parts].join(" · ")
  }
  function reviewMix(file,k,action){
    pendingMix={file,k,action}
    $("mix-title").textContent=(extra?"Clip "+k+" · ":"")+"The stereo channels nearly cancel out"
    $("mix-review").hidden=false
    status("Choose a channel or keep the original mix to continue.")
    jump("mix-review")
  }
  for(const [id,side] of [["mix-left","left"],["mix-right","right"],["mix-keep","mix"]]){
    $(id).onclick=()=>{
      const p=pendingMix
      if(!p||$("analyze").disabled||p.file!==passFile(p.k)||!$("permit").checked)return
      mixes.set(p.k,{file:p.file,side})
      channelLabels()
      return execute(p.action)
    }
  }
  $("mix-reset").onclick=()=>{
    clearResults();mixes.clear();editor.clear();recording=null;form(true);SkyRegion.preflight()
    status("Channel choices cleared. Run the scan or comparison again.")
    jump(extra?"analyze":"scan")
  }
  function clearResults(){
    dismissMix()
    SkyTimeCases.clear();SkyReachView.clear();SkyUnheard.clear();SkyStudio.clear();epoch++;SkyJobs.cancel();stop();busy(false)
    active=null;items=[];combined=null;focus=0
    SkyLab.clear();V.clear();V.compare([],null);R.display(null)
    $("hear-moments").hidden=$("test-invite").hidden=$("limit-open").hidden=$("limit-miss").hidden=true
    $("rerun").hidden=true;$("rerun").textContent="Recalculate"
    for(const id of ["edit","extend","session","cursor"])$(id).hidden=true
    for(const id of ["listen","views","candidate"])$(id).replaceChildren()
    $("timeline").width=$("timeline").width
    $("seek").value="0";$("seek").max="0"
    $("seek").removeAttribute("aria-valuetext")
    for(const id of ["gain","elapsed","overview-title","overview-note","timeline-mid","timeline-end"])$(id).textContent=""
    $("needle").style.left="0"
    $("play").disabled=true
  }
  function extras(n){
    if(pendingMix){dismissMix();status("")}
    extra=n
    for(const k of mixes.keys())if(k>n+1)mixes.delete(k)
    channelLabels()
    for(const k of [2,3]){
      const used=k<=n+1
      $("row"+k).hidden=!used
      for(const field of [$("gap"+k),$("clip"+k)]){
        field.required=used;field.disabled=!used
        if(!used)field.value=""
      }
    }
    $("add").hidden=n===2;$("remove").hidden=!n
    $("scan").hidden=n>0
    SkyRegion.preflight();progressSteps()
  }
  function form(open){
    const sample=demoSource()
    $("setup").hidden=!open
    $("setup-title").textContent=sample?"Review the example":"Match your recording"
    $("setup-help").open=false
    for(const id of ["auth","settings","extra"]){
      const off=sample||id==="extra"&&!!recording
      $(id).disabled=off;$(id).hidden=off
    }
    $("privacy").hidden=sample
    $("editor").hidden=!recording
    $("analyze").textContent=recording?"Compare selected passes":"Compare flights"
    $("scan").hidden=extra>0||!!recording
    $("clear").textContent=sample?"Leave example":"Clear files"
    $("examples").hidden=!!clip||open
    $("continuous").hidden=sample||!!scene
    $("source").hidden=!clip&&!open
    $("source").textContent=clip?"Local recording":open?"Simulated recording":""
    channelLabels()
    $("reset").hidden=!clip||open
    $("steps").hidden=sample
    if(open)progressSteps()
    if(!open)$("form-note").textContent=""
  }
  function progressSteps(){
    if(!clip||$("setup").hidden)return
    const ready=$("permit").checked&&!!$("receipt").files?.[0]
    const filled=["height","longitude","latitude","utc"].every(id=>!!$(id).value)&&!!$("archive").files?.[0]
    const buttons=$("steps").querySelectorAll("button")
    const step=!ready?0:!recording&&!extra&&!filled?1:2
    for(const [i,b] of [...buttons].entries()){
      b.disabled=i>0&&!ready
      if(i===step)b.setAttribute("aria-current","step")
      else b.removeAttribute("aria-current")
    }
  }
  function reset(){
    clearResults()
    mixes.clear()
    clip=recording=scene=null;editor.clear();SkyRegion.reset()
    $("scene").hidden=true
    $("setup").reset()
    // Some embedded file controls keep an assigned FileList on form
    // reset. A new recording never inherits an archive or consent.
    for(const id of ["audio","archive","receipt","clip2","clip3"])$(id).value=""
    $("permit").checked=false
    $("bundle-tip").hidden=false;extras(0);form(false)
    $("choose-text").textContent="Open recording"
    status("")
  }
  function choose(file){
    if(!file)return
    reset();clip=file;form(true)
    $("choose-text").textContent="Change recording"
    status("Confirm permission before opening the audio.")
    jump("setup-title")
  }
  // Classify only by file suffix. Never look at descriptive chunks,
  // modification times, device position or the text of the receipt here.
  function prepareFiles(list){
    if(!list?.length)return
    const files=Array.from(list)
    const kind=f=>{
      const name=String(f.name||"")
      if(/\.sky$/i.test(name))return "archive"
      if(/\.txt$/i.test(name))return "receipt"
      if(/\.(?:wav|mp3|m4a|flac|ogg)$/i.test(name)||!name&&files.length===1)return "audio"
      return "other"
    }
    const keys=files.map(kind)
    if(!keys.includes("audio")||keys.includes("other")||new Set(keys).size!==files.length){
      $("audio").value=""
      status("Choose one recording. Include at most one .txt receipt and one .sky archive. Add other clips in the form.",true)
      return
    }
    choose(files[keys.indexOf("audio")])
    if(files.length===1)return
    let loaded=0
    for(const id of ["receipt","archive"]){
      const index=keys.indexOf(id)
      if(index<0)continue
      try{
        const basket=new window.DataTransfer()
        basket.items.add(files[index]);$(id).files=basket.files
        if($(id).files?.[0]===files[index])loaded++
      }catch{ /* Use the ordinary individual file controls instead. */ }
    }
    if($("archive").files?.[0])$("archive").onchange()
    $("bundle-tip").hidden=loaded===files.length-1
    progressSteps()
    status(loaded===files.length-1?
      files.length+" files selected. Confirm permission before opening the audio.":
      "Recording selected. Choose any missing receipt or archive separately.")
    if($("receipt").files?.[0])jump("permit")
  }
  function render(){
    const result=joint()?combined:active.result
    const i=Number($("candidate").value)
    const single=!joint()&&i>=0?result.matches?.[i]:null
    const utc=recording?recording.utc:joint()?items[0].utc:active.utc
    const swap=scene?.donor&&(joint()||active===items[1])?scene.donor:null
    const mirrored=!!scene?.mirrored,missing=mirrored&&scene.omitted&&(joint()||active===items[1])
    if(mirrored)$("extend").hidden=!joint()
    const slip=scene?.slip&&(joint()||active===items[1])?scene.slip:0
    V.show({slip,result,item:active,items,joined:joint(),single,utc,continuous:!!recording,demo:!clip,answer:scene?.answer,swap,mirrored,missing})
    const ready=(joint()?items:[active]).every(d=>!!SkyLimits.extract(d))
    $("limit-open").hidden=!ready||!!result.reason
    $("limit-miss").hidden=!ready||!result.reason
    $("hear-moments").hidden=!sampleIds.has(active)||$("limit-open").hidden
    const length=active.y.length/M.rate
    $("test-invite").hidden=length<18||!active.tracks?.length
    $("invite-text").textContent="Hide the middle of "+(items.length===1?"this pass":"pass "+(items.indexOf(active)+1))+
      " and test the pitch against a smooth curve."
    if(result.reason){status("");speak("No match. "+$("reason").textContent)}
    else{
      const stat=single||result.all
      const place=stat.parts.length>1?"Multiple possible regions":V.areaText(stat.area)+" in one region"
      status(place+" · "+$("range").textContent+" UTC")
      speak($("verdict-title").textContent+". "+$("state").textContent+". "+$("takeaway").textContent)
    }
  }
  function show(index){
    stop();focus=index
    active=items[index<0?Number($("listen").value):index]
    $("listen").hidden=!joint()
    $("candidate").hidden=joint()||active.result.reason!=null
    $("compare").querySelector("h2").textContent=joint()?"How the passes agree":"Compare flight paths"
    $("candidate").replaceChildren()
    if(!active.result.reason){
      $("candidate").add(new Option("All paths","-1"))
      for(const [i,m] of active.result.matches.entries())$("candidate").add(new Option("Path "+(m.id+1)+(active.result.matches.length>1?" · "+V.pct(m.weight):""),i))
      $("candidate").value="-1"
    }
    for(const b of $("views").children)b.setAttribute("aria-pressed",String(Number(b.value)===index))
    $("seek").max=String(active.y.length/M.rate)
    R.highlight(recording,items,index)
    render();seek(0)
  }
  function display(list){
    items=list;combined=list.length>1?M.combine(items.map(c=>c.result)):null
    form(false);$("edit").hidden=!clip&&!recording
    $("edit").textContent=recording?"Review passes":"Edit inputs"
    $("extend").hidden=!!scene||!!clip||list.length>=3||$("mode").value!=="crossing"
    $("extend").textContent=list.length===1?"Add a crossing flight":"Add third flight"
    if(scene?.mirrored)$("extend").textContent=scene.omitted?"Restore true flight":"Remove true flight"
    $("rerun").hidden=clip!==null||!!recording||!(list.some(p=>p.sampleCheck)||scene?.cached)
    $("rerun").textContent=list.length===1?"Recalculate":"Recalculate all"
    $("play").disabled=false;$("session").hidden=list.length<2
    $("listen").replaceChildren();$("views").replaceChildren()
    function tab(i,name){
      const b=document.createElement("button")
      b.textContent=name;b.value=String(i);b.onclick=()=>show(i)
      $("views").append(b)
    }
    if(combined){
      tab(-1,"Combined")
      list.forEach((c,i)=>{
        tab(i,"Pass "+(i+1));$("listen").add(new Option("Pass "+(i+1),i))
      })
      $("listen").value=scene?.donor?"1":"0"
      $("gain").textContent=combined.reason?"Inspect each pass separately":
        "First pass "+V.areaText(items[0].result.all.area)+"  ·  Combined "+V.areaText(combined.all.area)
    }
    R.display(recording,list,show)
    V.compare(list,combined)
    show(combined?-1:0)
  }
  async function authorize(){
    const receipt=$("receipt").files[0]
    need(clip&&$("permit").checked&&receipt&&receipt.size>0&&receipt.size<=1048576,
      "Provide the enrolled site receipt and your authorization.")
    const text=new TextDecoder("utf-8",{fatal:true}).decode(await receipt.arrayBuffer())
    need(text.trim()&&!text.includes("\0"),"Choose the original non-empty text receipt.")
  }
  async function decode(file,k,scan,alive,report){
    const choice=mixes.get(k),side=choice&&choice.file===file?choice.side:"auto"
    need(file?.size>0&&file.size<=2**31,"Choose a local WAV up to 2 GiB.")
    const raw=await file.slice(0,4).arrayBuffer()
    alive()
    if(String.fromCharCode(...new Uint8Array(raw))==="RIFF")
      return SkyJobs.start({type:"channels",wave:file.slice(0,file.size),scan,side},report)
    need(file.size<=8*1024*1024,"Export compressed audio over 8 MiB as PCM WAV.")
    try{
      const decoder=new OfflineAudioContext(1,1,8192)
      const bytes=await file.arrayBuffer()
      alive()
      const buffer=await decoder.decodeAudioData(bytes)
      alive()
      need(buffer.duration<=120.001&&buffer.duration>=12,"Choose a 12–120 second clip.")
      const mono=SkyChannels.decoded(buffer,side)
      if(!mono)return {cancellation:true}
      return {y:M.resample(mono,buffer.sampleRate)}
    }catch{throw Error("Couldn’t decode this clip. Use a PCM WAV for long files, or a 12–120 second audio clip.")}
  }
  function area(){
    const region={lat:$("latitude").valueAsNumber,lon:$("longitude").valueAsNumber,
      height:$("height").valueAsNumber,utc:Date.parse($("utc").value+"Z")/1000}
    need(Object.values(region).every(Number.isFinite),"Complete the region and UTC fields.")
    need($("archive").files[0],"Select the local .sky archive.")
    return region
  }
  async function execute(action,more=false){
    const prior=more===true?items.slice():[]
    clearResults();busy(true)
    const id=epoch,alive=()=>need(id===epoch,"Cancelled")
    const report=(text,fraction)=>{alive();progress(text,fraction)}
    status(clip?"Checking files…":"Preparing the example…")
    if(clip&&action==="local")jump("cancel")
    try{
      if(clip){await authorize();alive()}
      if(action==="scan"||action==="full"){
        const sample=action==="full"?SkyScan.demo():null
        const input=sample?{y:sample.y}:await decode(clip,1,true,alive,report)
        alive()
        if(input.cancellation)return reviewMix(clip,1,action)
        const scanned=input.windows?input:await SkyJobs.start({type:"scan",...input},report)
        alive()
        recording={...scanned,utc:sample?.utc,tracks:sample?.tracks}
        editor.open(recording)
        if(!sample||!scanned.windows.length){
          form(true)
          status(scanned.windows.length?"Review the selected passes before comparing.":"No clear candidate. Mark a pass manually if appropriate.")
          $("editor").inert=false;jump("editor")
          return
        }
      }
      const region=clip?area():null
      let list=[]
      if(recording){
        recording.utc=region?.utc??recording.utc
        list=editor.read(recording.utc)
        for(const c of list){
          if(region)c.area={...region,utc:c.utc}
          else c.tracks=S.demoTracks(recording.tracks,c.elapsed,c.y.length/M.rate)
        }
      }else if(clip){
        for(let k=1;k<=extra+1;k++){
          status("Reading pass "+k+" locally…")
          const offset=k===1?0:$("gap"+k).valueAsNumber
          const file=passFile(k)
          const decoded=await decode(file,k,false,alive,report)
          alive()
          if(decoded.cancellation)return reviewMix(file,k,action)
          const {y}=decoded
          const utc=region.utc+offset
          list.push({y,utc,area:{...region,utc}})
        }
      }else if(action==="mirror"||action==="omit"){
        const omitted=action==="omit"
        list=SkyExamples.mirrored(omitted)
        scene={mirrored:true,omitted,answer:{x:1240,y:1550,offset:7,sources:[0,omitted?null:1]}}
      }else if(action==="simulation"){
        const seed=$("scene-id").valueAsNumber,kind=$("scene-kind").value
        if(kind==="turn"||kind==="turn-slip"){
          const generated=SkyTurning.example(seed,kind==="turn-slip",more==="rebuild")
          list=generated.items
          scene={answer:generated.answer,slip:generated.slip,cached:generated.cached,turn:true}
          if(scene.cached){
            alive();display(list);jump($("no").hidden?"verdict":"no")
            return
          }
        }else{
          const generated=SkySimulation.generate(seed,kind==="swapped"?"normal":kind)
          list=generated.items
          scene={answer:generated.answer}
        }
        if(kind==="swapped"){
          // The two study groups wrap within twelve. All other numbers
          // use the next simulation. Only samples cross into this case.
          scene.donor=seed===112||seed===712?seed-11:seed%999999+1
          list[1].y=SkySimulation.generate(scene.donor).items[1].y
        }
      }else if(action==="refresh"){
        list=Array.from({length:more},(_,i)=>M.examplePass(i))
      }else if($("mode").value==="crossing"){
        // Finish disposal before presenting the public simulation. Reset or
        // cancellation in this turn must not resurrect a previous selection.
        await Promise.resolve();alive()
        const generated=SkyExamples.read(prior.length)
        sampleIds.set(generated,prior.length)
        alive();display([...prior,generated])
        if(more)jump("verdict")
        return
      }else list.push(M.example($("mode").value))
      alive()
      M.validateSession([...prior,...list])
      const index=clip?$("archive").files[0].slice():null
      const solved=await SkyJobs.start({type:"match",items:list,index},report)
      alive();display([...prior,...solved])
      if(clip||more||action==="full"||scene)jump($("no").hidden?"verdict":"no")
    }catch(e){
      if(id!==epoch)return
      clearResults()
      if(!clip&&!recording)$("reset").hidden=false
      if(recording)form(true)
      status(e instanceof TypeError?"Check the recording and archive formats.":e.message,true)
      if(clip)jump("form-note")
    }finally{if(id===epoch)busy(false)}
  }
  async function guided(kind){
    const turn=kind==="turning"||kind==="fault"
    $("mode").value=turn?"scene":"crossing"
    if(turn){
      reset();$("scene").hidden=false
      $("scene-id").value="8201";$("scene-kind").value=kind==="turning"?"turn":"turn-slip"
      const ready=execute("simulation"),token=epoch
      await ready
      if(epoch!==token||!scene?.turn||clip||items.length!==2)return
    }else{
      await demo()
      if(clip||scene||recording||items.length!==1||!sampleIds.has(items[0]))return
      await execute("short",true)
      if(clip||scene||recording||items.length!==2||!items.every(d=>sampleIds.has(d)))return
    }
    if(kind==="clock"){
      await execute("short",true)
      if(clip||scene||recording||items.length!==3||!items.every((d,i)=>sampleIds.get(d)===i))return
      await openReach(false,true)
      return
    }
    if(kind==="bias"){await openReach(true);return}
    const trigger=$(kind==="reach"?"reach-open":kind==="turning"||kind==="refine"?"refine-open":"unheard-open")
    if(!trigger.hidden){trigger.focus();await trigger.click()}
  }
  function demo(){
    if($("mode").value==="cases"){
      $("mode").value="crossing"
      const ready=demo(),rev=epoch
      return Promise.resolve(ready).then(()=>{
        if(rev===epoch&&!clip&&!recording&&!scene&&$("cancel").hidden)SkyTimeCases.open($("mode"))
      })
    }
    if(["hold","turning","fault","reach","bias","clock"].includes($("mode").value))return guided($("mode").value)
    reset()
    if($("mode").value==="precision"){
      $("mode").value="crossing"
      const ready=execute("short")
      const token=epoch
      return Promise.resolve(ready).then(()=>{
        if(epoch===token&&!clip&&!recording&&!scene&&$("cancel").hidden)
          SkyStudio.open({precision:true,trigger:$("mode")})
      })
    }
    if($("mode").value==="mirror")return execute("mirror")
    if($("mode").value==="scene"){
      $("scene").hidden=false
      $("continuous").hidden=true
      jump("scene-id")
      return
    }
    return execute(demoSource()?"full":"short")
  }
  function resetDemo(){$("mode").value="crossing";demo()}
  function invalidateScene(){
    if($("scene").hidden)return
    clearResults();scene=null
    status("Run the simulation to compare these inputs.")
  }
  $("scene").oninput=invalidateScene
  $("scene-random").onclick=()=>{
    $("scene-id").value=String(1+Math.floor(Math.random()*999999))
    invalidateScene();jump("scene-id")
  }
  $("scene-turn").onclick=()=>{
    if($("scene").hidden||clip||$("mode").value!=="scene")return
    $("scene-id").value="8201";$("scene-kind").value="turn";invalidateScene()
    return execute("simulation")
  }
  $("scene-false").onclick=()=>{
    if($("scene").hidden||clip||$("mode").value!=="scene")return
    $("scene-id").value="106";$("scene-kind").value="swapped"
    invalidateScene()
    return execute("simulation")
  }
  $("scene").onsubmit=e=>{
    e.preventDefault()
    if($("scene").hidden||clip||$("mode").value!=="scene")return
    return execute("simulation")
  }
  $("scene-close").onclick=()=>{resetDemo();jump("mode")}
  $("choose").onclick=()=>$("audio").click()
  $("audio").onchange=()=>prepareFiles($("audio").files)
  $("setup").oninput=e=>{
    if(pendingMix){dismissMix();status("")}
    for(const k of [2,3])if(e.target===$("clip"+k)){mixes.delete(k);channelLabels()}
    if($("analyze").disabled){clearResults();status("Inputs changed. Run the comparison again.")}
    progressSteps();SkyRegion.preflight()
    if(e.target===$("permit")||e.target===$("receipt")){
      mixes.clear();channelLabels()
      stop()
      if(clip&&recording){editor.clear();recording=null;form(true);SkyRegion.preflight()}
      status("")
    }
  }
  $("setup").onsubmit=e=>{e.preventDefault();execute("local")}
  $("scan").onclick=()=>execute("scan")
  for(const step of $("steps").querySelectorAll("button"))step.onclick=()=>{
    const stage=step.dataset.stage
    jump(stage==="editor"&&!recording?extra?"gap2":"scan":stage)
  }
  $("rerun").onclick=()=>{
    if(!clip&&!recording&&items.length)return scene?.turn?execute("simulation","rebuild"):execute("refresh",items.length)
  }
  $("twins-open").onclick=()=>{
    if(!clip&&$("cancel").hidden)SkyStudio.open({geometry:true,trigger:$("twins-open")})
  }
  function inspectLimits(trigger){
    if(trigger.hidden||!active||!$("cancel").hidden)return
    const list=joint()?items:[active]
    const examples=list.every(d=>sampleIds.has(d))?list.map(d=>sampleIds.get(d)):null
    const utc=recording?recording.utc:list[0].utc
    const caption=clip?"Local recording":scene?.donor?"Simulation · swapped sound":
      scene?.omitted?"Simulation · missing path":"Simulated sound"
    const warning=!$("no").hidden?"No match. A sensitivity check cannot change that decision.":
      scene?.slip&&(joint()||active===items[1])?"The second flight has a four-second clock error.":
      scene?.donor&&(joint()||active===items[1])?"Swapped audio. A fit can still be wrong.":
      scene?.omitted&&(joint()||active===items[1])?"The true path is missing.":""
    SkyStudio.open({items:list,examples,utc,caption,warning,trigger})
  }
  for(const id of ["limit-open","limit-miss"])$(id).onclick=()=>inspectLimits($(id))
  $("predict").onclick=()=>{
    if(active&&!$("test-invite").hidden)SkyLab.open(active,items.indexOf(active),!!scene?.donor&&active===items[1])
  }
  $("continuous").onclick=()=>{$("mode").value="recording";demo()}
  $("candidate").onchange=()=>{render();seek(Number($("seek").value))}
  $("seek").oninput=()=>{if(active){stop();seek(Number($("seek").value))}}
  function skip(to){
    if(!active||!Number.isFinite(to))return
    stop();seek(Math.max(0,Math.min(active.y.length/M.rate,to)))
    speak($("seek").getAttribute("aria-valuetext"))
  }
  $("seek").onkeydown=e=>{
    if(e.ctrlKey||e.altKey||e.metaKey)return
    if(e.key===" "){e.preventDefault();if(!e.repeat)$("play").click()}
    else if(e.shiftKey&&["ArrowRight","ArrowLeft"].includes(e.key)){
      e.preventDefault();skip(Number($("seek").value)+(e.key==="ArrowRight"?5:-5))
    }
  }
  $("previous").onclick=()=>skip(Number($("seek").value)-5)
  $("next").onclick=()=>skip(Number($("seek").value)+5)
  $("nearest").onclick=()=>skip(V.nearest())
  $("spectrum").onclick=e=>{
    if(!active)return
    const box=$("spectrum").getBoundingClientRect()
    const fraction=Math.max(0,Math.min(1,(e.clientX-box.left)/box.width))
    stop();seek(fraction*active.y.length/M.rate)
  }
  $("listen").onchange=()=>show(-1)
  $("extend").onclick=()=>scene?.mirrored?execute(scene.omitted?"mirror":"omit"):execute("short",true)
  $("add").onclick=()=>extras(Math.min(extra+1,2))
  $("remove").onclick=()=>extras(Math.max(0,extra-1))
  $("edit").onclick=()=>{
    clearResults();form(true);status("Edit the selections, then compare again.")
    jump(recording?"editor":"setup-title")
  }
  $("mode").onchange=demo
  $("reset").onclick=$("clear").onclick=()=>{resetDemo();jump("choose")}
  $("cancel").onclick=()=>{
    clearResults();status("Comparison stopped.")
    if($("setup").hidden){$("reset").hidden=false;jump("reset")}
    else jump("setup-title")
  }
  $("play").onclick=()=>{
    if(ctx){stop();return}
    if(active)playAudio(active.y,Number($("seek").value),seek,null,V.correction())
  }
  $("correct").onclick=()=>{
    if(!active||$("correct").hidden)return
    const played=!!ctx
    stop()
    const selected=$("correct").getAttribute("aria-pressed")!=="true"
    $("correct").setAttribute("aria-pressed",String(selected))
    $("adjusted").hidden=!selected
    speak(selected?"Doppler correction on. All sound is retimed.":"Playing at the original timing.")
    if(played)$("play").click()
  }
  function moments(){
    if($("limit-open").hidden||!active||!$("cancel").hidden)return
    $("limit-open").click()
    if($("why").open&&!$("limit-ready").hidden&&!$("limit-plot").hidden){
      const panel=$("moment-check")
      panel.open=true;panel.ontoggle()
      panel.querySelector("summary").focus({preventScroll:true})
      $("limit-plot").scrollIntoView({block:"start"})
    }
  }
  $("hear-moments").onclick=moments
  function openReach(bias=false,clock=false){
    if(!active||!$("cancel").hidden||!$("no").hidden||$("reach-open").hidden)return
    stop()
    const selected=joint()?items:[active]
    const sample=!clip&&selected.every((p,i)=>sampleIds.get(p)===i)
    const label=clip?"Local recording":"Simulation"
    const j=joint()||active===items[1]
    const warning=j&&scene?.slip?"The passes have different clock corrections.":
      j&&scene?.donor?"The two sounds came from different places.":
      j&&scene?.omitted?"The generating flight is missing.":
      !joint()&&items.length>1?"Only pass "+(items.indexOf(active)+1)+" is selected.":""
    return SkyReachView.open(selected,label,sample,warning,$("reach-open"),recording?recording.utc:selected[0].utc,bias,clock)
  }
  $("reach-open").onclick=()=>openReach()
  $("budget-cases").onclick=()=>SkyTimeCases.open($("budget-cases"))
  $("unheard-open").onclick=()=>{
    if(items.length<2||!$("cancel").hidden)return
    const caution=scene?.slip?"Simulation with a four-second error in the second flight’s clock. These two passes do not share one correction.":scene?.donor?"Simulation with swapped audio. The two sounds came from different places.":
      scene?.omitted?"Simulation with a missing flight. Any common answer is false.":
      combined?.reason?"No shared fit. This test cannot turn a refusal into a match.":""
    return SkyUnheard.open(items,clip?"Local recording":"Simulation",caution,scene?.slip||0)
  }
  $("help").onclick=()=>{
    stop()
    $("guide-reach").hidden=!active||!$("no").hidden||$("reach-open").hidden||!$("cancel").hidden
    $("guide-holdout").hidden=items.length<2||!$("cancel").hidden
    $("guide-twins").hidden=$("twins-open").hidden||!!clip||!!recording||!$("cancel").hidden
    $("guide-moments").hidden=$("limit-open").hidden||!active||!sampleIds.has(active)||!$("cancel").hidden
    $("guide").showModal()
    $("guide").scrollTop=0
  }
  $("guide-reach").onclick=()=>{$("guide").close();$("reach-open").click()}
  $("guide-holdout").onclick=()=>{$("guide").close();$("unheard-open").click()}
  $("guide-twins").onclick=()=>{$("guide").close();$("twins-open").click()}
  $("guide-moments").onclick=()=>{$("guide").close();moments()}
  $("close").onclick=()=>$("guide").close()
  if(location.protocol!=="file:"){
    $("map-link").href="./explorer.html"
    $("guide-study").href="./explorer.html#prediction"
    $("study-link").href="./explorer.html#benchmarks"
    $("guide-arrival").href="./explorer.html#arrival"
    $("guide-live").href="./explorer.html#live"
  }
  document.addEventListener("dragover",e=>{e.preventDefault();$("drop").hidden=false})
  document.addEventListener("dragleave",e=>{if(!e.relatedTarget)$("drop").hidden=true})
  document.addEventListener("drop",e=>{
    e.preventDefault();$("drop").hidden=true
    prepareFiles(e.dataTransfer?.files)
  })
  document.addEventListener("visibilitychange",()=>{if(document.hidden)stop()})
  window.addEventListener("pagehide",reset)
  window.addEventListener("pageshow",e=>{if(e.persisted)resetDemo()})
  // Only fixed teaching examples can open via a link. No inputs, times,
  // file names or location parameters are read from the URL.
  const actions={"#refine":"refine","#reach":"reach","#clock-test":"clock","#clock-bias":"bias","#unheard":"hold","#turning":"turning","#clock-fault":"fault"}
  const examples=["#clock-cases","#twins","#limits","#moments","#pair-check","#precision","#swap","#mirror"]
  function launch(hash){
    if(Object.hasOwn(actions,hash))return guided(actions[hash])
    if(hash==="#clock-cases"){$("mode").value="cases";return demo()}
    if(hash==="#precision"||hash==="#mirror"){
      $("mode").value=hash.slice(1);return demo()
    }
    if(hash==="#swap"){
      $("mode").value="scene";demo();$("scene-false").click();return
    }
    $("mode").value="crossing"
    const ready=demo(),token=epoch
    if(!examples.includes(hash))return
    Promise.resolve(ready).then(()=>{
      if(epoch!==token||clip||scene||recording||items.length!==1)return
      if(hash==="#pair-check")SkyPairs.example()
      else if(hash==="#moments")moments()
      else $(hash==="#twins"?"twins-open":"limit-open").click()
    })
  }
  window.addEventListener("hashchange",()=>{
    const hash=location.hash
    if(!Object.hasOwn(actions,hash)&&!examples.includes(hash))return
    if(clip){speak("The example link was ignored to keep your local recording open.");return}
    if($("guide").open)$("guide").close()
    launch(hash)
  })
  launch(location.hash)
})()
