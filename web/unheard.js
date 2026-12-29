/* A new test on fixed, already selected windows. No recording or previous
   combined answer is available inside the prediction worker. */
const SkyUnheard=(()=>{
  "use strict"
  const $=id=>document.getElementById(id)
  const text=(id,s)=>{$(id).textContent=s}
  const dlg=$("unheard"),M=SkyMatch,X=SkyTransfer
  const names={traffic:"Traffic alone",place:"Place only",clock:"Time only",both:"Place and time"}
  let session=null,anchor=null,held=null,forecast=null,reading=null,comparison=null
  let stop,listen,pending=false,playing=false,serial=0,rotation=null,overlay=false
  function shifted(i){
    return reading.values[(i+rotation.other.offset)%reading.values.length]
  }
  const signed=(x,d=0)=>(x<0?"−":x>0?"+":"")+Math.abs(x).toFixed(d)
  const pct=x=>(Math.abs(x)<.05?"0.0":signed(x,1))+"%"
  const percent=x=>(x>0&&x<.0005?"<0.1":(100*x).toFixed(1))+"%"
  const pairLabel=([a,b])=>(.375+a/4).toFixed(2)+"–"+(.375+b/4).toFixed(2)+" s"
  const key=()=>$("unheard-model").value
  const time=()=>$("unheard-seek").valueAsNumber
  const normal="#81efd1",light="#c9dce7",amber="#ffc784",deep="#0b161e"
  function stroke(c,points,color,width,dashed=false){
    c.beginPath();c.lineWidth=width;c.strokeStyle=color;c.setLineDash(dashed?[12,11]:[])
    for(let j=0;j<points.length;j++)j?c.lineTo(...points[j]):c.moveTo(...points[j])
    c.stroke();c.setLineDash([])
  }
  function graph(){
    if(!reading?.scores)return
    const chosen=key(),bands=reading.scores[chosen].bands
    const reference=reading.scores.traffic.bands
    const visible=!!reading.revealed
    const canvas=$("unheard-chart"),c=canvas.getContext("2d"),w=canvas.width,h=canvas.height
    const list=[0,...bands.flat(),...reference.map(b=>b[1]),...(visible?reading.values.filter(Number.isFinite):[])]
    const lo=Math.min(...list),hi=Math.max(...list)
    const step=[1,2,5,10,20,25,50,100,250,500,1000].find(s=>(hi-lo)/s<=4)||1000
    const l=Math.floor(lo/step)*step,u=Math.max(l+step,Math.ceil(hi/step)*step)
    const phone=window.innerWidth<=600
    const x=j=>(phone?134:103)+(w-(phone?178:148))*j/16
    const y=z=>32+(h-118)*(u-z)/(u-l)
    c.fillStyle=deep;c.fillRect(0,0,w,h)
    c.font=(phone?"34px":"25px")+" 'Public Sans',sans-serif"
    c.textBaseline="middle";c.textAlign="right"
    for(let value=l;value<=u;value+=step){
      c.fillStyle=light;c.fillText(value+"%",x(0)-18,y(value))
      stroke(c,[[x(0),y(value)],[x(16),y(value)]],value===0?"#5d7989":"#2b404d",2)
    }
    c.textAlign="center";c.fillStyle=light
    for(const j of [0,4,8,12,16]){
      c.fillText((.375+reading.pairs[j][0]/4).toFixed(1)+"s",x(j)-(j===16?16:0),h-36)
    }
    const line=(data,j)=>data.map((q,i)=>[x(i),y(q[j])])
    const fill=[...line(bands,0),...line(bands,2).reverse()]
    c.beginPath();c.moveTo(...fill[0]);for(const p of fill.slice(1))c.lineTo(...p)
    c.closePath();c.fillStyle="#264d50";c.fill()
    stroke(c,line(bands,0),"#408582",2)
    stroke(c,line(bands,2),"#408582",2)
    if(chosen!=="traffic")stroke(c,line(reference,1),light,3.5,true)
    stroke(c,line(bands,1),normal,5)
    const index=time()
    stroke(c,[[x(index),16],[x(index),h-67]],"#f5fafcaa",2)
    if(visible){
      for(const [i,v] of reading.values.entries()){
        if(v==null)continue
        c.beginPath();c.arc(x(i),y(v),i===index?11:7.5,0,Math.PI*2)
        c.fillStyle=amber;c.fill();c.lineWidth=3;c.strokeStyle=deep;c.stroke()
      }
    }
    if(overlay){
      for(let k=0;k<reading.values.length;k++){
        const u=x(k),v=y(shifted(k)),a=8
        stroke(c,[[u-a,v-a],[u+a,v+a]],"#e5b8fc",4)
        stroke(c,[[u+a,v-a],[u-a,v+a]],"#e5b8fc",4)
      }
    }
    const [low,median,high]=bands[index],interval=pairLabel(reading.pairs[index])
    text("unheard-at",interval+(visible?" · "+(reading.values[index]===null?"No pitch pair":"Measured "+pct(reading.values[index])):""))
    text("unheard-point","Predicted "+pct(median)+" · Middle 80% from "+pct(low)+" to "+pct(high))
    if(overlay)$("unheard-point").textContent+=" · Shifted "+pct(shifted(index))
    $("unheard-rotated").hidden=!overlay
    const label=$("unheard-at").textContent+". "+$("unheard-point").textContent
    $("unheard-seek").setAttribute("aria-valuetext",label)
    canvas.setAttribute("aria-label",names[chosen]+", predicted change by interval start. "+label)
    $("unheard-observed").hidden=!visible
    const observed=visible?reading.values[index]:null
    const dual=observed!==null
    const valid=SkyInterval.available(median,observed)
    $("unheard-tone").disabled=!valid
    text("unheard-tone",dual?"Compare tones":"Hear prediction")
    text("unheard-tone-note",!valid?"Outside the listening range.":dual?
      "Compare tones plays the prediction first, then the measured change. Both start at 240 Hz and last one second. Hear interval plays the recording.":
      "Hear the predicted change on a one-second tone starting at 240 Hz. The original pitch stays unknown.")
    $("unheard-ref").hidden=chosen==="traffic"
    if($("unheard-table").open)rows()
  }
  function tr(parent,labels){
    const row=document.createElement("tr")
    for(const [i,label] of labels.entries()){
      const th=!i||parent.tagName==="THEAD"
      const cell=document.createElement(th?"th":"td")
      if(th)cell.scope=parent.tagName==="THEAD"?"col":"row"
      cell.textContent=label
      row.append(cell)
    }
    parent.append(row)
  }
  function rows(){
    const target=$("unheard-values")
    target.replaceChildren()
    if(!reading?.scores||!$("unheard-table").open)return
    const table=document.createElement("table"),head=document.createElement("thead"),body=document.createElement("tbody")
    table.setAttribute("aria-label",names[key()]+" · change in pitch")
    tr(head,["Interval","10th","Median","90th",...(reading.revealed?["Measured"]:[]),...(overlay?["Shifted"]:[])])
    const data=reading.scores[key()].bands
    for(const [i,p] of reading.pairs.entries()){
      const row=[pairLabel(p),...data[i].map(pct)]
      if(reading.revealed)row.push(reading.values[i]===null?"—":pct(reading.values[i]))
      if(overlay)row.push(pct(shifted(i)))
      tr(body,row)
    }
    table.append(head,body);target.append(table)
  }
  function clocks(){
    if(!comparison?.mass)return
    const canvas=$("unheard-bars"),c=canvas.getContext("2d"),w=canvas.width,h=canvas.height
    const step=w/121,peak=Math.max(...comparison.mass)
    c.fillStyle=deep;c.fillRect(0,0,w,h)
    const selected=$("unheard-offset").valueAsNumber+60
    for(const [j,v] of comparison.mass.entries()){
      const height=(h-20)*v/peak
      c.fillStyle=comparison.retained[j]?normal:"#7291a5"
      c.fillRect(j*step+1,h-height,step-2,height)
    }
    c.fillStyle="#ccdce6";c.fillRect(60.5*step-1.5,0,3,h)
    c.strokeStyle=amber;c.lineWidth=4;c.strokeRect(selected*step+2,2,step-4,h-4)
    const message=signed(selected-60)+" s · "+percent(comparison.mass[selected])+" of the weight"+
      (comparison.retained[selected]?" · In the 90% set":" · Outside the 90% set")
    text("unheard-offset-info",message)
    $("unheard-offset").setAttribute("aria-valuetext",message)
    canvas.setAttribute("aria-label","Additional correction from minus 60 to plus 60 seconds. "+message)
    text("unheard-peak",selected===60+comparison.mode&&comparison.mode?"Back to zero":"Strongest offset")
    $("unheard-peak").disabled=comparison.mode===0&&selected===60
  }
  function ranges(mask){
    const out=[]
    for(let i=0;i<mask.length;i++){
      if(!mask[i])continue
      const first=i
      while(mask[i+1])i++
      out.push(first===i?signed(i-60):signed(first-60)+" to "+signed(i-60))
    }
    return out.join(", ")+" s"
  }
  function diagnose(){
    $("unheard-clock").hidden=false
    comparison=held.result.joint?X.offsets(anchor,held.result.joint):null
    const available=!!comparison?.mass
    $("unheard-clock-details").hidden=!available
    const heading=$("unheard-consistency")
    heading.classList.toggle("bad",!comparison?.zero)
    if(!available){
      heading.textContent=comparison?.reason||"The withheld pass has no individual fit. The clock comparison is unresolved."
      return
    }
    const q=comparison
    heading.textContent=(q.zero?q.count===1?"Zero is the only difference in the 90% set.":"The 90% set includes zero and "+(q.count-1)+" other "+(q.count===2?"difference.":"differences.")+" The clock remains unresolved.":
      "Clock conflict. Zero is outside the 90% set.")+" Strongest difference "+signed(q.mode)+" s."
    text("unheard-alternatives","Clock differences in the 90% set · "+ranges(q.retained))
    if(session.slip){
      const required=held===session.items[1]?session.slip:-session.slip
      $("unheard-injected").hidden=false
      text("unheard-injected","Known simulation change · The relative clock correction is "+signed(required)+" s. "+
        (q.retained[60+required]?"It is in the 90% set. ":"It is outside the 90% set. ")+
        (q.mode*required<0?"The strongest offset points in the wrong direction.":
          q.mode!==required?"The strongest offset misses the planted correction.":"The strongest offset matches this example."))
    }
    $("unheard-offset").value="0";clocks()
  }
  function resetAudio(){
    playing=false;text("unheard-hear","Hear interval")
    text("unheard-tone",reading?.revealed&&reading?.values?.[time()]!=null?"Compare tones":"Hear prediction")
    $("unheard-tone").setAttribute("aria-pressed","false")
    $("unheard-hear").setAttribute("aria-pressed","false")
  }
  function reset(){
    serial++
    if(pending)SkyJobs.cancel()
    pending=false;forecast=reading=comparison=anchor=held=rotation=null
    overlay=false
    text("unheard-alternate","Show strongest rival")
    $("unheard-alternate").setAttribute("aria-pressed","false")
    resetAudio()
    for(const k of ["progress","work","reveal","clock","scores","observed","hear","injected","alternate","rotated"])$("unheard-"+k).hidden=true
    $("unheard-model").disabled=true;$("unheard-model").value="both"
    $("unheard-seek").value="8";$("unheard-offset").value="0"
    $("unheard-seek").removeAttribute("aria-valuetext")
    $("unheard-offset").removeAttribute("aria-valuetext")
    $("unheard-table").open=$("unheard-info").open=false
    $("unheard-intro").hidden=false
    for(const k of ["state","limit","point","compare","at","rows","values","consistency","offset-info","alternatives","injected","stress-result","support","retained","origin","shift","tone-note"])
      text("unheard-"+k,"")
    for(const k of ["chart","bars"]){
      const canvas=$("unheard-"+k)
      canvas.getContext("2d").clearRect(0,0,canvas.width,canvas.height)
      canvas.setAttribute("aria-label","No comparison loaded")
    }
  }
  function clear(){
    if(session)stop()
    reset();session=null
    $("unheard-pass").replaceChildren()
    if(dlg.open)dlg.close()
  }
  function reveal(){
    if(!forecast||!held||$("unheard-reveal").hidden)return
    if(playing)stop()
    $("unheard-reveal").hidden=true
    const q=X.grade(forecast,held.trace)
    reading={...q,revealed:true}
    diagnose()
    const valid=!!reading.scores
    $("unheard-hear").hidden=!valid
    if(valid){graph();rows()}
    const note=session.caution||"A different sound can score better too. The forecast cannot confirm a location."
    const clockWarning=comparison?.mass?(!comparison.zero?"Clock conflict. ":
      comparison.count>1?comparison.count+" clock differences remain in the 90% set. ":""):"No shared clock check. "
    text("unheard-limit",clockWarning+note)
    if(q.reason){
      text("unheard-state","Unresolved. "+q.reason)
      if(valid)text("unheard-results-title","No score for this pass")
    }else{
      rotation=SkySignature.score(forecast,q.values)
      $("unheard-alternate").hidden=!rotation
      text("unheard-stress-result",rotation?
        rotation.ahead+" of 16 shifted patterns scored at least as well on the whole-curve test.":
        "Unresolved. This timing test needs all 17 measured pairs.")
      const {traffic,both}=q.scores
      const diff=traffic.score-both.score
      const summary=Math.abs(diff)<.005?"The two scores are nearly equal.":diff>0?
        "The other passes improved this forecast.":"Traffic alone predicted this pass more closely."
      text("unheard-state",summary)
      text("unheard-results-title","Measured "+q.n+" of 17 changes")
      $("unheard-scores").hidden=false;$("unheard-intro").hidden=true
      const target=$("unheard-rows")
      target.replaceChildren()
      for(const m of ["both","place","clock","traffic"]){
        const v=q.scores[m]
        tr(target,[names[m],v.score.toFixed(2),v.inside+" / "+q.n])
      }
      tr(target,["No change",q.flat.toFixed(2),"—"])
      const gap=Math.abs(diff)
      text("unheard-compare",gap<.005?"Less than 0.01 point separates the two scores.":
        "Using both changed the score by "+signed(-diff,2)+" percentage points compared with traffic alone.")
    }
    const target=valid?$("unheard-seek"):$("unheard-consistency")
    target.tabIndex=0;target.focus({preventScroll:true})
  }
  async function choose(){
    if(!session)return
    stop();reset()
    const rev=serial,id=Number($("unheard-pass").value)
    const others=session.items.filter((_,j)=>j!==id)
    held=session.items[id]
    dlg.scrollTop=0
    const input=session.items.flatMap((_,j)=>j===id?[]:[j+1])
    text("unheard-origin",session.kind+" · Using pass "+input.join(" and ")+" to predict pass "+(id+1))
    text("unheard-limit",session.caution)
    const result=others.length>1?M.combine(others.map(d=>d.result)):others[0].result
    if(!result.joint){
      text("unheard-state","Unresolved. The remaining passes have no shared fit. Try holding out another pass.")
      return
    }
    anchor=result.joint
    pending=true
    $("unheard-progress").value=0;$("unheard-progress").hidden=false
    text("unheard-state","Holding back the whole pass. Building four forecasts…")
    try{
      const q=await SkyJobs.start({type:"transfer",samples:held.y.length,training:anchor,tracks:held.tracks||[]},
        (_,f)=>{if(rev===serial)$("unheard-progress").value=f})
      if(rev!==serial)return
      forecast=q
      $("unheard-reveal").hidden=false
      if(q.reason){
        text("unheard-state",q.reason+" Compare to check the clocks separately.")
        return
      }
      reading=X.grade(q,null)
      $("unheard-model").disabled=false
      text("unheard-shift","Pitch change over "+(q.lag/4).toFixed(2)+" s")
      text("unheard-state","Forecasts locked. Reveal the sound to test them.")
      text("unheard-results-title","What this tests")
      text("unheard-support",held.tracks.length+" available "+(held.tracks.length===1?"path":"paths")+
        " · "+q.capacity.toLocaleString("en-US")+" predictions attempted for each row.")
      text("unheard-retained","Share with full track support · "+
        X.keys.map(k=>names[k]+" "+percent(q.models[k].kept/q.capacity)).join(", ")+".")
      $("unheard-work").hidden=false
      graph()
    }catch(e){
      if(rev===serial)text("unheard-state","No prediction. "+(e instanceof TypeError?"Check the pass lengths and traffic coverage.":e.message))
    }finally{
      if(rev===serial){
        pending=false;$("unheard-progress").hidden=true
        if(!$("unheard-reveal").hidden&&dlg.open)$("unheard-reveal").focus({preventScroll:true})
      }
    }
  }
  async function open(items,kind,caution,slip=0){
    if(items.length<2||items.length>3||dlg.open)return
    stop();clear()
    session={items,kind,caution,slip}
    for(const [j] of items.entries()){
      const opt=document.createElement("option")
      opt.textContent="Pass "+(j+1);opt.value=String(j);$("unheard-pass").append(opt)
    }
    $("unheard-pass").value=String(items.length-1)
    dlg.showModal()
    await choose()
  }
  function close(){
    clear()
    if(!$("session").hidden)$("unheard-open").focus({preventScroll:true})
  }
  $("unheard-pass").onchange=choose
  $("unheard-model").onchange=()=>{if(playing)stop();graph()}
  $("unheard-reveal").onclick=reveal
  $("unheard-alternate").onclick=()=>{
    if(!rotation||!reading?.revealed)return
    if(playing)stop()
    overlay=!overlay
    $("unheard-alternate").setAttribute("aria-pressed",String(overlay))
    text("unheard-alternate",overlay?"Hide shifted pattern":"Show strongest rival")
    text("unheard-stress-result",rotation.ahead+" of 16 shifted patterns scored at least as well on the whole-curve test."+
      (overlay?" Crosses shift the measurements by "+rotation.other.offset+" of the 17 slots. Playback stays on the original sound.":""))
    graph()
  }
  $("unheard-seek").oninput=()=>{if(playing)stop();graph()}
  $("unheard-offset").oninput=clocks
  $("unheard-peak").onclick=()=>{
    if(!comparison?.mass)return
    $("unheard-offset").value=String($("unheard-offset").valueAsNumber===comparison.mode?0:comparison.mode)
    clocks();$("unheard-offset").focus({preventScroll:true})
  }
  $("unheard-close").onclick=close
  dlg.addEventListener("cancel",e=>{e.preventDefault();close()})
  dlg.addEventListener("close",()=>{if(!dlg.open&&session)clear()})
  $("unheard-table").ontoggle=rows
  for(const [target,slider,total] of [["chart","seek",16],["bars","offset",120]]){
    $("unheard-"+target).onclick=e=>{
      const box=e.currentTarget.getBoundingClientRect()
      if(!box.width)return
      const f=(e.clientX-box.left)/box.width,point=$("unheard-"+slider)
      const edge=(window.innerWidth<=600?134:103)/1040
      const at=target==="chart"?Math.round(total*(f-edge)/(1-45/1040-edge)):Math.floor(121*f)
      point.value=String(Number(point.min)+Math.max(0,Math.min(total,at)))
      point.oninput()
    }
  }
  $("unheard-tone").onclick=()=>{
    if(!reading?.scores||!held)return
    if(playing){const same=playing==="tone";stop();if(same)return}
    const i=time()
    const y=SkyInterval.render(reading.scores[key()].bands[i][1],reading.revealed?reading.values[i]:null)
    if(!y)return
    playing="tone";text("unheard-tone","Stop tones")
    $("unheard-tone").setAttribute("aria-pressed","true")
    listen(y,resetAudio)
  }
  $("unheard-hear").onclick=()=>{
    if(!reading?.revealed||!held||!reading.pairs)return
    if(playing){const same=playing==="interval";stop();if(same)return}
    const [a,b]=reading.pairs[time()]
    const start=Math.round(M.rate*(.375+a/4)),end=Math.round(M.rate*(.375+b/4))
    const clip=held.y.slice(start,end)
    // Quiet both ends of the copy. This never changes measured samples.
    for(let i=0;i<82;i++){clip[i]*=i/82;clip[clip.length-1-i]*=i/82}
    playing="interval";text("unheard-hear","Stop interval")
    $("unheard-hear").setAttribute("aria-pressed","true")
    listen(clip,resetAudio)
  }
  return {init(hooks){stop=hooks.stop;listen=hooks.listen},open,clear}
})()
