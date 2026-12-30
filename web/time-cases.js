/* Independent teaching cases. Only checked aggregate figures. This
   component has no access to files, current estimates or score inputs. */
const SkyTimeCases=(()=>{
  "use strict"
  const data=/* checked time cases */{}
  const rows=data.rows
  const el=k=>document.getElementById(k?"trial-"+k:"trial")
  const put=(k,s)=>{el(k).textContent=s}
  const pc=w=>w===0?"0%":w<50000?"<0.01%":(w/1e7).toFixed(2)+"%"
  const cards=["grid","best"]
  const names=["Original point","Highest share"]
  const metres=n=>(n/100).toFixed(2)+" m"
  const time=n=>(n/1000).toFixed(3)+" s"
  const hit=n=>n?"Hit":"Miss"
  let trigger=null,at=0,choice=-1
  function reset(){
    choice=-1
    el("reveal").hidden=true
    el("skip").hidden=false
    el("skip").textContent="Reveal without choosing"
    for(const k of ["result","lesson","tie","status"])put(k,"")
    for(const k of cards){
      const button=el(k)
      button.removeAttribute("aria-pressed")
      button.removeAttribute("aria-disabled")
      put(k+"-out","")
      for(const name of ["distance","time","decision"])put(k+"-"+name,"")
    }
  }
  function display(i,focus=false){
    reset()
    at=(i+rows.length)%rows.length
    const row=rows[at]
    el("id").value=String(row.seed)
    put("number","Case "+(at+1)+" of "+rows.length)
    for(const [j,k] of cards.entries()){
      put(k+"-value",pc(row.weights[j]))
      el(k+"-bar").style.width=(row.weights[j]/1e7)+"%"
    }
    put("status","Simulation "+row.seed+". "+names[0]+" "+pc(row.weights[0])+". "+names[1]+" "+pc(row.weights[1])+".")
    el("").scrollTop=0
    if(focus)el("grid").focus({preventScroll:true})
  }
  function reveal(pick){
    if(choice!==-1)return
    choice=pick
    const row=rows[at]
    const result=row.hits.every(Boolean)?"Both answers hit.":!row.hits.some(Boolean)?"Both answers miss.":
      row.hits[0]?"Only the original point hits.":"Only the higher share hits."
    const prefix=pick===2?"":(row.hits[pick]?"Your choice hits. ":"Your choice misses. ")
    put("result",prefix+result)
    for(const [j,k] of cards.entries()){
      const button=el(k)
      button.setAttribute("aria-disabled","true")
      button.setAttribute("aria-pressed",String(pick===j))
      put(k+"-out",(j===pick?"Your choice · ":"")+hit(row.hits[j]))
      const [cm,ms]=row.errors[j]
      put(k+"-distance",metres(cm))
      put(k+"-time",time(ms))
      put(k+"-decision",hit(row.hits[j]))
    }
    const why=row.hits[1]?"The highest share leaves enough room for every shift.":
      row.other?"A different answer earns exactly the same model share and hits both targets.":
      "Every start with the highest share is too far from the simulated time. A tie cannot rescue it."
    put("lesson",why)
    put("tie",row.other?"One tied answer has errors of "+metres(row.other[0])+" and "+time(row.other[1])+".":
      row.cost?"Hitting the time target alone would cost at least "+(Math.floor((row.cost-.5)/100000)/100).toFixed(2)+" percentage points of model weight.":
      "The distance limit is 250 m. With ±1.5 s of clock error, only 0.5 s of the two-second tolerance remains.")
    el("reveal").hidden=false
    el("skip").hidden=true
    put("status",prefix+result+" "+why)
    el("result").focus({preventScroll:true})
    el("result").scrollIntoView({block:"nearest"})
  }
  function clear(){
    trigger=null
    if(el("").open)el("").close()
    reset()
  }
  function close(){
    const last=trigger
    clear()
    last?.focus({preventScroll:true})
  }
  function open(last){
    if(el("").open)return
    trigger=last
    el("cohort").open=false
    display(rows.findIndex(r=>r.other))
    el("").showModal()
    el("").scrollTop=0
  }
  for(const r of rows){
    const option=document.createElement("option")
    option.textContent="Simulation "+r.seed;option.value=String(r.seed)
    el("id").append(option)
  }
  el("id").onchange=()=>display(rows.findIndex(r=>String(r.seed)===el("id").value))
  el("prev").onclick=()=>display(at-1)
  el("next").onclick=()=>display(at+1)
  el("another").onclick=()=>display(at+1,true)
  el("grid").onclick=()=>reveal(0)
  el("best").onclick=()=>reveal(1)
  el("skip").onclick=()=>reveal(2)
  el("tie-open").onclick=()=>display(rows.findIndex(r=>r.other),true)
  el("gain-open").onclick=()=>display(rows.findIndex(r=>!r.hits[0]&&r.hits[1]),true)
  el("loss-open").onclick=()=>display(rows.findIndex(r=>r.hits[0]&&!r.hits[1]&&!r.other),true)
  el("close").onclick=close
  el("").addEventListener("cancel",e=>{e.preventDefault();close()})
  return {open,clear}
})()
