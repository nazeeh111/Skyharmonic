/* A separate view of the same fitted samples. Changing the clock limit
   never edits the recording, the fit or the acceptance decision. */
const SkyClockView=(()=>{
  "use strict"
  const el=k=>document.getElementById(k?"budget-"+k:"budget")
  const put=(k,s)=>{el(k).textContent=s}
  const bound=i=>i?"±"+i/2+" s":"Exact"
  const delta=s=>(s<0?"−":s>0?"+":"")+Math.abs(s)+" s"
  const side=(v,a,b)=>Math.round(Math.abs(v)).toLocaleString("en-US")+" m "+(v<0?a:b)
  let current=null,missing=true
  const ranges=groups=>groups.map(([a,b])=>a===b?delta(a):delta(a)+" to "+delta(b)).join(" · ")
  function startTimes(scores,i,target,grid,pct){
    const spans=SkyTimeOptions.bands(scores,i,target)
    const best=SkyTimeOptions.intervals(scores,i)
    put("feasible","Starts that can keep "+100*target+"%")
    const rail=el("rail")
    rail.replaceChildren()
    for(const [a,b] of spans){
      const mark=document.createElement("i")
      mark.style.left=(a+30)/.6+"%"
      if(a===b)mark.className="instant"
      else mark.style.width=(b-a)/.6+"%"
      rail.append(mark)
    }
    const possible=spans.length===0?"No start reaches this target.":ranges(spans)+" from the estimated start."
    put("window",possible)
    const fixed=scores[2*(grid.offset+30)]
    const tied=best.length?(best.length===1&&best[0][0]===best[0][1]?"The best correction is ":"The highest share is possible at ")+ranges(best)+".":"No correction retains positive weight."
    put("winners",tied+" Keeping the original grid time and moving only the location retains at most "+pct(fixed)+".")
    return possible
  }
  function point(q,utc,label,original=false){
    if(!original&&!q.value)return "No single answer retains positive weight for every allowed error."
    const iso=new Date(1000*(utc+q.offset)).toISOString().replace(/\.000Z$/,"Z").replace(/\.500Z$/,".5Z")
    return label+iso.slice(0,-1).replace("T"," ")+" UTC, "+
      side(q.x,"west","east")+" and "+side(q.y,"south","north")+" of the search centre."+(original?"":" It can lie between fits.")
  }
  function render(){
    if(!current)return
    const {curve,n,utc,pct,failed,grid}=current
    const has=!!curve[0].robust,robust=has&&missing,key=robust?"robust":"full"
    const i=Math.round(2*el("bound").valueAsNumber),row=curve[i],pick=row[key]
    const aim=Number(el("keep").value)
    const target=aim/100
    const limit=curve.reduce((best,v,k)=>v[key].value>=target?k:best,-1)
    el("all").setAttribute("aria-pressed",String(!robust))
    el("delete").hidden=!has
    el("delete").setAttribute("aria-pressed",String(robust))
    put("name",n===1?"This pass":"All passes")
    put("high",pct(row.full.value))
    put("low",has?pct(row.robust.value):"")
    put("amount",bound(i))
    el("bound").setAttribute("aria-valuetext",i?"Up to "+i/2+" seconds in either direction":"Exact shared clock")
    el("target-line").style.bottom=aim+"%"
    const columns=el("columns").children
    for(const [j,q] of curve.entries()){
      const column=columns[j],size=100*q[key].value
      column.style.setProperty("--share",size+"%")
      column.classList.toggle("active",j===i)
      column.classList.toggle("enough",size>=aim)
      const entry=el("rows").children[j]
      entry.classList.toggle("current",j===i)
      entry.children[1].textContent=pct(grid.series[j][key].value)
    }
    const next=limit+1
    const atLimit=limit>=0&&i===limit
    put("title",limit<0?"Timing alone cannot reach "+aim+"%":limit===0?"Only an exact clock reaches "+aim+"%":
      limit===12?"At least "+bound(limit)+" is tolerable":"The limit is "+bound(limit))
    const detail=limit<0?"Even with exact timing the best share is "+pct(curve[0][key].value)+". Check the flight evidence.":
      "At "+(limit?bound(limit):"the exact time")+" one answer retains "+pct(curve[limit][key].value)+"."+
      (next>12?" This is the widest error tested.":" At "+bound(next)+" the best share falls to "+pct(curve[next][key].value)+".")
    put("detail",detail)
    const go=limit<0?0:atLimit&&next<=12?next:limit
    el("edge").disabled=go===i
    put("edge",go?"Try "+bound(go):"Try exact timing")
    el("edge").onclick=()=>{
      el("bound").value=String(go/2)
      render()
      el("bound").focus({preventScroll:true})
    }
    const options=startTimes(current.starts[key][i],i,target,grid,pct)
    const fixed=grid.series[i][key]
    const distance=pick.value?Math.hypot(grid.x-pick.x,grid.y-pick.y):null
    const movement=distance===null?"—":Math.round(distance).toLocaleString("en-US")+" m · "+delta(pick.offset-grid.offset)
    put("fixed",pct(fixed.value));put("best",pct(pick.value));put("move",movement)
    put("caption","Grid uses "+(robust?"every omission":"all selected passes")+". Other columns maximize weight within 250 m and two seconds.")
    const when=i?"For errors up to "+bound(i):"With an exact clock"
    const scenario=robust?", even if a pass is missing":""
    const optimal=pick.value?pct(pick.value):"no positive share"
    const ties=Math.abs(fixed.value-pick.value)<1e-9
    const note=ties?"No other answer retains more weight.":"A different answer retains "+optimal+". A higher share can still be less accurate."
    put("summary",when+scenario+", the original grid point retains "+pct(fixed.value)+". "+note)
    const status=document.createElement("span")
    status.className="sr";status.textContent=" Starts reaching "+aim+"%. "+options
    el("summary").append(status)
    const lost=pick.drop?"omit pass "+pick.drop:n===1?"use this pass":"keep every pass"
    const move=pick.bias?"shift all start times by "+delta(pick.bias):"keep the clock unchanged"
    put("case",failed?"At least one deletion has no shared fit. Only the complete fit can be tested.":
      pick.value?"For the best model share, one worst case is to "+lost+" and "+move+".":
      "Narrow the clock error or check the flight evidence. The original fit stays unchanged.")
    put("base",point(grid,utc,"The original grid point is ",true))
    put("point",point(pick,utc,"One optimized summary is "))
    put("study","15 of 64 simulated sessions yielded a three-pass fit. Optimizing the weakest share raised it in all 15 at ±1.5 s. Across the entire clock range, the original point hit both targets 11 times and the optimized summary hit 6 times. Your match stays unchanged.")
  }
  function show(data,count,utc,pct){
    current={curve:data.curve,grid:data.grid,starts:data.starts,n:count,utc,pct,failed:!!data.missing.length}
    const rows=el("rows"),columns=el("columns")
    rows.replaceChildren();columns.replaceChildren()
    put("head",count===1?"This pass":"All passes")
    el("omit").hidden=!data.robust
    for(const [i,r] of data.curve.entries()){
      columns.append(document.createElement("i"))
      const row=document.createElement("tr")
      const values=[bound(i),"",pct(r.full.value)]
      if(r.robust)values.push(pct(r.robust.value))
      for(const [k,v] of values.entries()){
        const cell=document.createElement(k?"td":"th")
        if(!k)cell.scope="row"
        cell.textContent=v
        row.append(cell)
      }
      rows.append(row)
    }
    render()
  }
  function clear(reset=false){
    current=null
    el("edge").onclick=null
    el("options").open=false
    el("bound").removeAttribute("aria-valuetext")
    for(const k of ["summary","detail","case","rows","columns","title","amount","point","high","low","edge","base","fixed","best","move","study","caption","feasible","rail","window","winners"])put(k,"")
    if(reset){
      el("keep").value="50";el("bound").value="2";missing=true
    }
  }
  el("bound").oninput=render
  el("keep").onchange=render
  el("all").onclick=()=>{missing=false;render()}
  el("delete").onclick=()=>{missing=true;render()}
  return {show,clear}
})()
