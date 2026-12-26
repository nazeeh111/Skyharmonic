/* Optional public airport shortcut. No device position, remembered search
   or network. Show the entered values so the user can verify their region. */
const SkyRegion=(()=>{
  "use strict"
  const airports=/* airport table */[]
  const $=id=>document.getElementById(id)
  const normalize=s=>s.normalize("NFD").replace(/[\u0300-\u036f]/g,"").toUpperCase()
  const title=a=>a[0]+" · "+a[2]+" ("+a[4]+")"
  const terms=airports.map(a=>normalize(a.slice(0,5).join(" ")))
  function search(){
    const q=normalize($("airport").value.trim())
    const results=$("airport-choices")
    results.replaceChildren()
    if(q.length<2)return
    const matches=airports.filter((a,i)=>Math.abs(a[6])<=80&&terms[i].includes(q))
    matches.sort((a,b)=>score(b)-score(a))
    function score(a){return 4*Number(a[0]===q||a[1]===q)+2*Number(normalize(a[3]||"").startsWith(q))+Number(a[7])}
    if(!matches.length){
      results.textContent="No local match. Enter the declared centre below."
      return
    }
    for(const a of matches.slice(0,6)){
      const b=document.createElement("button")
      b.textContent=title(a);b.type="button"
      b.onclick=()=>{
        $("latitude").value=String(a[6]);$("longitude").value=String(a[5])
        $("latitude").dispatchEvent(new window.Event("input",{bubbles:true}))
        $("airport").value="";results.replaceChildren()
        $("airport-help").open=false
        $("height").focus()
      }
      results.append(b)
    }
  }
  let revision=0,bounds=null,timing=()=>null
  function preflight(){
    const label=$("preflight")
    const utc=Date.parse($("utc").value+"Z")/1000,window=timing()
    const ready=!!bounds&&Number.isFinite(utc)&&!!window
    label.hidden=!ready
    label.className="";label.textContent=""
    if(!ready)return
    const left=utc+window.start-110,right=utc+window.end+30
    if(bounds.lo>left||bounds.hi<right){
      label.className="bad"
      label.textContent="The archive misses part of this search. Check the UTC date. Include "+
        stamp(left)+" to "+stamp(right)+" UTC"+(window.exact?".":" or later.")
    }else label.textContent=window.exact?
      "The archive spans the selected times. Flight coverage may still have gaps.":
      "The start fits this archive. Each clip’s full duration will be checked during comparison."
  }
  function reset(){
    revision++;bounds=null;preflight()
    $("airport-help").open=false;$("airport").value="";$("airport-choices").replaceChildren()
    $("archive-note").className=""
    $("archive-note").textContent="Choose the .sky file covering the recording"
  }
  function stamp(t){return new Date(t*1000).toISOString().slice(0,19).replace("T"," ")}
  async function inspect(){
    const id=++revision,file=$("archive").files[0],label=$("archive-note")
    bounds=null;preflight()
    label.className=""
    label.textContent=file?"Reading the local index…":"Choose the .sky file covering the recording"
    if(!file)return
    try{
      const {summary}=await SkyLibrary.open(file)
      if(revision!==id)return
      bounds={lo:summary.t0,hi:summary.t1};preflight()
      const a=stamp(summary.t0),b=stamp(summary.t1)
      const end=a.slice(0,10)===b.slice(0,10)?b.slice(11):b
      label.textContent=summary.source.provider.slice(0,56)+" · "+a+" – "+end+" UTC"
    }catch{
      if(revision!==id)return
      label.textContent="The index could not be opened. Select a complete .sky file."
      label.className="bad"
    }
  }
  $("airport").oninput=search
  $("archive").onchange=inspect
  return {reset,preflight,setTiming(fn){timing=fn}}
})()
