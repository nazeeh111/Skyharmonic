/* Timeline operations are deliberately independent of the traffic index.
   Start and duration are integer sample-clock seconds from the file origin. */
const SkyRecording=(()=>{
  "use strict"
  const $=id=>document.getElementById(id),rate=SkyMatch.rate
  function clock(seconds){
    seconds=Math.max(0,Math.floor(seconds))
    return Math.floor(seconds/60)+":"+String(seconds%60).padStart(2,"0")
  }
  function seconds(text){
    if(/^\d{1,4}$/.test(text))return Number(text)
    if(!/^\d{1,2}:[0-5]\d$/.test(text))return NaN
    const [m,s]=text.split(":")
    return Number(m)*60+Number(s)
  }
  const make=(tag,text)=>{const el=document.createElement(tag);el.textContent=text;return el}
  function paint(canvas,source,ranges,selected=-1){
    const {width:w,height:h}=canvas,c=canvas.getContext("2d")
    const scale=w*rate/source.y.length
    c.fillStyle="#0d1419";c.fillRect(0,0,w,h)
    const ticks=source.y.length/rate>300?60:15
    c.fillStyle="#27333b"
    for(let x=scale*ticks;x<w;x+=scale*ticks)c.fillRect(x,0,1.5,h)
    for(const [j,r] of ranges.entries()){
      c.fillStyle=selected<0||j===selected?"#16413d":"#25333d"
      c.fillRect(r.start*scale,0,(r.end-r.start)*scale,h)
    }
    const data=source.overview,dx=w/data.length
    for(let i=0,j=0;i<data.length;i++){
      const pos=dx*i
      while(j<ranges.length&&pos>=ranges[j].end*scale)j++
      const right=ranges[j]
      c.fillStyle=right&&pos>=right.start*scale?(selected<0||selected===j?"#8be5ce":"#9cafbe"):"#435966"
      const level=Math.max(1,data[i]*(h*.45))
      c.fillRect(pos,h*.5-level,Math.max(1,dx-.4),level*2)
    }
    for(const [j,r] of ranges.entries()){
      c.strokeStyle=selected<0||j===selected?"#8be5ce":"#7f98a5"
      c.lineWidth=2
      c.strokeRect(r.start*scale,1,(r.end-r.start)*scale,h-2)
    }
  }
  function display(source,clips,choose){
    $("overview").hidden=!source
    $("bands").replaceChildren()
    if(!source)return
    const length=source.y.length/rate
    $("overview-title").textContent=clock(length)+" recording"
    $("overview-note").textContent="Select a pass to inspect it"
    $("timeline-mid").textContent=clock(length/2)
    $("timeline-end").textContent=clock(length)
    for(const [i,p] of clips.entries()){
      const b=make("button",String(i+1))
      b.type="button";b.title="Pass "+(i+1)+" at "+clock(p.elapsed)
      b.setAttribute("aria-label",b.title)
      b.style.left=100*(p.elapsed+p.y.length/(2*rate))/length+"%"
      b.onclick=()=>choose(i)
      $("bands").append(b)
    }
  }
  function highlight(source,clips,index){
    if(!source)return
    const ranges=clips.map(p=>({start:p.elapsed,end:p.elapsed+p.y.length/rate}))
    paint($("timeline"),source,ranges,index)
    for(const [i,b] of [...$("bands").children].entries())b.setAttribute("aria-pressed",String(index===i))
  }
  function cursor(source,t){
    if(source)$("needle").style.left=(100*t*rate/source.y.length)+"%"
  }
  function createEditor({stop,listen}){
    let source=null,ranges=[],chosen=0,preview=null
    function check(){
      if(!source)return true
      return SkyScan.check(ranges,source.y.length/rate)
    }
    function sync(){
      SkyRegion.preflight()
      $("insert").disabled=ranges.length>=3
      $("whole").hidden=source.y.length/rate>120
      $("revert").disabled=!source.windows.length
      $("validation").textContent=""
      try{
        check()
        paint($("wave"),source,ranges,chosen)
        return true
      }catch(e){
        paint($("wave"),source,[])
        $("validation").textContent=e.message
        return false
      }
    }
    function stopped(){
      if(preview)preview.textContent="Listen"
      preview=null
    }
    function render(focus=false){
      const rows=$("sections")
      rows.replaceChildren()
      for(const [j,p] of ranges.entries()){
        const row=make("div",""),name=make("strong","Pass "+(j+1))
        const start=make("input",""),len=make("input","")
        start.type="text";start.maxLength=5;start.autocomplete="off";start.value=clock(p.start)
        len.type="number";len.min="12";len.max="120";len.step="1";len.value=String(p.end-p.start)
        start.required=len.required=true
        const startLabel=make("label","Start (m:ss)"),lenLabel=make("label","Length (s)")
        start.setAttribute("aria-label","Start of pass "+(j+1)+" in minutes and seconds")
        len.setAttribute("aria-label","Length of pass "+(j+1)+" in seconds")
        startLabel.append(start);lenLabel.append(len)
        const play=make("button","Listen"),del=make("button","Remove")
        play.type=del.type="button";del.className="plain"
        play.setAttribute("aria-label","Preview pass "+(j+1))
        del.setAttribute("aria-label","Remove pass "+(j+1))
        play.onclick=()=>{
          if(preview===play){stop();return}
          stop();chosen=j
          if(!sync())return
          preview=play;play.textContent="Stop"
          listen(source.y.subarray(p.start*rate,p.end*rate),stopped)
        }
        del.onclick=()=>{
          stop();ranges.splice(j,1);chosen=Math.max(0,Math.min(j,ranges.length-1));render(true)
        }
        start.onfocus=len.onfocus=()=>{chosen=j;sync()}
        start.oninput=len.oninput=()=>{
          stop()
          p.start=seconds(start.value.trim())
          p.end=p.start+len.valueAsNumber
          sync()
        }
        start.onchange=()=>{if(Number.isFinite(p.start))start.value=clock(p.start)}
        row.className="cut";row.append(name,startLabel,lenLabel,play,del)
        rows.append(row)
      }
      sync()
      if(focus)(rows.children[chosen]?.querySelector("input")||$("insert")).focus()
    }
    function restore(){
      stop();chosen=0
      ranges=source.windows.map(({start,end})=>({start,end}))
      render()
    }
    function open(recording){
      source=recording
      const t=recording.y.length/rate
      $("editor").hidden=false
      $("length").textContent=clock(t)+" · "+recording.windows.length+" suggested"
      $("wave-end").textContent=clock(t);$("wave-mid").textContent=clock(t/2)
      $("editor-info").textContent=recording.windows.length?
        "Listen and verify each pass. Type a start time or select a point on the waveform to move the active window.":
        "No clear falling tone was found. Mark a pass manually only if you can hear one."
      restore()
    }
    function clear(){
      stopped()
      source=null;ranges=[];chosen=0
      $("sections").replaceChildren();$("editor").hidden=true;$("validation").textContent=""
      for(const id of ["length","wave-mid","wave-end","editor-info"])$(id).textContent=""
      $("wave").width=$("wave").width
    }
    function mark(){
      stop()
      if(!source||ranges.length>=3||ranges.length&&!sync())return
      let left=0
      const n=Math.floor(source.y.length/rate)
      for(let i=0;i<=ranges.length;i++){
        const right=ranges[i]?.start??n
        if(right>=left+12){
          ranges.splice(i,0,SkyScan.manual([],right-left))
          ranges[i].start+=left;ranges[i].end+=left
          chosen=i;render(true);return
        }
        left=ranges[i]?.end
      }
      $("validation").textContent="Leave at least 12 seconds for a new pass."
    }
    $("insert").onclick=mark
    $("revert").onclick=restore
    $("whole").onclick=()=>{
      stop();chosen=0;ranges=[{start:0,end:Math.floor(source.y.length/rate)}];render()
    }
    $("wave").onclick=e=>{
      if(!source)return
      stop()
      if(!ranges.length)mark()
      if(!sync())return
      const {left,width}=$("wave").getBoundingClientRect()
      const t=Math.round((e.clientX-left)/Math.max(width,1)*source.y.length/rate)
      const inside=ranges.findIndex(r=>r.start<=t&&r.end>=t)
      if(inside>=0){chosen=inside;sync();return}
      const p=ranges[chosen],span=p.end-p.start
      const start=ranges[chosen-1]?.end||0
      const end=ranges[chosen+1]?.start??Math.floor(source.y.length/rate)
      p.start=Math.max(start,Math.min(end-span,Math.round(t-span/2)));p.end=p.start+span
      render()
    }
    return {open,clear,stopped,timing(){
      try{check()}catch{return null}
      return source&&ranges.length?{start:ranges[0].start,end:ranges.at(-1).end,exact:true}:null
    },read(utc){
      check()
      return SkyScan.cut(source.y,ranges,utc)
    }}
  }
  return {clock,seconds,display,highlight,cursor,createEditor}
})()
