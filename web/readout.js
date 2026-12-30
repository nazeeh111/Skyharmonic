/* Alternate readings of the charts. All summaries refer to the active
   selection. The keyboard and canvas controls share the same clock. */
const SkyReadout=(()=>{
  "use strict"
  const $=id=>document.getElementById(id),M=SkyMatch,E=SkyEvidence
  const write=(id,label)=>{$(id).textContent=label}
  const make=(tag,copy)=>{const e=document.createElement(tag);e.textContent=copy;return e}
  let current=null,cut=null
  function heading(view,clock){
    const shown=view.shown,joined=view.joined,many=shown?.parts.length>1
    const stamp=new Date((view.utc+(clock??0))*1000).toISOString()
    const time=clock===null?$("range").textContent:stamp.slice(11,19)
    const area=shown?shown.area.toFixed(2)+" km²":"None"
    const source=view.demo?"Simulation":"Local recording"
    let title,explain
    if(clock!==null){
      title=shown?"Testing a single second":"Very little support at this second"
      explain="The map assumes "+stamp.slice(0,10)+" at "+time+" UTC. Return to all times to see the full result."
    }else if(many){
      title=shown.parts.length+" possible regions"
      explain=joined?"Several areas fit all the passes. The sound cannot pick just one.":
        "A similar pitch change can fit different places. A crossing flight can help distinguish them."
    }else if(joined){
      title=view.items.length+" passes share one region"
      explain=shown.area<.1?"The model narrows to one cell. Its field accuracy is unknown.":
        "These passes fit a shared recorder position and clock. Check what each one adds."
    }else{
      title="One possible region"
      explain=view.single?"This view uses only the selected path. Other paths may also fit.":
        "One pass fits this area. Missing traffic or a different source could change the estimate."
    }
    if(view.slip){
      title=shown?"Clock fault in simulation":"No area at this second"
      explain="The second flight's reports are four seconds "+(view.slip>0?"late":"early")+
        ". "+(joined?"The passes cannot share a correct clock.":"The simulated flight time has been changed.")
    }else if(view.swap){
      title=shown?"False match in the swap test":"No area at this second"
      explain="Pass 2 uses sound from case "+view.swap+" with the original tracks. "+
        (joined?"The two clips have no shared recorder.":"The generating flight is absent.")
    }else if(view.missing&&shown){
      title="False match with a missing flight"
      explain="Pass 2 lost its true flight. The same audio still fits another path. Check the example to see what the map missed."
    }else if(view.mirrored&&joined&&clock===null){
      explain="Each flight has a counterpart at the same speed and height. Opposite places give identical pitch changes."
    }
    $("reach-open").hidden=clock!==null||!!view.single
    write("verdict-title",title)
    write("takeaway",explain)
    write("vtime",time);write("varea",area)
    write("tlabel",clock!==null?"Assumed start · UTC":"Start range · UTC")
    if(clock===null&&shown.lo===shown.hi)write("tlabel","Model start · UTC")
    write("vlabel",clock!==null?"Conditional area":"90% model area")
    $("verdict").classList.toggle("assumption",clock!==null||!!view.slip||!!view.swap||view.missing)
    $("verdict").setAttribute("aria-label",source+". "+title+". "+area+". "+time+" UTC. "+explain)
  }
  function tableRow(container,labels){
    const tr=document.createElement("tr")
    for(const [i,v] of labels.entries()){
      const cell=make(i===0?"th":"td",v)
      if(!i)cell.scope="row"
      tr.append(cell)
    }
    container.append(tr)
  }
  function influence(items,combined){
    const box=$("influence"),rows=$("influence-rows")
    rows.replaceChildren();box.hidden=!combined;box.open=false
    if(!combined)return
    const add=(title,stat)=>tableRow(rows,[title,stat?stat.area.toFixed(2)+" km²":"No match",
      stat?(stat.hi-stat.lo)+" s":"—"])
    add("All "+items.length,combined.all)
    for(const part of E.influence(items)){
      const label=items.map((_,i)=>i===part.missing?null:i+1).filter(Boolean).join(" and ")
      add((items.length===2?"Pass ":"Passes ")+label,part.conflict?null:part)
    }
  }
  function describe(view,fit,clock,index){
    current={view,fit,clock,index}
    heading(view,clock)
    const measured=view.item.trace.path
    const a=measured[0],b=measured.at(-1)
    const track=fit?" Path "+(fit.id+1)+" predicts "+Math.round(fit.fit[0])+" to "+Math.round(fit.fit.at(-1))+" Hz.":""
    write("text-summary",($("area").textContent||"No area shown")+". "+
      (view.shown?"Region "+(index+1)+" selected. ":"")+$("tlabel").textContent+" "+$("vtime").textContent+
      ". "+measured.length+" pitch observations"+(a?" from "+Math.round(a.hz)+" to "+Math.round(b.hz)+" Hz":"")+"."+track)
    $("spectrum").setAttribute("aria-label",a?"Pitch from "+Math.round(a.hz)+" to "+Math.round(b.hz)+" Hz."+track:"No pitch samples.")
    $("surface").setAttribute("aria-label",view.shown?
      "North up. "+$("area").textContent+". Region "+(index+1)+" selected. Choose a region below.":"No supported area at this second.")
    $("histogram").setAttribute("aria-label","Start time, 90% model interval "+$("range").textContent+" UTC. Explore using the clock slider.")
    textTable();coupling()
  }
  function textTable(){
    const wrap=$("read-table")
    wrap.replaceChildren()
    if(!current||!$("text-view").open)return
    const {view,fit}=current,rows=view.item.trace.path
    if(!rows.length)return
    const box=document.createElement("div"),table=document.createElement("table")
    box.className="tablebox";box.tabIndex=0;box.setAttribute("role","region");box.setAttribute("aria-label","Scrollable pitch observations")
    table.append(make("caption","Pitch samples at about one-second intervals"))
    const head=document.createElement("thead"),line=document.createElement("tr")
    for(const v of ["Time (s)","Heard (Hz)","Model (Hz)","Delay (s)"]){
      const th=make("th",v);th.scope="col";line.append(th)
    }
    head.append(line);table.append(head)
    const body=document.createElement("tbody")
    let prior=-1
    for(const [i,p] of rows.entries()){
      if(i+1<rows.length&&p.t-prior<1)continue
      prior=p.t
      const forecast=fit&&M.soundAt(fit.track,fit,p.t)
      tableRow(body,[p.t.toFixed(1),p.hz.toFixed(1),forecast?forecast.hz.toFixed(1):"—",forecast?forecast.delay.toFixed(2):"—"])
    }
    table.append(body);box.append(table);wrap.append(box)
  }
  function coupling(){
    if(!current||!$("coupling").open||current.view.single)return
    const {view,clock}=current
    if(cut?.result!==view.result){
      cut={result:view.result,profile:E.section(view.result)}
      if(!cut.profile)return
      $("axis").value=String(cut.profile.preferred)
    }
    if(!cut.profile)return
    const p=cut.profile,axis=Number($("axis").value)
    const canvas=$("joint-chart"),c=canvas.getContext("2d")
    const dx=canvas.width/61,dy=canvas.height/M.G,bins=p.axes[axis].bins
    let peak=0
    for(const m of bins)peak=Math.max(peak,m)
    c.fillStyle="#0c151c";c.fillRect(0,0,canvas.width,canvas.height)
    for(let j=0;j<61;j++)for(let i=0;i<M.G;i++){
      const w=bins[i*61+j]
      if(!w)continue
      c.fillStyle="rgba(142,242,219,"+(.16+.84*Math.sqrt(w/peak))+")"
      c.fillRect(j*dx,canvas.height-(i+1)*dy,dx-.5,dy)
    }
    c.fillStyle="#cbdde838"
    c.fillRect(0,canvas.height/2,canvas.width,2)
    c.fillRect(30.5*dx,0,2,canvas.height)
    if(clock!==null){
      c.strokeStyle="#ffcb83";c.lineWidth=3
      c.strokeRect((clock+30)*dx+1.5,1.5,dx-3,canvas.height-3)
    }
    write("positive",axis?"10 km N":"10 km E");write("negative",axis?"10 km S":"10 km W")
    const trend=E.description(p,axis)
    write("trend",trend)
    canvas.setAttribute("aria-label","Model weight by second and "+(axis?"north":"east")+" displacement. "+trend)
    let note="All weights are shown here, including those outside the shaded map area."
    if(clock!==null){
      const col=E.column(p,axis,clock)
      const at=k=>Math.abs((k*M.step-10000)/1000).toFixed(2)+" km "+(axis?k<32?"S":"N":k<32?"W":"E")
      note=col.count?col.count+" supported "+(col.count===1?"band":"bands")+" from "+at(col.first)+" to "+at(col.last+1)+
        ". "+(100*col.total/view.result.all.total).toFixed(1)+"% of model weight falls on this second.":"No weight at this second."
    }
    write("column-note",note)
  }
  function clear(){
    current=cut=null
    for(const id of ["tlabel","vlabel","vtime","varea","takeaway","verdict-title","text-summary","column-note","trend","flight-displacement"])write(id,"")
    for(const id of ["surface","spectrum","histogram","joint-chart"])$(id).setAttribute("aria-label","No comparison loaded")
    $("verdict").removeAttribute("aria-label")
    $("coupling").open=$("text-view").open=false
    $("read-table").replaceChildren()
    $("joint-chart").width=$("joint-chart").width
  }
  $("joint-chart").onclick=e=>{
    if(!current||current.view.single)return
    const rect=$("joint-chart").getBoundingClientRect()
    const j=Math.floor(61*(e.clientX-rect.left)/rect.width)
    if(j>=0&&j<=60){$("offset").value=String(j-30);$("offset").oninput()}
  }
  $("coupling").ontoggle=coupling
  $("axis").onchange=coupling
  $("text-view").ontoggle=textTable
  return {describe,clear,influence}
})()
