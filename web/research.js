/* Public numerical recounts only. No panel issues a network request. */
const SkyResearch=(()=>{
  "use strict"
  const $=id=>document.getElementById(id)
  const write=(id,t)=>{$(id).textContent=t}
  const fmt=n=>n.toLocaleString("en-US")
  const percent=n=>(100*n).toFixed(1)+"%"
  const labels={bench:"Benchmarks",exchange:"Swap sounds",pitch:"Pitch limits",learn:"Missing flights",spectrum:"Spectrum",finite:"Simulated sites",cases:"Proof checks",choice:"Pass selection",allocation:"Site & time"}
  const routes={bench:"bench-size",exchange:"exchange-cohort",pitch:"pitch-budget",learn:"learn-day",spectrum:"spectrum-method",finite:"finite-setting",cases:"proof-set",choice:"choice-policy",allocation:"assign-measure"}
  const methods={support:"Track support",ridge:"Original pitch",phase:"Reassigned pitch",shape:"Pitch features",
    full:"All features",positive:"No omission training"}
  function choices(selected){
    return [25,50,100,200,500].map(b=>'<option value="'+b+'"'+(b===selected?" selected":"")+'>±'+(b/100)+'%</option>').join("")
  }
  const spectralNames={ridge:"Pitch line",forward:"Direct alignment",direction:"Directional alignment",combined:"Pitch + direction",
    upper:"Upper octave",highband:"Pitch + upper octave",positive:"Pitch + direction without removals"}
  function spectrumHtml(data){
    if(!data)return ""
    return `<section id="study-spectrum" hidden>
      <h2>Can the rest of the spectrum help?</h2>
      <p>Compare the changing pattern of frequencies in two moments of a recording. Does the pattern line up better when shifted in the direction the flight predicts, or when shifted the other way?</p>
      <div class="switcher">
        <label>Compare with the pitch line<select id="spectrum-method">${Object.entries(spectralNames).filter(([id])=>id!=="ridge").map(([id,name])=>'<option value="'+id+'">'+name+'</option>').join("")}</select></label>
        <label>Test group<select id="spectrum-group"><option value="total">All days</option><option value="below">Pitch below 550 Hz</option>${Object.keys(data.days).map(id=>'<option>'+id+'</option>').join("")}</select></label>
      </div>
      <p class="experiment-note" id="spectrum-summary" role="status"></p>
      <div class="spectrum-key" aria-hidden="true"><span>Joint hits lost</span><span>Joint hits gained</span></div>
      <div id="spectrum-days" role="group" aria-label="Choose a held-out day to see gains and losses against the original pitch line"></div>
      <p class="meta">One row per recording day. A joint hit means the right flight and a start within two seconds of the artificial reference. Each recording appears 512 times. The chart uses counts across each entire day.</p>
      <p id="spectrum-decision"></p>
      <details><summary>How the seven methods compare</summary>
        <div class="tablebox" tabindex="0" role="region" aria-label="Seven spectrum models"><table>
          <caption id="spectrum-caption"></caption>
          <thead><tr><th scope="col">Method</th><th scope="col">Flight</th><th scope="col">Joint</th><th scope="col">Joint reversed</th><th scope="col">Answers</th><th scope="col">Wrong</th><th scope="col">After removal</th></tr></thead>
          <tbody id="spectrum-rows"></tbody>
        </table></div>
        <p id="spectrum-controls"></p>
        <p>Direct alignment follows the predicted shift. Directional alignment subtracts the score for the opposite shift. Reversal changes the order of the motion predictions. The upper octave starts at 650 Hz. Every method still uses the times chosen by the pitch tracker.</p>
        <p>Training excludes the held-out day and its paths. Some alternative paths in the test may be familiar. The primary test added the directional comparison to pitch. It made no change to which contests were joint hits. These research models leave the main map unchanged.</p>
      </details>
      <p class="study-links"><a target="_blank" rel="noreferrer" href="https://github.com/nazeeh111/Skyharmonic/blob/main/docs/spectrum-check.md">Read the full comparison</a></p>
    </section>`
  }
  function attachSpectrum(data){
    if(!data)return
    const group=$("spectrum-group"),method=$("spectrum-method"),chart=$("spectrum-days")
    method.value="direction";group.value="total"
    const ids=Object.keys(data.days)
    for(const key of ids){
      const b=document.createElement("button")
      b.type="button";b.onclick=()=>{group.value=group.value===key?"total":key;refresh()}
      chart.append(b)
    }
    function refresh(){
      const key=group.value,m=method.value,d=data.days[key]||data[key]
      const current=d.methods[m],ref=d.methods.ridge
      const pairs=ids.map(k=>data.days[k].methods[m])
      const max=Math.max(1,...pairs.map(v=>Math.max(v.gained,v.lost)))
      write("spectrum-summary",d.n+" recordings · "+fmt(d.queries)+" contests. "+spectralNames[m]+" produced "+
        fmt(current.joint)+" joint hits, compared with "+fmt(ref.joint)+" from the pitch line. "+
        fmt(current.gained)+" gained and "+fmt(current.lost)+" lost.")
      for(const [i,b] of Array.from(chart.children).entries()){
        const tag=ids[i],v=pairs[i]
        b.setAttribute("aria-pressed",String(tag===key))
        b.setAttribute("aria-label",tag+", "+v.lost+" joint hits lost, "+v.gained+" gained")
        const bar=n=>'<span><i style="width:'+(n/max*100)+'%"></i></span>'
        b.innerHTML='<strong>'+tag+'</strong><span>−'+fmt(v.lost)+'</span>'+bar(v.lost)+bar(v.gained)+'<span>+'+fmt(v.gained)+'</span>'
      }
      write("spectrum-decision","Across these contests "+spectralNames[m]+" improved the joint count on "+
        current.improved+" recordings and reduced it on "+current.worsened+". When allowed to decline, it answered "+
        fmt(current.answer)+" times and made "+fmt(current.answer-current.correct)+" mistakes.")
      write("spectrum-caption",fmt(d.queries)+" contests per condition · "+(key==="total"?"All days":key==="below"?"Pitch always below 550 Hz":key))
      $("spectrum-rows").innerHTML=Object.entries(spectralNames).map(([id,name])=>{
        const t=d.methods[id]
        const cells=[t.first,t.joint,t.reversed_joint,t.answer,t.answer-t.correct,t.controls.omitted[0]]
        return '<tr><th scope="row">'+name+'</th>'+cells.map(v=>'<td>'+fmt(v)+'</td>').join("")+'</tr>'
      }).join("")
      write("spectrum-controls","Removing the correct flight still produced "+fmt(current.controls.omitted[0])+
        " answers from "+spectralNames[m]+". Swapping recordings gave "+fmt(current.controls.swapped[0])+
        " and a two-hour error gave "+fmt(current.controls.late[0])+".")
    }
    group.onchange=method.onchange=refresh
    refresh()
  }
  const inputs={first:"First pass",both:"Two passes",drift:"Pitch drift",omitted:"Missing track",swapped:"Sound swapped",late:"Wrong time"}
  const outcomes={open:"Unresolved",bounded:"One cover",apart:"Too far apart",empty:"No fit"}
  const testName=r=>inputs[r.key]+" · ±"+(r.budget/100).toFixed(2)+"%"
  const testKey=r=>r.key+"-"+r.budget
  function proofHTML(p){
    if(!p)return ""
    return `<section id="study-cases" hidden>
      <h2>Can a tiny region have no fit?</h2>
      <p>The first search stopped with ${p.original.open} of ${p.n} simulations unresolved. A separate calculation checked every case from the full 20 km square and the entire clock range. Of those open cases, ${p.was_open.empty} had no fit and ${p.was_open.bounded} had a fit with a small enough cover.</p>
      <div class="switcher">
       <label>Show<select id="proof-set"></select></label>
       <div class="proof-shortcuts"><button class="plain" id="proof-705">The 39 m circle</button><button class="plain" id="proof-111">A misleading swap</button></div>
      </div>
      <div id="proof-answer" aria-live="polite" aria-atomic="true">
       <p id="proof-condition" class="meta"></p>
       <h3 id="proof-title"></h3>
       <p id="proof-earlier"></p>
       <p id="proof-meaning"></p>
       <p id="proof-truth" hidden></p>
       <p id="proof-work" class="meta"></p>
      </div>
      <div class="line" id="proof-count"></div>
      <div id="proof-scenes" role="radiogroup" aria-label="Simulated case and result" aria-describedby="proof-help"></div>
      <p class="meta" id="proof-help">Choose a scene, or use the arrow keys to move. Each number identifies one simulation. A cover means one place and start could be within 250 m and two seconds of every fit. The centre of the cover may itself have no fit.</p>
      <details><summary>Did the cover contain the recorder?</summary>
       <p>Among 192 two-pass and pitch-drift comparisons with one planted origin, 14 had a small enough cover. They came from ten different scenes. The proposed centres were all within 167 m and 0.653 s of the virtual recorder. Seven of those 14 planted points still failed the pitch test at the exact generating paths and clock.</p>
       <p>Three swapped pairs passed the same test. They have no common truth. The simulated answers are separate from the main probability map and the unrun field trials.</p>
      </details>
      <details><summary>How the check works</summary>
       <p>Shift the clock by one second and move the receiver as far as the plane flies in one second, in the same direction. An ideal straight flight can have exactly the same Doppler history. We test those possibilities together.</p>
       <p>Two samples can disagree so much after correcting for motion that no engine tone within the limit could explain both. A region can be discarded only when every candidate path and speed for at least one pass fails. A separate program checks the inequalities and every split using integer arithmetic.</p>
       <p>Only the generated tests have these extra checks. The numbers measure the work in the saved argument. They do not measure confidence, runtime, or accuracy in the field.</p>
      </details>
      <p class="study-links"><a href="Skyharmonic-Match.html#moments">Hear two decisive moments</a><a href="Skyharmonic-Match.html#precision">Listen to the swap</a><a target="_blank" rel="noreferrer" href="https://github.com/nazeeh111/Skyharmonic/blob/main/docs/projection-check.md">Proofs and checks</a></p>
    </section>`
  }
  function attachCases(report){
    const p=report.projection
    if(!p)return
    const filter=$("proof-set"),grid=$("proof-scenes")
    const options=new Map([["all-open","Previously unresolved"]])
    for(const key of Object.keys(inputs)){
      for(const r of p.rows)if(r.key===key)options.set(testKey(r),testName(r))
    }
    filter.innerHTML=Array.from(options,([key,v])=>'<option value="'+key+'">'+v+'</option>').join("")
    const current=(a,b)=>a.seed===b.seed&&testKey(a)===testKey(b)
    let selected,buttons=[]
    function explain(r,move=false){
      selected=r
      for(const [a,b] of buttons){
        const which=current(r,a)
        b.tabIndex=which?0:-1
        b.setAttribute("aria-checked",String(which))
        if(which&&move)b.focus()
      }
      const prior=report.radius.unresolved_dm.find(a=>a.seed===r.seed&&a.condition===r.key&&a.budget===r.budget)
      write("proof-condition","Simulation "+r.seed+" · "+testName(r))
      const title={empty:"No compatible fit",bounded:"One answer could cover every fit",apart:"The fits are too far apart",open:"Still unresolved"}
      $("proof-answer").dataset.result=r.state
      write("proof-title",title[r.state])
      let earlier="The original search reached the same conclusion."
      if(prior){
        earlier=prior.found?"The original search found "+fmt(prior.found)+" fits. Its best possible radius lay between "+
          (prior.lower/10).toFixed(1)+" and "+(prior.upper/10).toFixed(1)+" m, either side of the target.":
          "A radius of "+fmt(prior.upper/10)+" m covered every remaining square. The first search had yet to confirm any fit inside."
      }
      write("proof-earlier",earlier)
      const reason={
        projection:"A single pass rules this out. Even relaxing where and when the recording was made, no offered flight can reproduce all its pitch measurements.",
        joint:"No place and start in the full search window can satisfy every pass. Testing all remaining regions removed the last possibilities.",
        cover:"At least one fit exists. All remaining possibilities lie within 250 m and two seconds of the same estimate.",
        timing:"The supplied tracks ended too early, even allowing for sound travel and the clock error. No pitch evidence was needed.",
        separation:"Two tested explanations disagree by over 500 m or four seconds. At least one would be missed by any single estimate.",
        open:"The checker has no complete argument for this case."
      }
      const truth=report.covers?.find(v=>current(v,r))
      $("proof-truth").hidden=!truth?.common
      write("proof-truth",truth?.common?"After checking the key, this centre was within "+truth.metres+" m and "+(truth.milliseconds/1000).toFixed(3)+
        " s of the virtual recorder. The exact planted point "+(truth.planted_fit?"passed":"failed")+" the pitch test on its generating paths.":"")
      const caution=r.key==="swapped"&&r.state==="bounded"?" The two sounds came from different virtual recorders. This precise result is misleading.":""
      write("proof-meaning",reason[r.method||"open"]+caution)
      const detail=[]
      if(r.planes)detail.push(fmt(r.planes)+" projection nodes")
      if(r.volume)detail.push(fmt(r.volume)+" space and time "+(r.volume===1?"node":"nodes"))
      if(r.contrasts)detail.push(fmt(r.contrasts)+" pitch comparisons")
      if(r.frames)detail.push(fmt(r.frames)+" arrivals checked")
      if(r.method==="timing")detail.push("Timing only")
      write("proof-work",detail.join(" · "))
    }
    function display(group,seed,key){
      filter.value=group
      const unresolved=group==="all-open"
      const cases=p.rows.filter(r=>unresolved?r.original==="open":testKey(r)===group)
      const count=Object.keys(outcomes).map(k=>[outcomes[k],cases.filter(r=>r.state===k).length])
      write("proof-count",cases.length+" cases · "+count.filter(a=>a[1]).map(a=>a[0]+" "+a[1]).join(" · "))
      grid.replaceChildren()
      buttons=cases.map(a=>{
        const b=document.createElement("button")
        b.type="button";b.setAttribute("role","radio");b.dataset.result=a.state
        b.setAttribute("aria-label","Case "+a.seed+" · "+testName(a)+" · "+outcomes[a.state])
        b.innerHTML="<strong>"+a.seed+"</strong>"+(unresolved?"<small>"+testName(a)+"</small>":"")+"<span>"+outcomes[a.state]+"</span>"
        grid.append(b)
        b.onclick=()=>explain(a)
        b.onkeydown=e=>{
          const i=cases.indexOf(a)
          const dir=({ArrowLeft:-1,ArrowUp:-1,ArrowRight:1,ArrowDown:1})[e.key]
          if(typeof dir!=="number"&&e.key!=="Home"&&e.key!=="End")return
          e.preventDefault()
          const to=e.key==="Home"?0:e.key==="End"?cases.length-1:(i+dir+cases.length)%cases.length
          explain(cases[to],true)
        }
        return [a,b]
      })
      explain(cases.find(a=>a.seed===seed&&(!key||a.key===key))||cases[0])
    }
    filter.onchange=()=>display(filter.value,selected?.seed)
    $("proof-705").onclick=()=>display("all-open",705,"both")
    $("proof-111").onclick=()=>display("swapped-200",111)
    display("all-open",705,"both")
  }
  function html(report){
    if(!report.allowance||!report.learning||!report.limits)return ""
    return `<section class="group" id="new-study">
      <div class="new-tabs" role="group" aria-label="Study comparison">
       ${Object.entries(labels).filter(([id])=>(id!=="bench"||report.tournament)&&(id!=="exchange"||report.specificity)&&(id!=="choice"||report.choice)&&(id!=="spectrum"||report.spectrum)&&(id!=="allocation"||report.allocation)&&(id!=="cases"||report.projection)).map(([id,name])=>'<button id="show-'+id+'" aria-controls="study-'+id+'">'+name+'</button>').join("")}
      </div>
      ${SkyBench.html(report)}
      ${SkyBench.exchange(report)}
      <section id="study-pitch">
       <div class="switcher"><h2>Can two starts sound the same?</h2>
        <label>Pitch allowance<select id="pitch-budget">${choices(100)}</select></label>
       </div>
       <p>Use 40 published flyovers at their supplied references. Look for a second start at least five seconds from the nominal one, within the same ±30 s clock search. A larger allowance lets a less steady engine or a noisier measurement fit.</p>
       <div class="pitch-legend" aria-hidden="true"><span>Fits</span><span>Outside limit</span><span>Missing</span></div>
       <div id="pitch-strips" role="img" aria-label="Compatible recordings at this pitch allowance"></div>
       <p id="pitch-conclusion" class="experiment-note" role="status"></p>
       <div class="switcher">
        <label>Length of constructed curve<select id="pitch-length"><option value="8">8 s</option><option value="16">16 s</option><option selected value="24">24 s</option></select></label>
        <label>Inspect a recording<select id="pitch-id"></select></label>
       </div>
       <p id="pitch-detail" aria-live="polite"></p>
       <p class="meta">One square per recording. The constructed curve uses flight motion alone. The measured rows use the same detected frequencies from the 24 s clip, including their gaps. These are two different inputs. A missing comparison supplies no evidence for either answer.</p>
       <details><summary>What if we use this limit to pick a flight?</summary>
        <p id="pitch-decision"></p>
        <p id="pitch-controls" class="experiment-note"></p>
        <p id="pitch-transfer"></p>
        <p class="meta">Five candidate paths per contest. Each of 40 recordings appears 512 times, so the 20,480 comparisons overlap. A decision needs a clear signal, exactly one flight left and start times spanning at most four seconds. Its estimate is the midpoint. The clock error is artificial.</p>
       </details>
       <p class="study-links"><a href="Skyharmonic-Match.html#twins">Turn a flight and hear the difference</a>
        <a href="https://github.com/nazeeh111/Skyharmonic/blob/main/docs/allowance-check.md" target="_blank" rel="noreferrer">Read the method</a></p>
      </section>
      <section id="study-learn" hidden>
       <div class="switcher"><h2>Can the model tell when a flight is missing?</h2>
        <label>Test day<select id="learn-day"><option value="total">All six days</option>${Object.keys(report.learning.days).map(d=>'<option>'+d+'</option>').join("")}</select></label>
       </div>
       <p>Train on five days, then hold out a sixth. The model sees pitch, timing differences and changes in loudness. Each fit excludes both the signals and the paths of its test day. The test still includes some familiar rivals.</p>
       <p id="learn-overview" class="experiment-note" role="status"></p>
       <div class="tablebox" tabindex="0" role="region" aria-label="Day comparison"><table>
        <caption>Forced first choices, voluntary answers and missing-flight checks</caption>
        <thead><tr><th scope="col">Features</th><th scope="col">Flight first</th><th scope="col">Also within 2 s</th><th scope="col">Answers</th><th scope="col">Wrong</th><th scope="col">After removal</th><th scope="col">No-match loss ↓</th></tr></thead><tbody id="learn-rows"></tbody>
       </table></div>
       <p class="meta">A forced choice always selects a path. A voluntary answer also needs the signal screen and over half the total weight around one path and time. After removal counts answers when the true flight was missing. Each recording is used 512 times.</p>
       <p id="learn-prob"></p>
       <details><summary>Inspect controls and scoring</summary><p id="learn-control"></p>
        <p>No-match loss averages the squared error of the no-match probability, with equal weight on the nominal and missing-flight tests. Lower is better. A constant half probability scores 0.25. This class balance was chosen for the study.</p>
        <p>Pitch reassignment uses the local rate of phase change around each tracked tone. The separate conservative display setting requires isolated tones. None of these 40 recordings qualified for that setting. No learned weight changes the map.</p>
       </details>
       <p class="study-links"><a target="_blank" rel="noreferrer" href="https://github.com/nazeeh111/Skyharmonic/blob/main/docs/learning-check.md">See the training and all failures</a></p>
      </section>
      ${spectrumHtml(report.spectrum)}
      <section id="study-finite" hidden>
       <div class="switcher"><h2>When does a small map mislead?</h2>
        <label>Pitch allowance<select id="finite-setting">${choices(200)}</select></label>
       </div>
       <p>Compare 24 simulated scenes. First test each cell centre and every whole second. Then try nine positions per cell at those seconds. The hidden position is revealed only after both searches.</p>
       <div class="study-grid" id="finite-result" aria-live="polite"></div>
       <p id="finite-note" class="experiment-note"></p>
       <p id="finite-miss"></p>
       <div id="finite-finer">
        <h3>Look between cell centres</h3>
        <div class="finite-bars" role="img" aria-label="Centres and finer samples"><div></div><div></div><div></div></div>
        <p id="finite-fine" role="status"></p><p id="finite-outer"></p>
        <details><summary>What else could fit?</summary>
          <p>Divide each cell into nine smaller squares. A witness is a sampled point that fits every pass at the same second. All other locations in the cell get a conservative check. A surviving cell and second without a witness stays unresolved. It adds no probability to the map.</p>
          <p id="finite-controls"></p>
        </details>
       </div>
       <div id="finite-time">
        <h3>Include fractions of a second</h3>
        <p>Could one answer be within 250 m and two seconds of every fit? Divide the space and time window together, keeping every box the sound could still fit.</p>
        <div id="finite-outcomes"></div>
        <p id="finite-meaning" role="status"></p>
        <p id="finite-warning"></p>
        <details id="finite-disc" hidden>
          <summary>Would a tighter circle change the answer?</summary>
          <p id="disc-result"></p>
          <p id="disc-limit"></p>
          <div id="disc-rows" class="tablebox" tabindex="0" role="region" aria-label="Unresolved radius intervals"></div>
          <p class="study-links"><a href="Skyharmonic-Match.html#limits">Try the covering circles</a><a target="_blank" rel="noreferrer" href="https://github.com/nazeeh111/Skyharmonic/blob/main/docs/radius-check.md">Check the exact calculations</a></p>
        </details>
        <p class="study-links"><a href="Skyharmonic-Match.html#precision">Try a misleading fit</a><a target="_blank" rel="noreferrer" href="https://github.com/nazeeh111/Skyharmonic/blob/main/docs/continuous-check.md">See all 480 comparisons</a></p>
       </div>
       <p class="meta">These counts preserve the first search. Use Proof checks to follow the unresolved cases. A narrow set spans at most 500 m and four seconds. That alone cannot establish a 250 m error bound. The flight that made the sound is always the lower of two paths in the clean scenes. These are synthetic checks. There have been no blind field trials.</p>
       <p class="study-links"><a href="Skyharmonic-Match.html#limits">Try the pitch control</a>
        <a target="_blank" rel="noreferrer" href="https://github.com/nazeeh111/Skyharmonic/blob/main/docs/limits-check.md">Inspect every scene</a></p>
      </section>${proofHTML(report.projection)}${report.choice?SkyChoice.html():""}${report.allocation?SkyChoice.allocationHTML():""}</section>`
  }
  function choose(kind){
    if(!$("show-"+kind))return
    for(const key of Object.keys(labels)){
      if(!$("show-"+key))continue
      $("show-"+key).setAttribute("aria-pressed",String(kind===key))
      $("study-"+key).hidden=kind!==key
    }
    const bar=$("show-"+kind).parentElement,el=$("show-"+kind)
    if(el.offsetLeft<bar.scrollLeft||el.offsetLeft+el.offsetWidth>bar.scrollLeft+bar.clientWidth)bar.scrollLeft=Math.max(0,el.offsetLeft-12)
  }
  function jumpTo(control){
    for(const [key,id] of Object.entries(routes))if(id===control)choose(key)
  }
  function attach(report,line){
    if(!$("new-study"))return
    for(const k of Object.keys(labels))if($("show-"+k))$("show-"+k).onclick=()=>choose(k)
    if(report.choice)SkyChoice.attach(report.choice)
    attachSpectrum(report.spectrum)
    attachCases(report)
    SkyBench.attach(report)
    SkyChoice.attachAllocation(report.allocation)
    choose("pitch")
    const {curves,total}=report.allowance
    const pick=$("pitch-id")
    for(const [i,r] of curves.entries()){
      const option=document.createElement("option")
      option.value=String(i);option.textContent=r.id+" · "+r.day
      pick.append(option)
    }
    pick.value="0"
    $("pitch-length").value="24";$("pitch-budget").value="100"
    $("finite-setting").value="200";$("learn-day").value="total"
    function pitch(){
      const duration=Number($("pitch-length").value)
      const ix=[8,16,24].indexOf(duration)
      const ppm=Number($("pitch-budget").value)*100,decision=total.settings[String(ppm)]
      const chart=$("pitch-strips")
      const summary=[]
      const current=Number(pick.value)
      function row(name,f){
        let hits=0,possible=0
        const squares=curves.map((r,i)=>{
          const v=f(r)
          if(v!=null){possible++;if(v<=ppm)hits++}
          return '<i class="'+(v==null?"unknown":v<=ppm?"in":"out")+(i===current?" selected":"")+'"></i>'
        }).join("")
        summary.push(name+", "+hits+" of "+possible)
        return '<div><span>'+name+'</span><strong>'+hits+' / '+possible+'</strong><div class="cells">'+squares+'</div></div>'
      }
      chart.innerHTML=row("Possible in theory · "+duration+" s",r=>r.motion?.[ix])+
        row("Measured · nominal start",r=>r.nominal)+row("Measured · both starts",r=>r.shared)
      chart.setAttribute("aria-label",summary.join(". ")+". The first row is constructed. All measured clips are 24 s.")
      const s=decision.shared
      write("pitch-conclusion","Two starts could share a constructed curve on "+decision[String(duration)]+
        " of the "+total.available[String(duration)]+" supported paths. The measured tone fit both starts on "+s+" of "+
        total.available.shared+". All 40 recordings remain in the comparison.")
      const r=curves[current],percentFor=n=>n==null?"unavailable":"±"+(n/1e4).toFixed(4)+"%"
      write("pitch-detail",r.id+" · Required allowance for the constructed tie, "+percentFor(r.motion?.[ix])+
        ". For the measured tone at its nominal start, "+percentFor(r.nominal)+". For that tone at both starts, "+
        percentFor(r.shared)+". "+(r.screen?"Passed the signal screen.":"Failed the signal screen."))
      write("pitch-decision",fmt(decision.answer)+" of "+fmt(total.queries)+" contests produced an answer from "+
        decision.answered_files+" distinct recordings. "+fmt(decision.wrong)+" answers were wrong on the flight or missed the supplied clock by more than two seconds.")
      write("pitch-controls","After removing the paired flight, "+fmt(decision.omitted)+" comparisons still returned an answer. "+
        fmt(decision.swapped)+" did so with a swapped recording. "+fmt(decision.late)+" did so two hours late.")
      const a=total.settings.learned
      write("pitch-transfer","A separate rule learned the allowance from the other recording days. It answered "+
        fmt(a.answer)+" times and was wrong "+fmt(a.wrong)+" times. It also answered "+fmt(a.omitted)+" times after flight removal.")
    }
    function learning(){
      const key=$("learn-day").value
      const data=report.learning
      const r=key==="total"?data.total:data.days[key]
      const full=r.methods.full,p=r.methods.positive
      const printed=s=>s==null?"—":s.toFixed(3)
      const count=fmt(r.queries)
      write("learn-overview",r.n+" recordings · "+count+" repeated contests. The full model recovered the flight and clock in "+
        percent(full.joint/r.queries)+" when forced to pick. Given a no-match option, it answered "+
        fmt(full.answer)+" times at the decision threshold.")
      $("learn-rows").innerHTML=Object.entries(methods).map(([id,name])=>{
        const a=r.methods[id]
        const cols=[percent(a.first/r.queries),percent(a.joint/r.queries),fmt(a.answer),fmt(a.answer-a.correct),
          fmt(a.controls.omitted[0]),printed(a.conditional)]
        return '<tr><th scope="row">'+name+'</th>'+cols.map(c=>'<td>'+c+'</td>').join("")+'</tr>'
      }).join("")
      write("learn-prob","No-match loss uses "+r.conditional+" recordings with support for the nominal pair and a rival. "+
        "Without learning from removals, the same features led to "+fmt(p.answer)+" answers, "+
        fmt(p.answer-p.correct)+" wrong. With a flight missing, "+fmt(p.controls.omitted[0])+
        " of "+fmt(r.supported.omitted)+" supported contests still got an answer.")
      write("learn-control","Without omission training there were "+fmt(p.controls.swapped[0])+" answers with swapped sound, "+
        fmt(p.controls.late[0])+" two hours late and "+fmt(p.controls.reverse[0])+" with the pitch order reversed. "+
        "Usable track support remained in "+fmt(r.supported.swapped)+", "+fmt(r.supported.late)+" and "+
        fmt(r.supported.reverse)+" comparisons respectively. "+p.controls.omitted[1]+" removal answers exceeded 90% weight.")
    }
    function finite(){
      const data=report.limits,k=data.levels.indexOf(Number($("finite-setting").value)),r=data.total
      const get=key=>r[key].levels[k]
      const column=(name,v)=>'<section><h3>'+name+'</h3>'+
        line("Any fit",v.any+" / "+r.n)+line("Narrow set",v.narrow+" / "+r.n)+
        line("True cell centre and second",v.center+" / "+r.n)+
        line("Narrow, missed the true pair",v.narrow_misses+" / "+r.n)+'</section>'
      $("finite-result").innerHTML=column("First pass",get("first"))+column("Both passes",get("both"))
      const x=get("swapped")
      write("finite-note","Swap the second sound and "+x.any+" of "+r.n+" pairs still fit. "+
        x.narrow+" of these sets are narrow."+(x.narrow?" Cases "+x.seeds.join(", ")+".":"")+
        " With the generating path removed, "+get("omitted").any+" fit. With the tracks two hours late, "+get("late").any+" fit.")
      const both=get("both")
      write("finite-miss","In the clean two-pass test the exact position and clock fit the generating paths in "+
        both.original+" scenes. Testing the centre of that cell instead lost "+both.lost+
        " of those pairs and gained "+both.gained+" others. With varying source pitch, "+get("drift").any+" scenes had any fit.")
      $("finite-finer").hidden=!report.enclosure
      if(!report.enclosure)return
      const counts=report.enclosure.total,more=counts.both.levels[k],controls=counts.swapped.levels[k]
      const bars=$("finite-finer").querySelector(".finite-bars")
      const display=[["Exact position",more.exact],["Cell centre",more.centre],["Nine samples",more.true_cell]]
      bars.setAttribute("aria-label","True second and cell. "+display.map(([name,n])=>name+", "+n+" of 24").join(". "))
      bars.innerHTML=display.map(([name,n])=>'<div><span>'+name+'</span><span><i style="width:'+(100*n/24)+'%"></i></span><strong>'+n+' / 24</strong></div>').join("")
      write("finite-fine","Nine samples recovered "+more.restored+" of the "+both.lost+" exact pairs missed at the centre. "+
        more.unresolved_true+" exact fits still lacked a sample in the correct cell at that second. "+
        "There were "+both.narrow+" narrow results at the centres and "+more.narrow+" on the finer grid.")
      write("finite-outer","Across all 24 scenes, "+fmt(more.confirmed_pairs)+" cell and second pairs have a witness. "+
        fmt(more.unresolved_pairs)+" others remain unresolved. In "+more.unresolved_only+" scenes, only unresolved possibilities remain.")
      write("finite-controls","Nine samples leave "+controls.any+" scenes with a fit after a swap, including "+controls.narrow+
        " narrow sets. With a missing path, "+counts.omitted.levels[k].any+" scenes have a fit. The two-hour control has "+
        counts.late.levels[k].any+".")
      $("finite-time").hidden=!report.continuous
      if(!report.continuous)return
      const level=$("finite-setting").value,continuous=report.continuous.total
      const study=continuous.both[level],swap=continuous.swapped[level]
      $("finite-outcomes").innerHTML=[["One answer can cover all fits",study.bounded],["Too far apart",study.apart],
        ["No possible fit",study.empty],["Still unresolved",study.open]].map(([name,n])=>
        '<div class="choice-stat"><strong>'+n+'</strong><span>'+name+'</span></div>').join("")
      write("finite-meaning","Of "+study.exact+" scenes where the exact planted pair fits, the continuous search found a witness in "+
        study.found_exact+". Overall it found a witness near the planted place and time in "+study.near+
        " of 24 scenes. The first count checks compatibility. The second checks proximity after solving.")
      write("finite-warning",swap?"Swapping the second recording left "+swap.bounded+
        " small sets in 24 trials."+(swap.bounded?" Cases "+swap.bounded_ids.join(", ")+" came from different recorders.":""):
        "The swap comparison was run at 0.5%, 2% and 5%. Choose one of those settings to inspect it.")
      $("finite-disc").hidden=!report.radius
      if(report.radius){
        const r=report.radius.total
        const names={first:"One pass",both:"Two passes",drift:"Pitch drift"}
        const metres=x=>x==null?"No fit tested successfully":(x/10).toFixed(1)+" m"
        $("disc-rows").innerHTML='<table><caption>Every unresolved search across all settings. The columns bound the smallest radius that could cover every fit.</caption>'+
          '<thead><tr><th>Case</th><th>Test</th><th>Pitch</th><th>Lower</th><th>Upper</th></tr></thead><tbody>'+
          report.radius.unresolved_dm.map(q=>'<tr><th scope="row">'+q.seed+'</th><td>'+names[q.condition]+'</td><td>±'+
            (q.budget/100).toFixed(2)+'%</td><td>'+metres(q.lower)+'</td><td>'+metres(q.upper)+'</td></tr>').join("")+'</tbody></table>'
        write("disc-result","Across all "+r.n+" comparisons, the smallest circles around the surviving squares tightened the distance bound by up to "+
          r.max_upper_gain_m.toFixed(1)+" m. Decisions changed in "+r.resolved+" cases. "+r.states.open+" remained unresolved.")
        write("disc-limit","In "+r.inner["0"]+" initially unresolved cases, the search had only boxes where a fit might exist. Even a tiny circle around these boxes cannot establish a fit. The circles test geometry. They cannot tell whether two clips came from the same recorder.")
      }
    }
    for(const key of ["pitch-budget","pitch-length","pitch-id"])$(key).onchange=pitch
    $("learn-day").onchange=learning
    $("finite-setting").onchange=finite
    pitch();learning();finite()
  }
  return {html,attach,jumpTo}
})()
