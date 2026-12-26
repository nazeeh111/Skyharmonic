/* An operator can reveal a held section or reverse it without retraining.
   Never use it to change the joint map, path list or main clock. */
const SkyLab=(()=>{
  "use strict"
  const $=id=>document.getElementById(id),F=SkyForecast,T=SkyTransport,M=SkyMatch
  const dlg=$("lab"),chart=$("test-chart"),c=chart.getContext("2d")
  const show=(id,on)=>{$(id).hidden=!on}
  const text=(id,copy)=>{$(id).textContent=copy}
  const describe=(v)=>v.hits+" / "+v.total
  const seconds=x=>Number(x.toFixed(2))+" s"
  let serial=0,model=null,original=null,other=null,locked=null,pending=false
  let stop=()=>{},listen=()=>{},playing=false,reverse=false,swapped=false
  const selected=()=>reverse?other:original
  function draw(grade){
    const w=chart.width,h=chart.height,flight=model.flight,bend=model.bend
    const n=flight.length
    const lo=Math.max(0,Math.floor((Math.min(...flight,...bend)-18)/10)*10)
    const hi=Math.min(1800,Math.ceil((Math.max(...flight,...bend)+18)/10)*10)
    const x=i=>(i+.5)*w/n,y=f=>h*(hi-f)/Math.max(10,hi-lo)
    c.fillStyle="#0c151c";c.fillRect(0,0,w,h)
    if(grade){
      const rows=M.powers(selected())
      for(const [i,row] of rows.entries()){
        // The colour represents relative power within this one frame.
        let peak=-Infinity
        for(let k=Math.floor(lo);k<=Math.min(row.length-1,hi);k++)peak=Math.max(peak,row[k])
        if(peak< -90)continue
        for(let k=Math.floor(lo);k<=Math.min(row.length-1,hi);k++){
          const v=Math.max(0,1-(peak-row[k])/38)
          if(v>0){
            c.fillStyle="rgba(136,157,204,"+(.8*v*v)+")"
            c.fillRect(i*w/n,y(k+.5),w/n+.5,h/(hi-lo)+.5)
          }
        }
      }
    }
    c.font="500 26px 'Public Sans',sans-serif"
    for(let i=1;i<4;i++){
      const f=Math.round((lo+(hi-lo)*i/4)/5)*5
      c.fillStyle="#9baab736";c.fillRect(0,y(f),w,2)
      c.fillStyle="#e2e9ef";c.fillText(f+" Hz",16,y(f)-10)
    }
    for(const [line,color,dash] of [[bend,"#ffcc82",[20,12]],[flight,"#83eed2",[]]]){
      c.beginPath()
      line.forEach((v,i)=>i?c.lineTo(x(i),y(v)):c.moveTo(x(i),y(v)))
      c.setLineDash(dash);c.strokeStyle="#0b1c24";c.lineWidth=10;c.stroke()
      c.strokeStyle=color;c.lineWidth=4;c.stroke()
    }
    c.setLineDash([])
    if(grade)for(const [i,v] of grade.test.mask.entries())if(v===1){
      c.beginPath();c.arc(x(i),y(flight[i]),5,0,2*Math.PI);c.fillStyle="white";c.fill()
    }
    const line="Flight prediction "+Math.round(flight[0])+" to "+Math.round(flight.at(-1))+
      " Hz. Smooth curve "+Math.round(bend[0])+" to "+Math.round(bend.at(-1))+" Hz."
    text("prediction-text",line)
    chart.setAttribute("aria-label",line+(grade?" Flight support in "+grade.test.hits+" of "+n+" frames.":" Sound not yet revealed."))
  }
  function stopped(){playing=false;text("listen-test","Hear section")}
  function reveal(){
    if(!model||!original)return
    stop()
    const grade=F.evaluate(model,selected()),{test,control,state}=grade
    draw(grade)
    show("uncover",false)
    for(const id of ["heard-key","listen-test","reverse-test","test-summary"])show(id,true)
    text("lab-phase",reverse?"Reversed middle · same two predictions":"Original middle · same two predictions")
    $("reverse-test").setAttribute("aria-pressed",String(reverse))
    text("reverse-test",reverse?"Restore original":"Reverse section")
    for(const [k,value] of [["flight",test],["bend",control]]){
      text(k+"-count",describe(value))
      $(k+"-bar").style.width=value.fraction*100+"%"
    }
    const labels={range:"The prediction goes out of range",weak:"The sound gives little support",
      ahead:"The flight predicted more of the sound",ambiguous:"The flight has no clear advantage"}
    text("test-title",swapped&&state==="ahead"?"The wrong flight beat the smooth curve":labels[state])
    $("test-title").classList.toggle("bad",swapped)
    text("test-detail","Each count is a frame with a peak at least 6 dB above the mean of the two neighbouring peaks in dB. "+
      (state==="range"?"Too many frames were out of band.":state==="ahead"?
       "The flight led by at least 15 percentage points and covered half the frames or more. This does not prove location.":
       "The test cannot single out this flight from the alternatives."))
    if(swapped){
      text("test-detail","The second sound came from another simulation. Its flight is absent from the candidate paths. "+$("test-detail").textContent)
    }
    const middle=T.inside(selected(),model.start)
    const score=T.reveal(locked?.flight,middle,model.ratios)
    const still=T.reveal(locked?.still,middle,locked?.flat)
    show("multi",!!score&&!!still)
    if(score&&still){
      const f=n=>n.toFixed(3)
      text("multi-score","Agreement between the outer and middle tones was "+f(score.cross)+
        " after correcting for the fitted motion and "+f(still.cross)+" without motion. "+
        "The comparison uses up to eight peaks per frame. The scale runs from 0 to 1. A larger value means more overlap, not a probability of a correct match.")
    }
  }
  function clear(){
    serial++
    if(pending)SkyJobs.cancel()
    pending=false;model=original=other=locked=null;reverse=false
    if(dlg.open)dlg.close()
    stopped()
    chart.width=chart.width
    chart.setAttribute("aria-label","Prediction for the hidden section")
    swapped=false
    $("test-title").classList.remove("bad")
    for(const id of ["lab-info","lab-phase","cut-start","cut-end","prediction-text","test-title",
      "test-detail","flight-count","bend-count","multi-score"])text(id,"")
    for(const id of ["lab-panel","lab-progress","listen-test","reverse-test","test-summary","heard-key","multi"])show(id,false)
    $("multi").open=false
    for(const k of ["flight","bend"])$(k+"-bar").style.width="0"
    $("reverse-test").setAttribute("aria-pressed","false")
    show("uncover",true)
  }
  async function open(item,i,swappedExample=false){
    stop();clear()
    const rev=serial
    dlg.showModal()
    try{
      const {outside,hidden}=F.split(item.y)
      const {start,end}=outside
      text("lab-info","Pass "+(i+1)+" · Hide "+seconds(start)+" to "+seconds(end)+". Compare the flight with a smooth curve fitted without any traffic.")
      text("lab-phase","Fitting the outer sections…")
      original=hidden
      pending=true
      show("lab-progress",true)
      $("lab-progress").value=0
      // Only fixed simulator presets carry a precomputed validation.
      // The fit worker receives no centre signal and no full-pass fit.
      const trial=item.sampleCheck||await SkyJobs.start({type:"predict",outside,tracks:item.tracks},
        (_,f)=>{if(rev===serial)$("lab-progress").value=f})
      if(rev!==serial)return
      if(trial.reason){text("lab-phase","No prediction. "+trial.reason);return}
      // This presentation label is only used after the forecast is fixed.
      swapped=swappedExample
      model=trial
      const edges=T.outside(outside),block={start:start*4,length:4*(end-start)-2}
      const flat=Float32Array.from(model.ratios,r=>r>.5&&r<1.55?1:0)
      locked={flight:T.lock(edges,model.ratios,[0],block),still:T.lock(edges,flat,[0],block),flat}
      other=original.slice().reverse()
      text("lab-phase","Prediction fixed · "+model.leftCount+" pitch samples before, "+model.rightCount+" after")
      text("cut-start",seconds(start));text("cut-end",seconds(end))
      draw(null);show("lab-panel",true)
      if(dlg.open)$("uncover").focus({preventScroll:true})
    }catch(error){
      if(rev===serial)text("lab-phase",error instanceof TypeError?"Could not check this pass.":error.message)
    }finally{
      if(rev===serial){pending=false;show("lab-progress",false)}
    }
  }
  function close(){stop();clear()}
  $("lab-close").onclick=close
  dlg.addEventListener("cancel",e=>{e.preventDefault();close()})
  $("uncover").onclick=()=>{reveal();$("listen-test").focus({preventScroll:true})}
  $("reverse-test").onclick=()=>{reverse=!reverse;reveal()}
  $("listen-test").onclick=()=>{
    if(playing){stop();return}
    if(!model||$("test-summary").hidden)return
    stop();playing=true;text("listen-test","Stop");listen(selected(),stopped)
  }
  return {clear,open,init(callbacks){stop=callbacks.stop;listen=callbacks.listen}}
})()
