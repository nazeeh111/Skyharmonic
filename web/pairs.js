/* A read-only question about the fitted grid. Neither selecting a pair
   nor demonstrating a mismatch is allowed to re-fit or grade a pass. */
const SkyPairs=(()=>{
  "use strict"
  const M=SkyMatch,$=id=>document.getElementById(id)
  const box=$("pair-check"),cell=$("pair-location"),second=$("pair-second")
  const mark=$("pair-mark"),canvas=$("pair-chart")
  const pct=v=>v<=0?"0%":v<.001?"<0.1%":v>.999&&v<1-1e-10?">99.9%":(100*v).toFixed(1)+"%"
  const counts=n=>n.toLocaleString("en-US")
  let result=null,projection=null,epoch=0,grid=null,anchor=-1
  const stamp=b=>new Date((epoch+b-30)*1000).toISOString()
  const position=k=>M.point(k,Math.floor(M.probes/2))
  function label(k){
    const {x,y}=position(k)
    const km=v=>(Math.abs(v)/1000).toFixed(2)+" km"
    return km(x)+(x<0?" W":" E")+", "+km(y)+(y<0?" S":" N")
  }
  function clear(){
    grid=null
    mark.hidden=true
    cell.replaceChildren();second.replaceChildren()
    for(const id of ["title","reading","overview","place-weight","time-weight","weight"])$("pair-"+id).textContent=""
    canvas.getContext("2d").clearRect(0,0,canvas.width,canvas.height)
    canvas.setAttribute("aria-label","No cell selected")
  }
  function reset(){
    result=projection=null;epoch=0;anchor=-1;box.open=false;box.hidden=true
    clear()
  }
  function initialize(){
    if(!result||!box.open)return
    grid=SkyEvidence.pairs(result)
    if(!grid?.cells.size){reset();return}
    const count=grid.possible===1?"One combination fits. ":
      counts(grid.supported)+" of "+counts(grid.possible)+" combinations of place and time fit. "
    $("pair-overview").textContent=count+"The shaded area and start interval together hold "+
      pct(grid.share)+" of the model weight."
    for(const k of grid.order)cell.append(new Option(label(k),k))
    const midnight=stamp(0).slice(0,10)!==stamp(60).slice(0,10)
    box.classList.toggle("midnight",midnight)
    for(let b=0;b<61;b++){
      const s=stamp(b)
      second.append(new Option((midnight?s.slice(5,10)+" ":"")+s.slice(11,19),b))
    }
    selectAnchor()
  }
  function selectAnchor(){
    const k=grid.cells.has(anchor)?anchor:grid.order[0]
    cell.value=String(k)
    second.value=String(grid.cells.get(k).best)
    update()
  }
  function bind(view,clock,index,map){
    if(clock!==null||view.single||!view.result.joint){reset();return}
    const active=view.shown.parts[index]
    const k=Math.floor((active.x+10000)/M.step)+M.G*Math.floor((active.y+10000)/M.step)
    const changed=view.result!==result||epoch!==view.utc,refocus=anchor!==k
    result=view.result;epoch=view.utc;projection=map;anchor=k;box.hidden=false
    if(changed)clear()
    if(!box.open)return
    if(!grid)initialize()
    else if(refocus)selectAnchor()
    else update()
  }
  function plot(weights,b,text){
    const c=canvas.getContext("2d"),w=canvas.width,h=canvas.height,step=w/61
    c.fillStyle="#0c151c";c.fillRect(0,0,w,h)
    for(const [row,data] of [result.all.time,weights].entries()){
      const high=Math.max(...data),base=(row+1)*h/2-4
      c.fillStyle=row?"#83e7cc":"#aab7c1"
      for(let j=0;j<data.length;j++)if(data[j]){
        const y=Math.max(2,data[j]/high*(h/2-10))
        c.fillRect(step*j+1,base-y,step-2,y)
      }
    }
    c.strokeStyle="#ffd28a";c.lineWidth=4
    c.strokeRect(b*step+2,2,step-4,h-4)
    canvas.setAttribute("aria-label","Relative time weights across the map and for the chosen cell. "+text)
  }
  function update(){
    if(!grid||!box.open)return
    const k=Number(cell.value),b=Number(second.value),row=grid.cells.get(k)
    const {x,y}=position(k),half=M.step/2,surface=$("surface")
    const side=100*projection.cell/surface.width+"%"
    Object.assign(mark.style,{left:100*projection.x(x-half)/surface.width+"%",
      top:100*projection.y(y+half)/surface.height+"%",width:side,height:side})
    mark.hidden=false
    const w=row.weights[b],a=result.all,any=a.time[b]
    const title=$("pair-title")
    title.textContent=w?"This pair has support":any?"This pair has no support":"No cell supports this time"
    title.className=w?"":"bad"
    const reading="Within this cell, "+pct(w/a.mass[k])+" of the weight falls at "+
      stamp(b).slice(0,19).replace("T"," ")+" UTC."
    $("pair-reading").textContent=reading
    $("pair-place-weight").textContent=pct(a.mass[k]/a.total)
    $("pair-time-weight").textContent=pct(any/a.total)
    $("pair-weight").textContent=pct(w/a.total)
    $("pair-miss").hidden=row.miss===null
    plot(row.weights,b,reading)
  }
  function pick(x,y){
    if(!grid||!box.open)return false
    const i=Math.floor((x-projection.x(-10000))/projection.cell)
    const j=Math.floor((projection.y(-10000)-y)/projection.cell)
    if(i<0||j<0||i>=M.G||j>=M.G||!grid.cells.has(i+j*M.G))return false
    cell.value=String(i+j*M.G);update()
    return true
  }
  function choose(b){
    if(!grid||!Number.isInteger(b)||b<0||b>60)return
    second.value=String(b);update()
  }
  box.ontoggle=()=>{if(!box.open)clear();else if(!grid)initialize()}
  cell.onchange=second.onchange=update
  $("pair-best").onclick=()=>choose(grid?.cells.get(Number(cell.value))?.best)
  $("pair-miss").onclick=()=>choose(grid?.cells.get(Number(cell.value))?.miss)
  canvas.onclick=e=>{
    const r=canvas.getBoundingClientRect()
    choose(Math.floor(61*(e.clientX-r.left)/r.width))
  }
  function example(){
    if(!result||box.hidden)return
    box.open=true
    initialize()
    if(!$("pair-miss").hidden)$("pair-miss").click()
    box.querySelector("summary").focus()
    box.scrollIntoView({block:"center"})
  }
  return {bind,pick,reset,example}
})()
