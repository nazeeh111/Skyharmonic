/* Inspect two frames in an existing pitch fit. No samples are changed
   or passed back to the matcher. Playback requires an explicit action. */
const SkyMoments=(()=>{
  "use strict"
  const {rate}=SkyMatch
  const $=id=>document.getElementById(id)
  const pct=b=>"±"+(b/100).toFixed(2)+"%"
  const text=(id,v)=>{$(id).textContent=v}
  const actions=["moment-original","moment-corrected"]
  let stop,listen,active=null,playing=null

  // SkyLimits.ticks includes the exact tie comparison on two binary
  // values. The inputs are already corrected, so the log factor is zero.
  function ticks(a,b){
    return SkyLimits.ticks(Math.log(b)-Math.log(a),{ix:[0,1],hz:[a,b],curve:[0,0]},0)
  }
  function inspect(samples,target){
    const sorted=[...samples].sort((a,b)=>a.hz-b.hz||a.i-b.i)
    if(!Number.isInteger(target)||target<0||target>500||sorted.length<3||
      !sorted.every(s=>s.hz>0&&Number.isFinite(s.hz)))throw Error("No pitch sample pair.")
    const first=sorted[0],last=sorted.at(-1)
    const pair=[first,last].sort((a,b)=>a.i-b.i)
    let start=0,longest=0
    for(const [end,sample] of sorted.entries()){
      while(start<end&&ticks(sorted[start].hz,sample.hz)>target)start++
      longest=Math.max(longest,end-start+1)
    }
    return {pair,limit:ticks(first.hz,last.hz),edits:sorted.length-longest,
      omit:Math.min(ticks(sorted[1].hz,last.hz),ticks(first.hz,sorted.at(-2).hz))}
  }
  function segment(y,sample,fit){
    const start=sample.t-.375,end=sample.t+.375
    if(start<0||end*rate>y.length)return null
    const source=y.subarray(Math.round(rate*start),Math.round(rate*end))
    if(!fit)return new Float32Array(source)
    const warp=SkyListening.correction({...fit,offset:fit.offset+start},.75)
    if(!warp||!(warp.seconds>0&&warp.seconds<3))return null
    const out=new Float32Array(Math.round(warp.seconds*rate))
    for(let j=0;j<out.length;j++){
      const x=Math.min(source.length-1,Math.max(0,warp.cursor(j/rate)*rate))
      const i=Math.floor(x)
      out[j]=source[i]+((source[i+1]??source[i])-source[i])*(x-i)
    }
    return out
  }
  // Time in the recording is preserved for the original. For the
  // corrected audition, play each window on its own emission clock.
  function audio(y,pair,fit){
    const pieces=pair.map(s=>segment(y,s,fit))
    if(!pieces.every(Boolean))return null
    const gap=Math.round(.3*rate),n=pieces[0].length+gap+pieces[1].length
    const out=new Float32Array(n)
    for(const [i,a] of pieces.entries()){
      const at=i?n-a.length:0
      for(let k=0;k<a.length;k++)out[at+k]=a[k]*Math.min(1,k/64,(a.length-1-k)/64)
    }
    return out
  }
  function reset(close=true){
    if(playing!==null)stop()
    active=null
    if(close){
      $("moment-check").open=false
      $("moment-pick").value="0"
      $("moment-goal").value="25"
    }
    for(const id of ["moment-description","moment-effect","moment-status","moment-values"])text(id,"")
    for(const id of actions)$(id).disabled=true
  }
  function render(list,places,y){
    reset(false)
    if(!$("moment-check").open||!list.length)return null
    $("moment-options").hidden=list.length<2
    if(list.length<2)$("moment-pick").value="0"
    const chosen=Number($("moment-pick").value),item=list[chosen],p=places[chosen]
    const target=Number($("moment-goal").value),data=inspect(item.samples,target)
    const fit={track:item.track,c:item.c,x:p.x,y:p.y,offset:p.offset}
    const tag=chosen?"B":"A",n=item.samples.length
    text("moment-description",tag+" · Path "+(item.id+1)+" · "+item.c+" m/s. The lowest and highest corrected pitches set the limit for these "+n+" samples.")
    const rows=$("moment-values")
    for(const [j,q] of data.pair.entries()){
      const tr=document.createElement("tr")
      for(const [k,value] of [(j?"2":"1")+" · "+q.t.toFixed(3)+" s",(q.hz*q.ratio).toFixed(2),q.hz.toFixed(2)].entries()){
        const cell=document.createElement(k?"td":"th")
        if(!k)cell.scope="row"
        cell.textContent=value;tr.append(cell)
      }
      rows.append(tr)
    }
    text("moment-effect","This fit needs "+pct(data.limit)+". "+
      (data.omit<data.limit?"Leaving out one extreme could lower that to "+pct(data.omit)+". ":
        "Dropping any one sample leaves that limit unchanged. ")+
      (data.edits?"At "+pct(target)+", at least "+data.edits+" of "+n+" samples would have to change.":
        "All "+n+" samples fit at "+pct(target)+"."))
    const sounds=[audio(y,data.pair,null),audio(y,data.pair,fit)]
    active={sounds}
    actions.forEach((id,i)=>{$(id).disabled=!sounds[i]})
    text("moment-status",!sounds[0]?"The two full listening windows are unavailable.":
      !sounds[1]?"The flight path does not cover both listening windows. Original sound only.":
      "Two 0.75 s excerpts in time order. Correction retimes all sound, including background noise.")
    return {chosen,pair:data.pair}
  }
  function play(i){
    const same=playing===i
    stop()
    if(same||!active?.sounds[i])return
    const id=actions[i],before=$(id).textContent
    playing=i;$(id).setAttribute("aria-pressed","true");text(id,"Stop playback")
    listen(active.sounds[i],()=>{
      playing=null;$(id).setAttribute("aria-pressed","false");text(id,before)
    })
  }
  function init(callbacks,refresh){
    stop=callbacks.stop;listen=callbacks.listen
    $("moment-check").ontoggle=refresh
    $("moment-goal").onchange=$("moment-pick").onchange=refresh
    actions.forEach((id,i)=>{$(id).onclick=()=>play(i)})
  }
  return {init,reset,render,inspect,audio}
})()
