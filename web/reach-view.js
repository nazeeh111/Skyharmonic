/* Summarize the retained samples without changing the match. */
const SkyReachView=(()=>{
  "use strict"
  const $=id=>document.getElementById("reach"+(id?"-"+id:""))
  const put=(k,value)=>{$(k).textContent=value}
  const dialog=$(""),controls=["one","two","three"]
  let rev=0,context=null,data=null,steady=false,waiting=false
  const selected=()=>steady?data.robust:data.full
  const seconds=x=>(x>0?"+":x<0?"−":"")+Math.abs(x)+" s"
  const pct=v=>v<=0?"0%":v<.00005?"<0.01%":v>=1?"100%":v>.99995?">99.99%":
    (100*v).toFixed(2).replace(/\.00$/,"")+"%"
  function chart(){
    if(!data)return
    const item=selected(),times=data.times,inside=item.inside,t=$("seek").valueAsNumber
    const canvas=$("chart"),w=canvas.width,h=canvas.height,c=canvas.getContext("2d")
    const peak=Math.max(...times),dx=w/61
    c.fillStyle="#0a131b";c.fillRect(0,0,w,h)
    c.fillStyle="#47372a";c.fillRect((t+28)*dx,0,5*dx,h)
    let total=0
    for(let j=0;j<61;j++){
      if(Math.abs(j-t-30)<=2)total+=inside[j]
      for(const [a,ink] of [[times,"#8498a7"],[inside,"#8de9ce"]]){
        const hh=(h-12)*a[j]/peak
        if(hh>0){c.fillStyle=ink;c.fillRect(j*dx+1,h-hh,dx-2,hh)}
      }
    }
    c.strokeStyle="#ffcb83";c.lineWidth=3;c.strokeRect((t+28)*dx,2,dx*5,h-4)
    const caption=seconds(t)+" · "+pct(total)+(context.count===1?" on this pass":" with all passes")
    put("reading",caption)
    $("seek").setAttribute("aria-valuetext",caption+" within 250 metres and two seconds")
    canvas.setAttribute("aria-label","Clock weights for the original selection. "+caption+". Use the slider to inspect every second.")
    $("back").disabled=t===item.offset
  }
  function bias(){
    if(!data)return
    const d=$("bound").valueAsNumber,z=selected()
    const measure=SkyReference.evaluate(data.times,z.inside,d,z.offset)
    const label=d?"±"+d+" s":"Exact"
    put("tolerance",label)
    $("bound").setAttribute("aria-valuetext",d?"Up to "+d+" seconds in either direction":"No common error")
    put("stay",pct(measure.original));put("choose",pct(measure.here.value));put("any",pct(measure.any.value))
    const why=d>2?" The extreme clock settings are more than four seconds apart. No answer can retain more than "+pct(measure.ceiling)+" across that range.":d?
      " One answer must withstand every error in the range.":" This keeps the original clock reference."
    const hint=measure.here.value===0?"No start at this place keeps positive weight for every allowed error.":
      "At "+seconds(measure.here.offset)+", this place retains "+(measure.here.value<1?"at least ":"")+pct(measure.here.value)+" of the original weight."
    put("bias-text",hint+why)
  }
  function choose(worst){
    if(!data||worst&&!data.robust)return
    steady=worst
    const item=selected(),n=context.count
    $("full").setAttribute("aria-pressed",String(!steady))
    $("steady").setAttribute("aria-pressed",String(steady))
    put("name",n===1?"This pass":"All passes")
    const title=steady?
      "This centre gives the highest minimum across all "+item.lines.length+" comparisons.":
      "One answer covers "+pct(item.lines[0].both)+" of the model weight."
    let extra=""
    if(data.robust){
      const weakest=pct(data.full.minimum),strongest=pct(data.robust.minimum)
      if(steady)extra=" Its weakest share is "+strongest+"."
      else if(weakest===strongest)extra=" It keeps at least "+weakest+" if a pass disappears."
      else extra=" Its weakest share is "+weakest+". A different centre raises that to "+strongest+"."
    }
    put("verdict",title+extra)
    const stamp=new Date(1000*(context.utc+item.offset)).toISOString().slice(0,19).replace("T"," ")
    const side=(a,b,c)=>Math.abs(Math.round(a)).toLocaleString("en-US")+" m "+(a<0?c:b)
    const utc=document.createElement("time")
    utc.textContent=stamp+" UTC";utc.dateTime=stamp.replace(" ","T")+"Z"
    $("point").replaceChildren(utc," · "+side(item.x,"east","west")+", "+side(item.y,"north","south")+
      " of the search centre. This summary can lie between fits.")
    bias()
    put("announcement",title+extra)
    $("announcement").className="sr"
    $("lines").replaceChildren()
    for(const [i,l] of item.lines.entries()){
      const row=document.createElement("div")
      row.setAttribute("role","listitem")
      const label=document.createElement("span"),rail=document.createElement("i"),bar=document.createElement("b"),value=document.createElement("span")
      label.textContent=i?"Omit pass "+i:n===1?"This pass":n===2?"Both passes":"All three"
      rail.setAttribute("aria-hidden","true")
      bar.style.width=100*l.both+"%"
      rail.append(bar)
      value.textContent=pct(l.both)
      row.append(label,rail,value)
      if(item.lines.length>1&&l.both===item.minimum)row.classList.add("weakest")
      $("lines").append(row)
    }
    const low=item.lines.findIndex(x=>x.both===item.minimum)
    const prompt=!steady&&data.robust&&pct(data.full.minimum)!==pct(data.robust.minimum)?
      "Choose Allow one missing to see the other centre.":
      context.example&&n<3?"Try "+(n===1?"2":"3")+" passes to see what another flight adds.":
      n===1?"An independent crossing flight could distinguish the remaining possibilities.":
      low?"The smallest share occurs without pass "+low+". Check its timing and flight coverage.":"The complete comparison is among the weakest."
    put("action",data.missing.length?"Removing pass "+data.missing.map(k=>k+1).join(" or ")+" left no shared fit. The second score is unavailable.":prompt)
    put("apart","The best place alone covers "+pct(data.place)+". The best time alone covers "+pct(data.time)+". Those separate maxima need not occur together.")
    put("detail",data.samples.toLocaleString("en-US")+" weighted positions across 61 possible seconds. Checked "+data.visited.toLocaleString("en-US")+" distinct disk placements that touch the weighted positions.")
    $("seek").value=String(item.offset)
    chart()
  }
  function wipe(){
    data=null;steady=false
    $("work").hidden=true;$("progress").hidden=true
    $("lines").replaceChildren()
    $("info").open=false
    $("bias").open=false
    for(const name of ["announcement","verdict","detail","apart","cover","floor","reading","action","point","tolerance","stay","choose","any","bias-text"])put(name,"")
    $("bound").value="3";$("bound").removeAttribute("aria-valuetext")
    $("seek").value="0";$("seek").removeAttribute("aria-valuetext")
    $("chart").width=$("chart").width
    $("chart").setAttribute("aria-label","No comparison loaded")
    $("announcement").className=""
    if(waiting){SkyJobs.cancel();waiting=false}
  }
  // The public teaching grids have reference fractions computed independently
  // in tests/test_reach.py. Only check agreement. Never substitute an answer.
  function agrees(q,n,example){
    const first=q.full.lines[0].both,r=q.robust
    if(!(first>0&&first<=q.time+1e-9&&first<=q.place+1e-9))return false
    if(r&&!(r.minimum<=first+1e-9&&r.minimum+1e-9>=q.full.minimum))return false
    if(!example||n===1)return true
    return r&&Math.abs(first-1)<1e-9&&Math.round(1e7*r.minimum)===(n===2?304170:6714721)
  }
  async function analyze(n){
    const token=++rev
    wipe()
    context.count=n
    put("origin",context.kind+" · "+(n===1?"1 pass":n+" passes"))
    controls.forEach((key,i)=>$(key).setAttribute("aria-pressed",String(i+1===n)))
    put("announcement","Checking the joint weight for every possible centre…")
    $("progress").value=0;$("progress").hidden=false
    waiting=true
    try{
      if(context.example)while(context.passes.length<n)context.passes.push(SkyExamples.read(context.passes.length).result.joint)
      const task={type:"reach",passes:context.passes.slice(0,n)}
      const q=context.cache[n]||await SkyJobs.start(task,(_,f)=>{if(token===rev)$("progress").value=f})
      if(token!==rev)return
      if(q.reason){put("announcement",q.reason);return}
      if(!agrees(q,n,context.example)){
        put("announcement","The independent checks disagree. This summary is unavailable. Close to return to your original match.")
        return
      }
      context.cache[n]=data=q
      $("work").hidden=false
      $("steady").hidden=!q.robust
      put("cover",pct(q.full.lines[0].both))
      put("floor",q.robust?pct(q.robust.minimum):"")
      choose(false)
      if(context.inspectBias){
        $("bias").open=true
        $("bound").focus({preventScroll:true});$("bias").scrollIntoView({block:"start"})
      }
    }catch{
      if(token===rev)put("announcement","Could not check this grid. Close to return to the original result.")
    }finally{
      if(token===rev){waiting=false;$("progress").hidden=true}
    }
  }
  function clear(){
    rev++;wipe();context=null
    put("origin","");put("warning","")
    if(dialog.open)dialog.close()
  }
  function close(){
    const el=context?.trigger
    clear();el?.focus({preventScroll:true})
  }
  function open(items,kind,example,warning,trigger,utc,inspectBias=false){
    if(!items.length||dialog.open)return
    clear()
    context={kind,example,trigger,utc,inspectBias,passes:items.map(i=>i.result.joint||null),cache:{}}
    $("demo").hidden=!example
    put("warning",(warning?warning+" ":"")+"Model weight cannot establish real-world accuracy. Your match stays unchanged.")
    dialog.showModal()
    dialog.scrollTop=0
    return analyze(items.length)
  }
  for(const [i,k] of controls.entries())$(k).onclick=()=>{if(context?.example)return analyze(i+1)}
  $("bound").oninput=bias
  $("steady").onclick=()=>choose(true)
  $("full").onclick=()=>choose(false)
  $("seek").oninput=chart
  $("chart").onclick=e=>{
    if(!data)return
    const box=$("chart").getBoundingClientRect()
    const step=Math.floor(61*(e.clientX-box.left)/box.width)
    $("seek").value=String(Math.max(0,Math.min(60,step))-30)
    chart();$("seek").focus({preventScroll:true})
  }
  $("back").onclick=()=>{if(data){$("seek").value=String(selected().offset);chart();$("seek").focus({preventScroll:true})}}
  $("close").onclick=close
  dialog.addEventListener("cancel",event=>{event.preventDefault();close()})
  return {open,clear}
})()
