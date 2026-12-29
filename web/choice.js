/* Audit a complete simulated day. Uses anonymous counts from
   tools/check_choice.py, and never asks for a flight or a location. */
const SkyChoice=(()=>{
  "use strict"
  const $=id=>document.getElementById(id),write=(id,s)=>{$(id).textContent=s}
  const names={next:"Next pass",geometry:"Geometry",uncertainty:"Uncertainty",reach:"Reach",distance:"Distance",
    separate:"Separation",defer:"Defer",all:"All passes"}
  const explanations={
    next:"Reserve the first three eligible flights.",
    geometry:"Prefer crossings at different angles and flights near the middle of the square.",
    uncertainty:"Look for a flight whose predicted arrival time and range vary most across the remaining possibilities.",
    reach:"Prefer a pass likely to be audible before its inspection ends.",
    distance:"Like Reach, with a bonus if two possible listeners more than 500 m apart could both hear it.",
    separate:"Like Distance, with the bonus only when the predicted pitch shapes are difficult to confuse.",
    defer:"Use the Separation score but leave a slot open for a stronger flight already in sight.",
    all:"Inspect every eligible pass. This comparison can exceed three inspections."
  }
  const row=(id,value)=>'<div class="choice-stat"><strong>'+value+'</strong><span>'+id+'</span></div>'
  const options=Object.entries(names).map(([k,v])=>'<option value="'+k+'">'+v+'</option>').join("")
  function html(){
    return `<section id="study-choice" hidden>
      <h2>Could a better choice of flights help?</h2>
      <p>Choose up to three passes in 45 minutes. A discarded pass still costs a slot. See what each rule managed, then compare with an ideal observer who could try every combination afterwards.</p>
      <div class="choice-filters">
        <label>Rule<select id="choice-policy">${options}</select></label>
        <label>Feed delay<select id="choice-delay"><option value="0">0 s</option><option value="6" selected>6 s</option><option value="30">30 s</option></select></label>
        <label>Path used for scoring<select id="choice-model"><option value="forecast">Initial forecast</option><option value="updated">Updated at completion</option></select></label>
      </div>
      <p id="choice-rule" class="meta"></p>
      <div id="choice-counts" aria-live="polite" aria-atomic="true"></div>
      <p id="choice-meaning"></p>
      <div class="choice-caption"><h3>One day in 32 windows</h3><label>Window<select id="choice-window"></select></label></div>
      <div class="choice-legend"><span class="none">No usable passes</span><span class="refuse">No combination answered</span><span class="open">Answer possible</span><span class="near">Within 1 km possible</span></div>
      <div id="choice-day" role="group" aria-label="Hindsight results. Choose a 45 minute interval, or move with the arrow keys."></div>
      <div id="choice-detail" aria-live="polite" aria-atomic="true">
        <p id="choice-inspected"></p><p id="choice-ceiling"></p>
      </div>
      <p class="meta">Archived traffic near SFO on 15 December 2026 UTC. Four virtual listening sites with simulated sound measurements. The cells describe hindsight with at most three passes. They cannot be used to choose a flight in real time.</p>
      <details><summary>Compare the rules at this delay</summary>
        <p>Wait and processor time are medians across all 32 windows. Wait ends at the third completed inspection, or at 45 minutes if fewer are chosen. All passes always waits 45 minutes. The update reuses the original choices and adds its own processing time.</p>
        <div class="tablebox" tabindex="0" role="region" aria-label="All eight rules"><table>
          <caption>Held to three inspections except for All passes</caption>
          <thead><tr><th scope="col">Rule</th><th scope="col">Inspections</th><th scope="col">Usable</th><th scope="col">Answers</th><th scope="col">Within 1 km</th><th scope="col">Outside region</th><th scope="col">Wait (min)</th><th scope="col">CPU (ms)</th></tr></thead>
          <tbody id="choice-rows"></tbody></table></div>
        <p id="choice-controls"></p><p id="choice-matched"></p>
      </details>
      <p class="study-links"><a href="Skyharmonic-Match.html#twins">See how a change of direction can break a tie</a>
      <a target="_blank" rel="noreferrer" href="https://github.com/nazeeh111/Skyharmonic/blob/main/docs/choice-check.md">Read the design and results</a></p>
    </section>`
  }
  function attach(data){
    const $policy=$("choice-policy"),$delay=$("choice-delay"),$model=$("choice-model"),$window=$("choice-window")
    const day=$("choice-day")
    let i=0,windows=[]
    $delay.value="6";$policy.value="separate";$model.value="forecast"
    const when=j=>{
      const minutes=j*45
      return String(Math.floor(minutes/60)).padStart(2,"0")+":"+String(minutes%60).padStart(2,"0")
    }
    const interval=j=>when(j)+"–"+when(j+1)+" UTC"
    function label(b){
      return b.km?["near","Answer within 1 km possible"]:b.answers?["open","Answer possible beyond 1 km"]:
        b.usable?["refuse","No combination answered"]:["none","No usable passes"]
    }
    function focusWindow(j,focus=false){
      i=j;$window.value=String(i)
      for(const [k,b] of Array.from(day.children).entries()){
        b.setAttribute("aria-pressed",String(k===i))
        b.tabIndex=k===i?0:-1
      }
      const p=$policy.value,g=$model.value,r=windows[i],q=r.policies[p],a=q[g],b=r[g]
      const answer=a.reason==="accepted"?"Answered "+Math.round(a.error_m).toLocaleString("en-US")+" m from the virtual site with a "+
        a.clock_error_s.toFixed(1)+" s clock error. The estimated region "+(a.covered?"includes":"excludes")+" the site.":
        "No answer ("+a.reason+")."
      write("choice-inspected",interval(i)+" · "+r.site+" · "+names[p]+" inspected "+q.inspections+" of "+q.eligible+
        " eligible passes and used "+a.used+". Waited "+(q.wait_s/60).toFixed(1)+" minutes. "+answer)
      write("choice-ceiling",b.usable?("With hindsight, "+b.tested+" combinations of up to three passes gave "+b.answers+
        " answers. "+b.km+" were within 1 km, including "+b.near+" within 250 m."):"Even with hindsight, no usable pass was available.")
      if(focus)day.children[i].focus()
    }
    for(let j=0;j<32;j++){
      const opt=document.createElement("option")
      opt.value=String(j);opt.textContent=when(j)+" UTC";$window.append(opt)
      const button=document.createElement("button")
      button.type="button";button.textContent=String(j+1)
      button.onclick=()=>focusWindow(j)
      button.onkeydown=e=>{
        const next={ArrowRight:Math.min(31,j+1),ArrowLeft:Math.max(0,j-1),Home:0,End:31}
        if(!Object.hasOwn(next,e.key))return
        e.preventDefault();focusWindow(next[e.key],true)
      }
      day.append(button)
    }
    $window.onchange=()=>focusWindow(Number($window.value))
    function refresh(){
      const p=$policy.value,g=$model.value,d=$delay.value,pack=data.total[d][g],q=pack.policies[p],b=pack.bound
      write("choice-rule",explanations[p]+(g==="updated"?" Score again using reports received by each inspection’s end. Keep every reservation fixed.":""))
      $("choice-counts").innerHTML=row("Answers out of 32",q.answers)+row("Within 1 km",q.km)+
        row("Possible with hindsight",b.possible)+row("Within 1 km possible",b.km)
      write("choice-meaning",b.none+" windows had no usable pass. Even after trying "+b.tested+
        " combinations, "+(b.n-b.none-b.possible)+" more gave no answer."+(p==="all"?
        " All passes can exceed the three-pass limit.":(" The rule inspected "+q.inspected+" passes, including "+(q.inspected-q.usable)+" discards.")))
      windows=data.windows.filter(r=>String(r.delay)===d)
      for(const [j,r] of windows.entries()){
        const [k,name]=label(r[g]),b=day.children[j]
        b.className=k;b.title=interval(j)+" · "+name
        b.setAttribute("aria-label","Window "+(j+1)+", "+b.title)
      }
      $("choice-rows").innerHTML=Object.entries(names).map(([key,name])=>{
        const a=pack.policies[key]
        const cells=[a.inspected,a.usable,a.answers,a.km,a.excluded,a.wait_min.toFixed(1),a.cpu_ms.toFixed(1)]
        return '<tr'+(key===p?' class="current"':'')+'><th scope="row">'+name+'</th>'+cells.map(v=>'<td>'+v+'</td>').join("")+'</tr>'
      }).join("")
      const corrupted=data.controls[g][p],match=data.matched[g].all
      write("choice-controls","At 6 s of delay, "+names[p]+" gave "+corrupted.swap+" answers on swapped measurements, "+
        corrupted.wrong+" two hours late and "+corrupted.missing+" with a missing association. Each control contains all 32 windows. "+
        "Outside region counts answered cases where the estimated region excluded the virtual site.")
      write("choice-matched","At 6 s of delay the common answer count across all eight rules was "+match.max_k+
        " of 32. "+(match.max_k?"See the full comparison for areas at matched coverage.":"There is no accepted comparison at a positive rate.")+
        " Forcing the ranking would allow "+match.ranked_only.max_k+" per rule, including abstentions.")
      focusWindow(i)
    }
    for(const el of [$delay,$policy,$model])el.onchange=refresh
    refresh()
  }
  const outcomes={usable:"A usable pass",answers:"An accepted answer",km:"Within 1 km",near:"Within 250 m"}
  function allocationHTML(){
    return `<section id="study-allocation" hidden>
      <div class="switcher"><h2>Was it the site or the time?</h2>
       <label>Count windows with<select id="assign-measure">${Object.entries(outcomes).map(([k,v])=>'<option value="'+k+'">'+v+'</option>').join("")}</select></label>
      </div>
      <p>Try all four virtual recorders at the same time of day. Each gets the same traffic, the same clock error and the same six-second feed delay. A window counts if any combination of up to three usable passes could meet the selected condition.</p>
      <div id="assign-count" aria-live="polite" aria-atomic="true"></div>
      <p class="experiment-note" id="assign-summary"></p>
      <div class="choice-caption"><h3>Change which site gets each window</h3>
       <button type="button" id="assign-reset">Reset schedule</button>
      </div>
      <p id="assign-help" class="meta">Each site gets eight windows. Choose two windows to swap their sites. Use the arrow keys to move across the day. A check mark means the selected outcome is possible.</p>
      <div id="assign-day" role="group" aria-label="Change the site assignment" aria-describedby="assign-help"></div>
      <p id="assign-feedback" role="status" aria-atomic="true"></p>
      <div class="switcher">
       <label>Inspect window<select id="inspect-window"></select></label>
       <span id="assign-options" class="meta"></span>
      </div>
      <h3>All balanced schedules</h3>
      <div id="assign-plot" role="img" aria-label="Count of possible assignments by result"></div>
      <p id="assign-meaning"></p>
      <details><summary>Exact counts and assumptions</summary>
       <p>One virtual site per 45-minute window, eight windows per site. We counted every such assignment with integer arithmetic. Each assignment gets equal weight only for this sensitivity check. It does not estimate the odds of a result at a real site.</p>
       <div class="tablebox" tabindex="0" role="region" aria-label="Exact assignment counts">
        <table><caption id="assign-caption"></caption><thead><tr><th scope="col">Successful windows</th><th scope="col">Schedules</th><th scope="col">Share</th></tr></thead><tbody id="assign-values"></tbody></table>
       </div>
       <p id="assign-breakdown"></p>
      </details>
      <p class="study-links"><a target="_blank" rel="noreferrer" href="https://github.com/nazeeh111/Skyharmonic/blob/main/docs/allocation-check.md">Read the matched comparison</a></p>
    </section>`
  }
  function attachAllocation(data){
    if(!data)return
    const day=$("assign-day"),measure=$("assign-measure"),inspect=$("inspect-window")
    const initial=Array.from({length:32},(_,i)=>i%4)
    let current=initial.slice(),pick=null,cursor=0
    const stamp=i=>String(Math.floor(i*45/60)).padStart(2,"0")+":"+String(i*45%60).padStart(2,"0")+" UTC"
    const name=s=>"S"+(s+1)
    const read=()=>data.histograms[measure.value]
    const integers=v=>BigInt(v).toLocaleString("en-US")
    function focus(j,move){
      cursor=j;inspect.value=String(j)
      const possibilities=Array.from(read().windows[j]).flatMap((v,k)=>v==="1"?[name(k)]:[])
      write("assign-options","At "+stamp(j)+" the outcome is possible at "+(possibilities.join(", ")||"no site")+".")
      for(const [i,b] of Array.from(day.children).entries())b.tabIndex=j===i?0:-1
      if(move)day.children[j].focus()
    }
    function refresh(){
      const v=read()
      let success=0
      for(const [i,b] of Array.from(day.children).entries()){
        const k=current[i],yes=v.windows[i][k]==="1"
        if(yes)success++
        b.setAttribute("aria-pressed",String(pick===i))
        b.className=yes?"ok":""
        b.setAttribute("aria-label","Window "+(i+1)+", "+stamp(i)+", "+name(k)+", "+(yes?"possible":"unavailable"))
        b.innerHTML="<span>"+stamp(i).slice(0,5)+"</span><strong>"+name(k)+(yes?" ✓":" –")+"</strong>"
      }
      $("assign-count").innerHTML=row("Your schedule",success)+row("Original schedule",v.observed)+row("Smallest count",v.low)+row("Largest count",v.high)
      write("assign-summary",v.mixed+" of 32 windows changed outcome with the site. In "+v.never+" windows no site met the condition. In "+v.always+" all four did.")
      const counts=v.counts.slice(v.low,v.high+1).map(x=>BigInt(x))
      const peak=counts.reduce((a,b)=>b>a?b:a,1n)
      const share=n=>n===0n?"0%":n*10000n<BigInt(v.n)?"<0.01%":(Number((10000n*n+BigInt(v.n)/2n)/BigInt(v.n))/100).toFixed(2)+"%"
      $("assign-plot").innerHTML=counts.map((n,j)=>{
        const k=j+v.low,bar=Number(n*10000n/peak)/100
        return '<div class="'+(k===success?"chosen":"")+'"><span><i style="height:'+bar+'%"></i></span><strong>'+k+'</strong></div>'
      }).join("")
      const title="Your schedule has "+success+" successful windows. Across all assignments the median is "+v.median+" and the mean is "+v.mean+"."
      $("assign-plot").setAttribute("aria-label",title+" Each bar counts schedules with the indicated number of successes, from "+v.low+" through "+v.high+".")
      write("assign-meaning",title+" The highlighted bar represents "+integers(v.counts[success])+" schedules with that count.")
      write("assign-caption","All "+integers(v.n)+" balanced schedules")
      $("assign-values").innerHTML=counts.map((n,j)=>'<tr><th scope="row">'+(j+v.low)+'</th><td>'+integers(n)+'</td><td>'+share(n).replace("<","&lt;")+'</td></tr>').join("")
      write("assign-breakdown","Using the same site for the full day, "+v.sites.map((x,k)=>name(k)+" would have "+x).join(", ")+" successful windows. Those four schedules are outside the balanced comparison.")
      focus(cursor,false)
    }
    function select(i){
      cursor=i
      if(pick==null){
        pick=i
        write("assign-feedback","Selected "+stamp(i)+" ("+name(current[i])+"). Choose another window or select this one again to cancel.")
      }else{
        const other=pick
        pick=null
        const prior=current[i]
        current[i]=current[other];current[other]=prior
        write("assign-feedback",other===i?"Selection cleared.":current[i]===current[other]?
          "Both windows used the same site. No change.":"Swapped "+stamp(other)+" and "+stamp(i)+". Every site still has eight windows.")
      }
      refresh()
    }
    for(let i=0;i<32;i++){
      const option=document.createElement("option")
      option.value=String(i);option.textContent=stamp(i)
      inspect.append(option)
      const b=document.createElement("button");b.type="button"
      b.onclick=()=>select(i)
      b.onfocus=()=>focus(i,false)
      b.onkeydown=e=>{
        const keys={ArrowLeft:Math.max(i-1,0),ArrowRight:Math.min(31,i+1),Home:0,End:31}
        if(!Object.hasOwn(keys,e.key))return
        e.preventDefault();focus(keys[e.key],true)
      }
      day.append(b)
    }
    inspect.onchange=()=>focus(Number(inspect.value),false)
    measure.onchange=()=>{pick=null;write("assign-feedback","");refresh()}
    $("assign-reset").onclick=()=>{pick=null;cursor=0;current=initial.slice();write("assign-feedback","Original schedule restored.");refresh()}
    measure.value="answers";refresh()
  }
  return {html,attach,allocationHTML,attachAllocation}
})()
