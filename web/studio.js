/* Read-only, local comparisons. Never promote a sensitivity check into
   a match. Only original synthetic examples can use the saved grids. */
const SkyStudio=(()=>{
  "use strict"
  const $=id=>document.getElementById(id)
  const T=SkyTwins,L=SkyLimits,D=SkyStudioDraw
  const lesson=/* synthetic turns */{}
  const examples=/* example tolerances */[]
  const number=n=>n.toLocaleString("en-US")
  const signed=x=>(x>0?"+":x<0?"−":"")+Math.abs(x)
  const pct=x=>"±"+(x/100).toFixed(2)+"%"
  const amount=(n,name)=>number(n)+" "+name+(n===1?"":name==="pass"?"es":"s")
  const write=(id,t)=>{$(id).textContent=t}
  const choice=(id,yes)=>$(id).setAttribute("aria-pressed",String(yes))
  const element=(tag,content,cls="")=>{
    const node=document.createElement(tag)
    node.textContent=content
    if(cls)node.className=cls
    return node
  }
  const area=$("why")
  let stop,listen,returnTo=null,serial=0,pending=false,turn=0,tone=null,series=null
  let state=null,model=null,session=null,passes=[],measure=[],mode="",axis="place",phase=false
  let info=null,fine=false
  const solver=()=>fine?SkyEnvelope:L
  let resolution=null
  function releaseBounds(){
    SkyTimeView.reset()
    delete $("resolve-state").dataset.state
    if(resolution?.running)SkyJobs.cancel()
    resolution=null
    $("resolve-now").textContent="Check fractional times"
    $("resolve-detail").hidden=$("resolve-meter").hidden=true
    $("resolve-meter").value=0
    write("resolve-state","");write("resolve-facts","")
    $("resolve-caution").hidden=false
  }
  function describeBounds(result,budget){
    const {state,space,time,seen,retained,witnesses}=result
    const floor=(x,scale)=>Math.floor(x*scale)/scale
    const ceil=(x,scale)=>Math.ceil(x*scale)/scale
    let title,explanation
    if(state==="bounded"){
      title="One answer could cover every fit in this model."
      explanation="All remaining possibilities lie within "+number(ceil(space[1],1))+
        " m of a common point and "+ceil(time[1],100).toFixed(2)+" s of a common start."
    }else if(state==="apart"){
      title="No single answer can cover all the fits."
      const reasons=[]
      if(space[0]>250)reasons.push(space[0]<251?"more than 250 m in space":"at least "+number(floor(space[0],1))+" m in space")
      if(time[0]>2)reasons.push(time[0]<2.01?"more than two seconds in time":"at least "+floor(time[0],100).toFixed(2)+" s in time")
      explanation="Any estimate must miss a compatible explanation by "+reasons.join(". The same test also forces an error of ")+"."
    }else if(state==="empty"){
      title="No fit survived the continuous check."
      explanation="Even allowing fractional starts and positions between grid points, the measured pitch conflicts with the available paths."
    }else{
      title="Still unresolved at this precision."
      explanation=witnesses?"The search found fits but could neither bound them within the targets nor establish a conflict.":
        "Some intervals could still fit. No exact example was found before the calculation limit."
    }
    write("resolve-state",title+" "+explanation)
    $("resolve-state").dataset.state=state
    SkyTimeView.show(result,"resolve-detail")
    const places=amount(witnesses,"tested fit")
    write("resolve-facts",pct(budget)+" · "+number(seen)+" space and time boxes checked · "+
      number(retained)+" left at the last step · "+places+". This separate search may test different points than the grid.")
    $("resolve-caution").hidden=false
  }
  async function resolveNow(){
    if(!model||pending)return
    if(resolution?.running){
      releaseBounds()
      $("resolve-detail").hidden=false;$("resolve-caution").hidden=true
      write("resolve-state","Check cancelled. No partial result was used.")
      return
    }
    SkyTimeView.reset()
    const trial={budget:Number($("budget").value),running:true}
    resolution=trial
    $("resolve-detail").hidden=$("resolve-meter").hidden=false
    $("resolve-caution").hidden=true
    $("resolve-now").textContent="Cancel check"
    write("resolve-state","Checking places between samples and every fractional start…")
    delete $("resolve-state").dataset.state
    write("resolve-facts","")
    try{
      const result=await SkyJobs.start({type:"continuous",budget:trial.budget,passes},(_,v)=>{
        if(trial===resolution)$("resolve-meter").value=v
      })
      if(trial!==resolution)return
      describeBounds(result,trial.budget)
    }catch{
      if(trial!==resolution)return
      write("resolve-state","Couldn’t finish the check. No partial results were used.")
    }finally{
      if(trial===resolution){
        trial.running=false
        $("resolve-meter").hidden=true
        $("resolve-now").textContent="Check again"
      }
    }
  }
  function resetCalculation(){
    SkyMoments.reset()
    releaseBounds()
    serial++
    if(pending)SkyJobs.cancel()
    pending=false
    model=state=null
    $("limit-more").open=false
    $("limit-ready").hidden=$("limit-progress").hidden=true
    $("limit-meter").value=0
    for(const id of ["limit-status","limit-witnesses","limit-state","limit-bound","limit-count",
      "limit-table","mesh-result","mesh-status","mesh-detail","limit-grid","limit-supported","line-a","line-b","limit-measure","step-place","step-clock"])write(id,"")
    D.clear()
  }
  function clear(){
    if(!session&&!area.open)return
    resetCalculation()
    stop()
    SkyTimeView.clear()
    session=series=info=null
    passes=[];measure=[];mode="";tone=null;axis="place";phase=false;fine=false
    $("limit-pass").replaceChildren()
    for(const id of ["why-kind","why-title","limit-note","budget-label"])write(id,"")
    $("budget").value="200";$("budget").removeAttribute("aria-valuetext")
    $("why").scrollTop=0
    if(area.open)area.close()
    const button=returnTo
    returnTo=null
    if(button&&!button.hidden)button.focus()
  }
  function open(config){
    stop()
    session=config
    returnTo=config.trigger
    turn=0
    $("turn").value="0";$("twin-pass").value="2"
    $("geo-more").open=$("turn-more").open=false
    $("turn-tolerance").value="5";$("turn-flex").checked=false
    area.showModal()
    $("why-close").focus()
    if(config.precision){
      resetCalculation()
      mode="precision"
      $("geo-view").hidden=$("limit-view").hidden=true
      write("why-kind","Generated sound · Two passes")
      write("why-title","A misleading fit")
      area.scrollTop=0
      SkyTimeView.precision()
    }else if(config.geometry)geometry()
    else{
      const prefix=config.examples?.every((n,i)=>n===i)
      configure({items:config.items,ids:config.examples,utc:config.utc,caption:config.caption,
        selectable:!!prefix,warning:config.warning},"match")
    }
  }
  function geometry(){
    resetCalculation();stop()
    mode="geometry";passes=[];measure=[];info=null
    $("geo-view").hidden=false;$("limit-view").hidden=true
    write("why-kind","Generated sound · 3 crossing flights")
    write("why-title","Two places, one sound")
    area.scrollTop=0
    drawGeometry()
  }
  const diffText=gap=>gap<1e-8?"0 Hz":gap<.01?"under 0.01 Hz":gap.toFixed(gap<1?2:1)+" Hz"
  function drawGeometry(){
    stop()
    const index=Number($("twin-pass").value),flights=T.flights(turn)
    const last=T.compare(flights[2])
    series=index===2?last:T.compare(flights[index])
    const heading=(405-turn)%360
    D.geometry(flights,turn,index)
    D.pitch(series)
    if($("turn-more").open)D.frontier(turn)
    write("turn-label",turn+"°")
    $("turn").setAttribute("aria-valuetext",turn+" degree turn. Heading "+heading+" degrees clockwise from north.")
    choice("twin-reset",turn===0);choice("twin-turn",turn===90)
    write("twin-state",turn?"The third flight separates A and B":"Three flights. Two identical pitch histories.")
    write("turn-hint",turn?"Flights 1 and 2 still sound alike at both places. Flight 3 now differs by up to "+
      diffText(last.gap)+".":"The places are 3.98 km and 36 seconds apart. Turn flight 3 to see what can tell them apart.")
    write("twin-gap","Max gap · "+diffText(series.gap))
    write("geo-numbers",turn?"Turned "+turn+"°. For flight 3, B would need a pitch allowance of ±"+
      (100*last.required).toFixed(3)+"% to fit A’s steady-source curve. If both sources could vary, a shared curve would require ±"+
      (100*last.common).toFixed(3)+"% at each place. These checks use 222 sample times.":"With no turn, both locations require zero pitch variation for all three steady-source curves.")
    const indexMax=series.points.reduce((a,p)=>Math.abs(p.a-p.b)>Math.abs(a.a-a.b)?p:a)
    const t=series.gap<1e-8?28:indexMax.t
    series.start=Math.min(T.duration-4,Math.max(0,Math.round(t-2)))
    write("sound-caption","Four-second tone · "+series.start+"–"+(series.start+4)+" s of flight "+(index+1)+".")
  }
  function hear(i){
    const again=tone===i
    stop()
    if(again)return
    const f=T.flights(turn)[Number($("twin-pass").value)]
    const index=SkyMatch.rate*series.start
    const y=T.signal(f,T.positions[i]).slice(index,index+SkyMatch.rate*4)
    for(let j=0;j<160;j++){y[j]*=j/160;y[y.length-1-j]*=j/160}
    const key=i?"sound-b":"sound-a",label=i?"B":"A"
    $(key).querySelector("span").textContent="Stop "+label
    choice(key,true);tone=i
    listen(y,()=>{
      choice(key,false);tone=null
      $(key).querySelector("span").textContent="Hear "+label
    })
  }
  function turnFlight(v){
    turn=v;$("turn").value=String(v);$("twin-pass").value="2"
    drawGeometry()
  }
  function loadTones(){
    stop()
    const items=T.items(turn).map(item=>({...item,trace:SkyMatch.trace(SkyMatch.spectrum(item.y))}))
    configure({items,utc:items[0].utc,caption:"Simulation · "+turn+"° turn",
      warning:"Signal generated at A. Only measured tones enter this check."},"tones")
    $("geometry-back").focus()
  }
  function configure(config,kind){
    resetCalculation();stop()
    mode=kind;info=config;axis="place";fine=!!config.fine
    $("geo-view").hidden=true;$("limit-view").hidden=false
    $("limit-group").hidden=!config.selectable
    $("geometry-back").hidden=kind!=="tones"
    $("phase-toggle").hidden=true
    $("limit-pass").replaceChildren()
    write("why-kind",config.caption+" · "+amount(config.items.length,"pass"))
    write("why-title",kind==="tones"?"What survives measurement?":"What else fits?")
    write("limit-note",config.warning||"All supplied paths and seconds. The main estimate stays fixed.")
    area.scrollTop=0
    for(const b of $("limit-group").children)b.setAttribute("aria-pressed",String(Number(b.value)===config.items.length))
    const raw=config.items.map(L.extract)
    if(raw.some(p=>!p)){
      $("limit-progress").hidden=false;$("limit-meter").hidden=true
      write("limit-status","A pass lacks a usable pitch trace or a flight path. Try another turn or review the pass.")
      return
    }
    measure=raw.map((pass,i)=>({pass,result:SkyPhase.refine(config.items[i].y,pass.points)}))
    const suitable=measure.some(m=>m.result.usable)
    $("phase-toggle").hidden=!suitable
    phase=kind==="tones"&&suitable
    $("budget").value=kind==="tones"?"25":"200"
    $("limit-pass").hidden=config.items.length<2
    for(const [i] of raw.entries())$("limit-pass").add(new Option("Pass "+(i+1),i))
    $("limit-pass").value=String(config.items.length-1)
    compute()
  }
  function sparse(list){
    const grid=new Uint16Array(64*64*61).fill(L.INF)
    for(let i=0;i<list.length;i+=2)grid[list[i]]=list[i+1]
    return grid
  }
  function cached(){
    if(fine){
      if(mode==="tones")return SkyMeshCache.read((phase?"phase":"ridge")+turn)
      if(!phase&&info.ids)return SkyEnvelope.combine(info.ids.map(i=>SkyMeshCache.read("sample"+i)))
      return null
    }
    if(mode==="tones"){
      const data=lesson[(phase?"phase":"ridge")+turn]
      return data?sparse(data):null
    }
    if(!phase&&info.ids)return L.intersect(info.ids.map(i=>sparse(examples[i])))
    return null
  }
  async function compute(force=false){
    resetCalculation()
    const key=serial
    choice("mesh-check",fine)
    write("mesh-check",fine?"Use centres only":"Check between centres")
    choice("phase-pick",phase);choice("ridge-pick",!phase)
    passes=measure.map(({pass,result})=>phase?{tracks:pass.tracks,points:result.points}:pass)
    const show=(text,value)=>{
      if(key!==serial)return
      $("limit-meter").value=value
      if($("limit-status").textContent!==text)write("limit-status",text)
    }
    try{
      let grid=force?null:cached()
      if(!grid){
        pending=true;$("limit-progress").hidden=false;$("limit-meter").hidden=false
        show("Checking all supplied paths and times…",0)
        const result=await SkyJobs.start({type:fine?"envelope":"limits",passes},show)
        if(key!==serial)return
        grid=fine?result:result.grid;pending=false
      }
      model=solver().profile(grid)
      $("limit-progress").hidden=true
      $("limit-ready").hidden=false
      $("limit-settings").children[0].disabled=model.minimum>L.MAX
      const touch=(kind,copy)=>{
        const b=$("step-"+kind),v=solver().critical(model,kind)
        b.disabled=v==null
        b.value=String(v??"")
        b.textContent=copy+(v==null?" · No conflict through 5%":" · "+pct(v))
      }
      touch("place","250 m");touch("clock","2 seconds")
      $("critical-steps").hidden=model.minimum>L.MAX
      const count=measure.filter(m=>m.result.usable).length
      write("limit-measure",phase?"Phase refinement applies to "+count+" of "+passes.length+
        " passes. It measures local phase speed on isolated tones. All other measurements are unchanged.":
        "Tracked pitch uses the original spectrum. "+(count?"Toggle phase refinement to compare isolated tones.":
        "No pass met the isolated-tone requirement for phase refinement."))
      render()
      if(force){$("budget").focus();$("limit-more").open=false}
    }catch(e){
      if(key!==serial)return
      pending=false;$("limit-ready").hidden=true;$("limit-progress").hidden=false;$("limit-meter").hidden=true
      show("The comparison could not finish. Close and try another pass.",0)
    }
  }
  function clockStamp(off){
    const day=t=>new Date(t*1000).toISOString()
    const midnight=day(info.utc+30).slice(0,10)!==day(info.utc-30).slice(0,10)
    return day(info.utc+off).slice(midnight?0:11,19).replace("T"," ")
  }
  function place(p){
    const km=(v,pos,neg)=>(Math.abs(v)/1000).toFixed(2)+" "+(v>0?pos:neg)
    return km(p.x,"E","W")+" · "+km(p.y,"N","S")+" km"
  }
  function endpoints(ends){
    const node=$("limit-witnesses")
    node.replaceChildren()
    for(const [i,p] of ends.entries()){
      const row=element("div",""),detail=element("div","")
      detail.append(element("strong",clockStamp(p.offset)+" UTC"),element("span",place(p)))
      row.append(element("b",i?"B":"A",i?"tag-b":"tag-a"),detail)
      node.append(row)
    }
    if(!ends.length)node.append(element("p","No tested place and second fit together."))
  }
  function figures(ends){
    const table=$("limit-table")
    table.replaceChildren()
    if(!$("limit-more").open||!ends.length)return
    for(const [i,p] of ends.entries()){
      table.append(element("h3",(i?"B":"A")+" · "+place(p)+" · "+clockStamp(p.offset)+" UTC"))
      for(const [j,pass] of passes.entries()){
        const w=L.witness(pass,p)
        table.append(element("p","Pass "+(j+1)+" uses path "+(w.id+1)+" of "+pass.tracks.length+
          " at "+w.c+" m/s. Corrected pitch ranges from "+w.low.toFixed(2)+" to "+w.high.toFixed(2)+
          " Hz across "+w.samples.length+" samples. The fitted tone is "+w.carrier.toFixed(2)+" Hz and needs "+pct(w.cost)+"."))
      }
    }
  }
  function render(){
    if(!model)return
    const budget=Number($("budget").value)
    if(resolution?.budget!==budget)releaseBounds()
    state=solver().summary(model,budget)
    $("budget").setAttribute("aria-valuetext","plus or minus "+(budget/100).toFixed(2)+" percent")
    write("budget-label",pct(budget))
    for(const button of $("limit-settings").children)button.setAttribute("aria-pressed",
      String((button.value==="min"?model.minimum:Number(button.value))===budget))
    const isPlace=axis==="place",ends=isPlace?state.ends:solver().clockEnds(model,state)
    const pair=ends.length>1
    choice("far-pair",isPlace);choice("wide-pair",!isPlace)
    const selected=Number($("limit-pass").value),pass=passes[selected]
    const list=ends.map(p=>{
      const w=L.witness(pass,p)
      if(!w||w.cost>budget)throw Error("Unsupported displayed example.")
      return {...w,track:pass.tracks[w.id]}
    })
    D.feasible(model,state,ends,list);endpoints(ends);figures(ends)
    write("mesh-status",fine?"Nine positions per cell":"One position per cell")
    write("mesh-result",fine?number(state.original)+" cell and second pairs fit at the centres. Searching between them confirms "+
      number(state.extra)+" more. "+number(state.uncertain)+" remain unresolved.":
      "A cell centre can miss a possible answer. Test eight more positions in each cell.")
    $("mesh-key").hidden=!fine
    write("mesh-detail",fine?"Tested 2,248,704 position and second pairs. "+
      number(state.witnessed)+" of 249,856 cell and second pairs have a fit. "+
      number(249856-state.possible)+" fall outside a conservative range of possible pitch shifts. "+
      number(state.uncertain)+" remain unresolved by this calculation. The actual location inside each square can still matter.":
      "Tested 249,856 pairs at cell centres only.")
    const distance=state.distance
    const clock=L.runs(state.seconds).map(([a,b])=>a===b?signed(a):signed(a)+" to "+signed(b)).join(", ")
    const supported=clock?"Compatible corrections in seconds, "+clock+".":"No tested second is compatible."
    write("limit-supported",supported)
    $("limit-seconds").setAttribute("aria-label",supported)
    write("limit-grid",amount(state.cells.length,"sampled place")+", "+amount(state.seconds.length,"second")+
      " and "+amount(state.count,"pair")+" at "+pct(budget)+". "+(model.minimum>L.MAX?"No fit through ±5%.":
      "First fit at "+pct(model.minimum)+".")+" Blue marks show compatible positions. Dashed lines follow the paths used by the examples.")
    const empty=!state.count,none=model.minimum>L.MAX
    let title,detail
    if(empty){
      title=none?"No sampled fit through ±5%":"No fit on this grid"
      detail=fine&&state.uncertain?"No tested point fits. The unresolved cells could still contain an answer.":
        none?"The tracks, sound or sampling grid may miss the right explanation.":
        "The first tested place and second appear at "+pct(model.minimum)+". Try First fit."
    }else if(!pair){
      title=isPlace?"One tested place fits":"One tested second fits"
      detail=fine&&state.uncertain?"Other locations remain unresolved. One sampled answer can still be wrong.":
        "A single point on this grid can still be wrong. Missing flights and gaps matter."
    }else if(isPlace){
      title=(distance/1000).toFixed(2)+" km between possible places"
      detail="A single estimate must miss one place by "+number(Math.floor(distance/2))+" m or more."
    }else{
      title=state.span+" seconds between possible starts"
      detail="A single estimate must miss one start by "+state.span/2+(state.span===2?" second":" seconds")+" or more."
    }
    write("limit-state",title);write("limit-bound",detail)
    write("limit-count",amount(state.cells.length,"place")+" · "+amount(state.seconds.length,"second")+" · "+
      amount(state.count,"pair")+(state.seconds.includes(-30)||state.seconds.includes(30)?" · Reaches the clock limit":""))
    $("limit-axes").hidden=$("limit-plot").hidden=empty
    if(empty){
      SkyMoments.reset()
      write("line-a","");write("line-b","")
      $("limit-line").width=$("limit-line").width
      $("limit-line").removeAttribute("aria-label")
    }else{
      const y=info.items[selected].y
      const marks=SkyMoments.render(list,ends,y)
      D.corrected(list,y.length/SkyMatch.rate,budget,marks)
      for(const [j,id] of ["line-a","line-b"].entries()){
        $(id).hidden=!list[j]
        write(id,list[j]?(j?"B":"A")+" · "+list[j].carrier.toFixed(1)+" Hz · "+pct(list[j].cost):"")
      }
    }
  }
  function init(callbacks){
    stop=callbacks.stop;listen=callbacks.listen
    SkyTimeView.init(callbacks)
    SkyMoments.init(callbacks,render)
    $("why-close").onclick=clear
    area.oncancel=e=>{e.preventDefault();clear()}
    area.onclose=()=>{if(!area.open&&session)clear()}
    $("turn").oninput=()=>turnFlight(Number($("turn").value))
    $("turn-more").ontoggle=()=>{if($("turn-more").open)D.frontier(turn)}
    $("turn-tolerance").onchange=$("turn-flex").onchange=()=>D.frontier(turn)
    $("turn-best").onclick=()=>turnFlight(SkyTurn.scan().nominal.turn)
    $("turn-peak").onclick=()=>turnFlight(SkyTurn.scan().peak.turn)
    $("turn-optimal").onclick=()=>{
      $("turn-more").open=true
      turnFlight(SkyTurn.scan().nominal.turn)
      $("turn-more").querySelector("summary").focus()
    }
    $("twin-reset").onclick=()=>turnFlight(0)
    $("twin-turn").onclick=()=>turnFlight(90)
    $("twin-pass").onchange=drawGeometry
    $("sound-a").onclick=()=>hear(0)
    $("sound-b").onclick=()=>hear(1)
    $("twin-measure").onclick=loadTones
    $("geometry-back").onclick=()=>{geometry();$("turn").focus()}
    for(const b of $("limit-group").children)b.onclick=()=>{
      if(!info?.selectable)return
      const ids=Array.from({length:Number(b.value)},(_,i)=>i)
      const items=ids.map(i=>session.items[i]||SkyExamples.read(i))
      const budget=$("budget").value
      configure({...info,items,ids,fine},"match")
      $("budget").value=budget;render()
    }
    $("resolve-now").onclick=resolveNow
    $("mesh-check").onclick=()=>{
      fine=!fine
      const action=compute()
      if(pending)$("why-close").focus()
      action.then(()=>{if(model&&area.open&&mode!=="geometry")$("mesh-check").focus()})
    }
    $("phase-pick").onclick=()=>{phase=true;compute()}
    $("ridge-pick").onclick=()=>{phase=false;compute()}
    $("limit-redo").onclick=()=>{$("why-close").focus();area.scrollTop=0;compute(true)}
    $("budget").oninput=render
    $("far-pair").onclick=()=>{axis="place";render()}
    $("wide-pair").onclick=()=>{axis="clock";render()}
    $("limit-pass").onchange=render
    $("limit-more").ontoggle=()=>{if(model)render()}
    for(const b of $("limit-settings").children)b.onclick=()=>{
      $("budget").value=b.value==="min"?String(model.minimum):b.value;render()
    }
    for(const kind of ["place","clock"])$("step-"+kind).onclick=()=>{
      axis=kind;$("budget").value=$("step-"+kind).value;render();$("budget").focus()
    }
  }
  return {init,open,clear}
})()
