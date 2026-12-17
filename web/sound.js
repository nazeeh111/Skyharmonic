/* Two separate paths. The microphone is muted unless explicitly monitored. It is
   a transient local analyser with no recording, persistence or callbacks to
   the flight code. No coordinates, aircraft identifiers or clock are needed. */
const SkySound=(()=>{
  "use strict"
  const length=10, speedOfSound=340, sampleRate=24000
  const clamp=(x,a,b)=>Math.max(a,Math.min(x,b))
  function parameters(point,model=""){
    if(!point||point[8]||!Number.isFinite(point[4])||point[4]<35||point[4]>600)return null
    const speed=point[4]*.514444
    const h=point[7]??point[3]
    if(!Number.isFinite(h))return null
    // A fixed virtual listener below the modeled path. Pressure or geometric
    // height is a scale for this illustration, never height above a real site.
    const height=Math.max(280,h*.3048)
    const distance=Math.hypot(height,460)
    const fan=/^(AT|DH)/.test(model)?108:/^(B7[478]|A3[3458])/.test(model)?142:174
    return {speed,distance,base:fan+speed*.077,east:Number.isFinite(point[5])?Math.sin(point[5]*Math.PI/180):0,
      scale:clamp(2.3*distance/speed/5,1,18)}
  }
  function motion(k,second){
    // Solve the travel-time equation with zero at the arrival of the
    // closest emitted sound. Only the gesture is accelerated, never pitch.
    const dt=(second-length/2)*k.scale+k.distance/speedOfSound
    const b=k.speed/speedOfSound
    const emission=(dt-Math.hypot(b*dt,Math.sqrt(1-b*b)*k.distance/speedOfSound))/(1-b*b)
    const along=emission*k.speed
    const r=Math.hypot(along,k.distance)
    return {pitch:k.base/(1+b*along/r),pan:.91*along/r*k.east,
      gain:Math.pow(k.distance/r,.92),phase:second<4.7?"Approach":second>5.3?"Departing":"Overhead"}
  }
  function render(k,left,right){
    // Soft harmonic tones and filtered turbulence. A deterministic noise
    // source makes identical frames reproduce the same preview.
    let seed=921514,phase=0,bass=0,hiss=0,broad=0
    const block=120
    const tau=Math.PI*2
    for(let start=0;start<left.length;start+=block){
      const p=motion(k,start/sampleRate),q=motion(k,(start+block)/sampleRate)
      const angle=(1+p.pan)*Math.PI/4
      const gl=Math.cos(angle),gr=Math.sin(angle)
      for(let i=start;i<Math.min(start+block,left.length);i++){
        const t=i/sampleRate, mix=(i-start)/block
        const hz=p.pitch+(q.pitch-p.pitch)*mix
        phase+=tau*hz/sampleRate
        seed=(Math.imul(1664525,seed)+1013904223)>>>0
        const white=seed/2147483648-1
        bass+=.041*(white-bass)
        broad+=.22*(white-broad)
        hiss+=(.27+.4*p.gain)*(white-hiss)
        const fan=.14*Math.sin(phase)+.055*Math.sin(phase*2.004)+.026*Math.sin(phase*4.017)
        const engine=.10*Math.sin(phase*.51)+fan*(.75+.12*Math.sin(5.3*t))
        const noise=1.22*bass+.45*broad+.25*(hiss-broad)
        const fade=Math.sin(Math.PI/2*clamp(Math.min(t,length-t)/.65,0,1))
        const s=.55*Math.tanh(engine+noise)*fade*fade*(p.gain+(q.gain-p.gain)*mix)
        left[i]=s*gl;right[i]=s*gr
      }
    }
  }
  function atAirport(k,p,airport){
    if(!k||!airport||!Number.isFinite(p[5]))return null
    const radians=Math.PI/180
    const dx=((p[2]-airport[5]+540)%360-180)*111200*Math.cos(airport[6]*radians)
    const dy=(p[1]-airport[6])*111200
    const range=Math.hypot(dx,dy,k.distance)
    const radial=k.speed*(dx*k.east+dy*Math.cos(p[5]*radians))/range
    return {pitch:k.base/(1+radial/speedOfSound),pan:clamp(dx/range,-1,1),
      volume:.08+.35/(1+range/17000),seconds:range/speedOfSound,
      direction:Math.abs(radial)<8?"Crossing":radial>0?"Departing":"Approaching"}
  }
  function create({element,consent,notify,redraw}){
    const el=element,preview=el("hear"),mic=el("mic"),canvas=el("sound-plot")
    const title=el("sound-label"),sub=el("sound-note"),volume=el("sound-volume")
    let monitoring=false
    let mode="idle",epoch=0,ctx=null,stream=null,node=null,gain=null,analyser=null
    let tuning=null,station=null,voices=[]
    let point=null,focus=null,activeID=null,animation=0,limit=0,latest=0,selected=null
    const close=stream=>stream?.getTracks().forEach(track=>track.stop())
    const warn=message=>{stop();notify(message,true)}
    function control(){
      const listening=mode==="mic"||mode==="request",synth=mode==="synth"
      el("sound-strip").dataset.mode=mode
      preview.disabled=!synth&&(!selected||listening)
      el("hear-name").textContent=synth?"Stop":station?"Hear live":"Hear flight"
      preview.title=station?"Follow the selected flight with a synthesized tone from each live report":"Play a 10-second synthesized pass based on this flight"
      preview.setAttribute("aria-pressed",String(synth))
      el("mic-name").textContent=listening?"Stop mic":"Local mic"
      mic.setAttribute("aria-pressed",String(listening))
      volume.hidden=!synth&&!(mode==="mic"&&monitoring)
      canvas.hidden=mode==="idle"||mode==="request"
      el("other-flight").hidden=mode!=="idle"||!!selected
      if(mode==="idle"){
        title.textContent=selected?focus.call+(station?" · Live synth":" · Synthesized flyby"):!point?"No position":"No flyby data"
        sub.textContent=selected?(station?"Relative to "+station.code:"10 seconds · stereo"):"Choose a moving flight"
      }else if(listening){
        title.textContent=mode==="request"?"Waiting for permission":monitoring?"Mic · headphones":"Mic on · device only"
        sub.textContent=mode==="request"?"Cancel at any time":"Listening locally"
      }
    }
    function stop(){
      epoch++
      if(animation)cancelAnimationFrame(animation)
      clearTimeout(limit)
      animation=0;limit=0
      window.navigator.mediaDevices?.removeEventListener?.("devicechange",stop)
      if(monitoring){
        volume.max="100";volume.value=volume.dataset.before||"42"
        volume.setAttribute("aria-label","Flyby volume")
        monitoring=false
      }
      const old=node,s=stream,context=ctx
      node=stream=ctx=analyser=gain=null
      if(old){
        old.onended=null
        try{old.stop?.()}catch{}
        old.disconnect()
      }
      for(const voice of voices){try{voice.stop();voice.disconnect()}catch{}}
      voices=[];tuning=null
      close(s)
      if(context)context.close().catch(()=>{})
      canvas.width=canvas.width
      mode="idle";activeID=null
      control()
    }
    function context(){
      const API=window.AudioContext||window.webkitAudioContext
      if(!API)throw Error("Audio needs a browser with Web Audio support.")
      return new API()
    }
    function plot(values,color){
      const width=canvas.clientWidth||148,height=canvas.clientHeight||30
      const d=clamp(window.devicePixelRatio||1,1,2)
      if(canvas.width!==Math.round(width*d)||canvas.height!==Math.round(height*d)){
        canvas.width=Math.round(width*d);canvas.height=Math.round(height*d)
      }
      const c=canvas.getContext("2d")
      if(!c)return
      c.setTransform(d,0,0,d,0,0);c.clearRect(0,0,width,height)
      c.fillStyle=color
      const n=clamp(Math.floor(width/4),8,94)
      for(let i=0;i<n;i++){
        const a=Math.floor((i/n)**2*(values.length-1)),b=Math.ceil(((i+1)/n)**2*values.length)
        let m=0
        for(let j=a;j<b;j++)m=Math.max(m,values[j]||0)
        // Audio magnitudes are already expressed on a decibel scale.
        // Keep room above broadband noise so individual harmonics stand out.
        const r=Math.max(2,(height-2)*(m/255)**1.8)
        c.fillRect(i*width/n,(height-r)/2,Math.max(1,width/n-1.5),r)
      }
    }
    function monitor(id,k=null,start=0){
      if(k||tuning){
        analyser.maxDecibels=-12
        analyser.minDecibels=-68
        analyser.smoothingTimeConstant=.50
      }
      const bins=new Uint8Array(analyser.frequencyBinCount)
      const step=ctx.sampleRate/analyser.fftSize
      const maxBin=Math.min(bins.length,Math.ceil(2200/step))
      latest=-100
      function draw(now){
        if(id!==epoch)return
        if(document.hidden)return stop()
        animation=requestAnimationFrame(draw)
        if(now-latest<50)return
        latest=now
        analyser.getByteFrequencyData(bins)
        plot(bins.subarray(Math.max(1,Math.ceil(45/step)),maxBin),mode==="synth"?"#75e3ce":"#f4c36b")
        if(tuning)return
        if(k){
          const t=clamp(ctx.currentTime-start,0,length),m=motion(k,t)
          sub.textContent=m.phase+" · "+Math.round(m.pitch)+" Hz"
          title.textContent=focus.call+" · Synth · "+Math.max(0,Math.ceil(length-t))+"s"
        }else{
          let best=Math.max(1,Math.ceil(45/step))
          for(let i=best+1;i<maxBin;i++)if(bins[i]>bins[best])best=i
          sub.textContent=bins[best]>28?"Peak "+Math.round(best*step)+" Hz · ambient":"Quiet · ambient"
        }
      }
      animation=requestAnimationFrame(draw)
    }
    function ambient(){
      // Only report-supported states drive the tone. Smooth parameter
      // transitions are audible fades, never new positions on the map.
      analyser=ctx.createAnalyser();analyser.fftSize=2048
      gain=ctx.createGain();gain.gain.value=Number(volume.value)/100
      const pan=ctx.createStereoPanner(),level=ctx.createGain()
      level.gain.value=0;level.connect(pan);pan.connect(analyser)
      analyser.connect(gain);gain.connect(ctx.destination)
      const harmonics=[[.5,.19],[1,.43],[1.008,.16],[2.01,.13],[3.024,.09]]
      for(const [,weight] of harmonics){
        const oscillator=ctx.createOscillator(),amp=ctx.createGain()
        amp.gain.value=weight;oscillator.connect(amp);amp.connect(level)
        oscillator.start();voices.push(oscillator)
      }
      tuning=state=>{
        const at=ctx.currentTime
        for(const [i,v] of voices.entries())v.frequency.setTargetAtTime(state.pitch*harmonics[i][0],at,.13)
        pan.pan.setTargetAtTime(state.pan,at,.18)
        level.gain.setTargetAtTime(state.volume,at,.16)
        title.textContent=focus.call+" · "+station.code+" synth"
        sub.textContent=state.direction+" · "+Math.round(state.pitch)+" Hz"
      }
      tuning(station)
    }
    async function hear(){
      if(mode==="synth"){stop();return}
      if(mode!=="idle"||!selected)return
      const id=++epoch,k=selected,isLive=!!station
      activeID=focus.id;mode="synth";control()
      title.textContent=focus.call+" · Synth"
      sub.textContent="Preparing flyby…"
      try{
        ctx=context()
        await ctx.resume()
        if(id!==epoch)return
        if(isLive){
          if(!station){stop();return}
          ambient();monitor(id);return
        }
        const buffer=ctx.createBuffer(2,sampleRate*length,sampleRate)
        render(k,buffer.getChannelData(0),buffer.getChannelData(1))
        node=ctx.createBufferSource();node.buffer=buffer
        analyser=ctx.createAnalyser();analyser.fftSize=2048
        gain=ctx.createGain();gain.gain.value=Number(volume.value)/100
        node.connect(analyser);analyser.connect(gain);gain.connect(ctx.destination)
        node.onended=()=>{if(id===epoch)stop()}
        const start=ctx.currentTime
        node.start();monitor(id,k,start)
      }catch{if(id===epoch)warn("Audio unavailable. Check this browser’s sound permissions.")}
    }
    async function listen(withAudio=false){
      if(mode!=="idle")return
      mode="request";const id=++epoch;control()
      if(!window.isSecureContext||!window.navigator.mediaDevices?.getUserMedia){
        warn("Microphone access requires HTTPS or localhost. The synthesized flyby still works.");return
      }
      try{
        ctx=context()
        const ready=ctx.resume().then(()=>true,()=>false)
        const media=window.navigator.mediaDevices.getUserMedia({audio:true,video:false})
        // A permission prompt can resolve after cancellation or navigation.
        const candidate=await media
        if(id!==epoch||document.hidden){close(candidate);if(id===epoch)stop();return}
        stream=candidate
        limit=setTimeout(()=>{if(id===epoch){stop();notify("Microphone stopped after 15 minutes.")}},900000)
        for(const track of stream.getAudioTracks())track.onended=()=>{if(id===epoch)stop()}
        if(!await ready)throw Error("Audio disabled")
        if(id!==epoch)return
        node=ctx.createMediaStreamSource(stream)
        analyser=ctx.createAnalyser();analyser.fftSize=4096
        analyser.smoothingTimeConstant=.65
        node.connect(analyser)
        if(withAudio){
          // Deliberate local monitoring only, with a separate low gain cap.
          // Some browsers do not report all headphone route changes.
          monitoring=true
          volume.dataset.before=volume.value
          volume.max="18";volume.value="6"
          volume.setAttribute("aria-label","Local microphone monitor volume")
          gain=ctx.createGain()
          gain.gain.value=.06
          analyser.connect(gain);gain.connect(ctx.destination)
          window.navigator.mediaDevices.addEventListener?.("devicechange",stop)
        }
        mode="mic";control();monitor(id)
      }catch(e){
        if(id===epoch)warn(e.name==="NotAllowedError"?"Microphone permission denied. You can still hear a synthesized flyby.":"No working microphone found. Check the input device and try again.")
      }
    }
    preview.onclick=hear
    volume.oninput=()=>{if(gain)gain.gain.setTargetAtTime(clamp(Number(volume.value)/100,0,monitoring ? .18 : 1),ctx.currentTime,.03)}
    mic.onclick=()=>{
      if(mode==="mic"||mode==="request"){stop();return}
      if(mode==="synth")stop()
      consent(listen)
    }
    el("other-flight").onclick=redraw
    window.addEventListener("pagehide",stop)
    document.addEventListener("visibilitychange",()=>{if(document.hidden)stop()})
    control()
    return {stop,update(f,p,airport){
      const k=parameters(p,f?.model)
      const state=atAirport(k,p,airport)
      station=state?{...state,code:airport[0]}:null
      point=p;focus=f;selected=k
      if(tuning&&!station){stop();return}
      if(mode==="synth"&&(!k||f?.id!==activeID)){stop();return}
      if(tuning)tuning(station)
      if(mode==="idle")control()
    }}
  }
  return {parameters,motion,render,create,atAirport,length,sampleRate}
})()
