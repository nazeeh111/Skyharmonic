/* Every displayed cell comes from the checked anonymous rank table.
   Nothing is sent over the network. Counts describe a finite comparison. */
const SkyBench=(()=>{
  "use strict"
  const $=id=>document.getElementById(id)
  const put=(id,value)=>{$(id).textContent=value}
  const fmt=x=>x.toLocaleString("en-US")
  const rate=(a,b)=>b?(100*a/b).toFixed(2)+"%":"—"
  const sign=x=>(x>0?"+":x<0?"−":"")+Math.abs(x)
  const methods={support:"Time support",pitch:"Pitch only",forward:"Spectrum",direction:"Spectrum direction",
    peak:"Combined peak",interval:"Combined interval"}
  const metrics={joint:"Flight and clock",flight:"Flight only"}
  const options=choices=>Object.entries(choices).map(([k,v])=>'<option value="'+k+'">'+v+'</option>').join("")
  const paint=["#22333a","#345751","#498f81","#6bcbb0","#a2f1dc"]
  function choose(n,k){
    if(n<k)return 0
    let x=1
    for(let j=1;j<=k;j++)x=x*(n-j+1)/j
    return x
  }
  function html(report){
    const d=report.tournament
    if(!d)return ""
    return `<section id="study-bench" hidden>
      <div class="bench-head">
       <h2>Can the sound identify a flight?</h2>
       <p>40 published flyovers · 6 recording days · all 61 whole-second clock errors</p>
      </div>
      <div class="bench-pick">
       <label>Candidate flights<select id="bench-size">${Object.keys(d.sizes).map(k=>'<option value="'+k+'">'+k+' flights</option>').join("")}</select></label>
       <label>Ranking method<select id="bench-method">${options(methods)}</select></label>
       <label>What counts<select id="bench-metric">${options(metrics)}</select></label>
      </div>
      <div class="bench-comparison">
       <div class="bench-result" role="status" aria-atomic="true">
        <strong id="bench-score"></strong><p id="bench-caption"></p>
       </div>
       <dl><div><dt>Pitch only</dt><dd id="bench-base"></dd></div><div><dt>Time support</dt><dd id="bench-support"></dd></div>
       <div><dt>Uniform guess</dt><dd id="bench-null"></dd></div></dl>
      </div>
      <div class="bench-two">
       <section class="bench-map">
        <h3>What changes with the clock error?</h3>
        <p class="meta">One row per recording. A brighter square means more rival sets gave the right answer.</p>
        <div class="bench-field">
         <div class="bench-axis" aria-hidden="true"><span>−30 s</span><span>−15</span><span>0</span><span>+15</span><span>+30 s</span></div>
         <canvas id="bench-pixels" width="1220" height="640" role="img" aria-describedby="bench-help" aria-label="Success by recording and clock shift"></canvas>
         <input id="bench-offset" aria-label="Injected clock error in seconds" type="range" min="-30" max="30" step="1" value="0">
        </div>
        <div class="bench-legend"><span>0%</span><span class="shades" aria-hidden="true">${paint.map(v=>'<i style="background:'+v+'"></i>').join("")}</span><span>100%</span>
          <span class="unavailable">/ &nbsp; Unsupported</span></div>
       </section>
       <section class="bench-reader">
        <h3>Inspect one comparison</h3>
        <div class="bench-step">
         <button type="button" aria-label="Previous recording" id="bench-prev">‹</button>
         <select aria-label="Recording and day" id="bench-signal">${d.records.map((r,j)=>'<option value="'+j+'">'+r.id+' · '+r.block+'</option>').join("")}</select>
         <button type="button" aria-label="Next recording" id="bench-next">›</button>
        </div>
        <div class="bench-selected" role="status" aria-atomic="true">
         <strong id="bench-detail"></strong>
         <p id="bench-one"></p><p id="bench-why"></p>
        </div>
        <p class="meta" id="bench-help">Select a square or use the recording list and clock slider. Negative means early. Unsupported cases count as failures.</p>
        <div class="bench-impact">
         <h4 id="bench-omit"></h4><p id="bench-impact" aria-live="polite"></p>
         <p class="meta">All clock errors. The rival pool stays fixed.</p>
        </div>
       </section>
      </div>
      <p class="experiment-note" id="bench-scope"></p>
      <p id="bench-variation"></p>
      ${report.specificity?'<button id="bench-swap" type="button" class="plain">Try swapping two simulated sounds →</button>':""}
      <details><summary>Compare methods and recording days</summary>
        <div id="bench-ranks" class="tablebox" tabindex="0" role="region" aria-label="Six ranking rules"></div>
        <div id="bench-days" class="tablebox" tabindex="0" role="region" aria-label="Day-by-day ranking"></div>
        <p id="bench-compared"></p>
        <p>The proposed interval rule adds the evidence within two seconds of a supported estimate. The direction rule compares spectral motion in the predicted and opposite directions. All recordings and competing tracks were familiar before this analysis.</p>
      </details>
      <details><summary>What happens when the right flight is missing?</summary>
        <p id="bench-risk"></p><p id="bench-strict"></p>
        <p>These two agreement tests apply to the five-flight experiment only. Neither rule is used to accept a recording in Sound match.</p>
      </details>
      <details><summary>Read the selected clock as a table</summary>
        <div id="bench-ledger" class="tablebox" tabindex="0" role="region" aria-label="All forty recordings at the selected clock"></div>
      </details>
      ${report.refinement?'<details id="bench-fit"><summary>Does a finer fit help in simulation?</summary><div id="bench-fit-body"></div></details>':""}
      ${report.performance?'<details><summary>How fast is the archive search?</summary><div id="bench-time"></div></details>':""}
      <p class="study-links"><a href="Skyharmonic-Match.html#moments">Hear the two key moments</a>
       <a href="Skyharmonic-Match.html#unheard">Hold out a whole pass</a>
       <a href="Skyharmonic-Match.html#refine">Refine a simulated estimate</a>
       <a href="https://github.com/nazeeh111/Skyharmonic/blob/main/BENCHMARKS.md" target="_blank" rel="noreferrer">Benchmark report</a>
       <a href="https://github.com/nazeeh111/Skyharmonic/blob/main/docs/tournament-check.md" target="_blank" rel="noreferrer">Counts and controls</a></p>
    </section>`
  }
  function table(caption,headers,rows){
    return '<table><caption>'+caption+'</caption><thead><tr>'+headers.map(x=>'<th scope="col">'+x+'</th>').join("")+
      '</tr></thead><tbody>'+rows.map(([k,...v])=>'<tr><th scope="row">'+k+'</th>'+v.map(x=>'<td>'+x+'</td>').join("")+'</tr>').join("")+'</tbody></table>'
  }
  function attach(report){
    attachExchange(report)
    const d=report.tournament
    if(!d||!$("bench-pixels"))return
    if($("bench-swap"))$("bench-swap").onclick=()=>{
      $("show-exchange").click();$("exchange-two").click()
      $("show-exchange").focus();$("exchange-cohort").focus()
    }
    const method=$("bench-method"),size=$("bench-size"),metric=$("bench-metric")
    const samples=$("bench-signal"),offset=$("bench-offset"),map=$("bench-pixels")
    method.value="direction";size.value="5";metric.value="joint";samples.value="0";offset.value="0"
    const five=d.sizes["5"]
    let k,m,clock,possible,marks,totals,without
    function draw(row,col){
      const g=map.getContext("2d")
      g.fillStyle="#0d1519";g.fillRect(0,0,map.width,map.height)
      const p=marks
      for(let i=0;i<p.length;i++)for(let j=0;j<p[i].length;j++){
        const value=p[i][j]
        const x=j*20,y=i*16
        g.fillStyle=value<0?"#141a20":paint[Math.ceil(4*value/possible)]
        g.fillRect(x+1,y+1,18,14)
        if(value<0){
          g.strokeStyle="#8497a2";g.lineWidth=1.5
          g.beginPath();g.moveTo(x+5,y+13);g.lineTo(x+15,y+3);g.stroke()
        }
      }
      g.lineWidth=2;g.strokeStyle="white"
      g.strokeRect(1,row*16+1,map.width-2,14)
      g.strokeRect(col*20+1,1,18,map.height-2)
      g.strokeStyle="#081519";g.lineWidth=5;g.strokeRect(col*20+1,row*16+1,18,14)
      g.strokeStyle="#ffcc84";g.lineWidth=3;g.strokeRect(col*20+2,row*16+2,16,12)
    }
    function select(){
      const a=Number(samples.value),b=Number(offset.value)+30
      const q=d.records[a],v=marks[a][b],tag=q.id+" · "+sign(b-30)+" s"
      $("bench-prev").disabled=a===0;$("bench-next").disabled=a===marks.length-1
      offset.setAttribute("aria-valuetext",sign(b-30)+" seconds")
      draw(a,b)
      const success=v<0?"Unsupported":rate(v,possible)
      put("bench-detail",tag+" · "+success)
      put("bench-one",v<0?"No supported correction for the paired flight in this clock window.":
        fmt(v)+" of "+fmt(possible)+" rival sets gave "+(clock?"the paired flight and a start within two seconds.":"the paired flight."))
      const why="All recordings at this error, "+rate(totals[b],possible*marks.length)+"."
      put("bench-why",why)
      put("bench-omit","Without "+q.id)
      const omitted=without[a]
      put("bench-impact",m==="pitch"?rate(omitted.chosen,omitted.den)+" for pitch across the other 39 recordings.":
        rate(omitted.chosen,omitted.den)+" for "+methods[m].toLowerCase()+" vs "+rate(omitted.base,omitted.den)+
        " for pitch. "+(omitted.diff===0?"The results tie.":omitted.diff>0?"The selected rule leads.":"Pitch leads."))
      map.setAttribute("aria-label",methods[m]+" across 40 recordings by 61 shifts. Selected "+tag+" gives "+success+". "+why)
      if($("bench-ledger").parentElement.open){
        $("bench-ledger").innerHTML=table(methods[m]+" at "+sign(b-30)+" s · "+fmt(possible)+" rival sets per row",
          ["Signal","Day","Correct","Share"],marks.map((v,i)=>[
            d.records[i].id,d.records[i].block,v[b]<0?"Unsupported":fmt(v[b]),v[b]<0?"—":rate(v[b],possible)]))
      }else $("bench-ledger").replaceChildren()
    }
    function refresh(){
      k=Number(size.value);m=method.value;clock=metric.value==="joint"
      possible=choose(39,k-1)
      const score=(c,joint)=>c<0||joint&&c<40?0:choose(c%40,k-1)
      marks=d.matrix[m].map(row=>row.map(c=>c<0?-1:score(c,clock)))
      totals=Array.from({length:61},(_,j)=>marks.reduce((a,b)=>a+Math.max(0,b[j]),0))
      const all=d.sizes[k],n=all.tests,digit=clock?2:1
      const hits=totals.reduce((a,b)=>a+b)
      if(hits!==all.scores[m][digit]||n!==possible*2440)throw Error("Inconsistent comparison counts.")
      put("bench-score",rate(hits,n))
      put("bench-caption",fmt(hits)+" of "+fmt(n)+" sets recovered "+(clock?"the flight and start within two seconds.":"the flight with a supported clock."))
      put("bench-base",rate(all.scores.pitch[digit],n))
      put("bench-support",rate(all.scores.support[digit],n))
      put("bench-null",clock?rate(299,k*61*61):rate(1,k))
      put("bench-scope","Each recording uses its published location. The paired flight is present. "+
        "Repeated rival sets reuse the same 40 sounds. Uniform guessing uses no support check. No field location accuracy has been measured.")
      const sums=t=>t.reduce((a,b)=>a+b,0)
      const clipSize=possible*61,den=n-clipSize
      const baseHits=all.scores.pitch[digit]
      without=marks.map((row,i)=>{
        const base=baseHits-sums(d.matrix.pitch[i].map(v=>score(v,clock)))
        const chosen=hits-sums(row.map(v=>Math.max(v,0)))
        return {chosen,base,den,diff:chosen-base}
      })
      const against=without.filter(q=>q.diff*(hits-baseHits)<0).length
      const omit=against?(" Omit "+d.records[without.findIndex(q=>q.diff*(hits-baseHits)<0)].id+
        " and the lead changes hands."):""
      const better=without.filter(q=>hits-q.chosen>baseHits-q.base).length
      const worse=without.filter(q=>hits-q.chosen<baseHits-q.base).length
      put("bench-variation",m==="pitch"?"Switch methods to see how much the result depends on a single recording.":
        "Against pitch, "+methods[m].toLowerCase()+" does better on "+better+" recordings, worse on "+worse+
        " and ties on "+(40-better-worse)+"."+omit)
      $("bench-ranks").innerHTML=table("All clock errors · "+k+" candidate flights",
        ["Method","Supported flight","Also within 2 s"],Object.entries(methods).map(([key,label])=>[
          label,rate(all.scores[key][1],n),rate(all.scores[key][2],n)]))
      const rows=Object.keys(d.days).map(day=>{
        const ix=d.records.flatMap((a,i)=>day===a.block?[i]:[])
        function count(key){return sums(ix.map(i=>sums(d.matrix[key][i].map(v=>score(v,clock)))))}
        const base=count("pitch"),chosen=count(m),total=ix.length*61*possible
        return [day,ix.length,rate(base,total),rate(chosen,total),sign(chosen-base)]
      })
      $("bench-days").innerHTML=table(metrics[metric.value]+" · gain or loss in correct sets over pitch",
        ["Day","Clips","Pitch","Selected","Change"],rows)
      put("bench-compared","Across five-flight tests, the proposed combined interval rule gained "+
        fmt(five.gains)+" joint hits and lost "+fmt(five.losses)+" relative to pitch. Only "+
        Object.values(d.days).filter(r=>r.gains>r.losses).length+" of six days improved.")
      select()
    }
    function policy(label,counts){
      const [answers,correct,removed,swapped]=counts
      return label+" returned answers in "+rate(answers,five.tests)+" of the original sets. "+
        rate(correct,answers)+" of those answers had the right flight and time. After removing the paired flight, it still answered "+
        rate(removed,five.tests)+" of the time. With five unrelated paths it answered "+rate(swapped,five.swaps)+"."
    }
    put("bench-risk",policy("Agreement on the path within two seconds",five.agree))
    put("bench-strict",policy("Exact agreement on both path and second",five.exact))
    if(report.refinement){
      const dat=report.refinement
      const metres=([a,b])=>(a/100).toFixed(1)+" / "+(b/100).toFixed(1)
      const display=[["Perturbed",dat.perturbed],["Stable",dat.stable]]
      const tableRows=display.map(([name,row])=>[name,row.answered+" / "+row.total,metres(row.scores.grid.centimetres),
        metres(row.scores.phase.centimetres),row.paired.grid_phase.centimetres[0]+" / "+row.answered])
      const controls=display.map(([label,q])=>[label,q.controls.removed.answer,q.controls.swapped.answer,q.controls.late.answer])
      $("bench-fit-body").innerHTML='<p>Twenty-four pairs of simulated flights appear twice, with and without pitch and report errors. Only the point estimate changes. The same cases get answers in both methods.</p>'+
        table("Median and 90th percentile of horizontal error, in metres",["Condition","Answers","Grid","Local + phase","Closer"],tableRows)+
        table("False answers out of 24 for each control",["Condition","Removed","Swapped","Two hours late"],controls)+
        '<p>On perturbed signals the simpler local pitch fit had a lower median error than the phase version. Wrong pairs still produced small regions. These simulations cannot establish field accuracy.</p>'+
        (report.turning?'<p>A separate test uses 24 pairs of turning flights with climb or descent. The smoother paths kept the same answers. Six positions got worse. A four-second fault still produced eight false answers.</p>'+
          table("Turns · median and P90 of distance, in metres",["Answers","Grid","Phase","Smoother paths"],[[report.turning.answered+" / 24",
            ...["grid","phase","curve"].map(k=>metres(report.turning.scores[k].centimetres))]])+
          '<p><a href="Skyharmonic-Match.html#turning">Inspect the first turn</a> · <a href="Skyharmonic-Match.html#clock-fault">Change the clock</a></p>':"")+
        '<p><a href="Skyharmonic-Match.html#refine">Compare the two estimates</a> · <a href="https://github.com/nazeeh111/Skyharmonic/blob/main/docs/refinement-check.md" target="_blank" rel="noreferrer">Every simulated case</a></p>'
    }
    if(report.performance){
      $("bench-time").innerHTML=table("Complete 15 December 2026 archive · 320 queries in each run",
        ["Run","Scan","Indexed","With setup"],report.performance.map((r,i)=>[
          "Run "+(i+1),(r.queries.scan.elapsed[2]/1000).toFixed(2)+" s",(r.queries.indexed.elapsed[2]/1000).toFixed(2)+" s",
          r.speed.elapsed[1].toFixed(1)+"× faster"]))+
        '<p>Time totals measure prefix searches over 105,551 segments. The speed ratio includes building the prefix index. Both searches returned the same ordered results. Node on a heavily loaded Apple M4. Playback and audio analysis have different costs.</p>'
    }
    size.onchange=metric.onchange=method.onchange=refresh
    samples.onchange=offset.oninput=select
    $("bench-ledger").parentElement.ontoggle=select
    $("bench-prev").onclick=()=>{samples.value=String(Math.max(0,Number(samples.value)-1));select()}
    $("bench-next").onclick=()=>{samples.value=String(Math.min(39,Number(samples.value)+1));select()}
    map.onclick=e=>{
      const r=map.getBoundingClientRect()
      if(!(r.width>0&&r.height>0))return
      const at=(v,n)=>Math.min(n-1,Math.max(0,Math.floor(v*n)))
      samples.value=String(at((e.clientY-r.top)/r.height,40))
      offset.value=String(at((e.clientX-r.left)/r.width,61)-30)
      select()
    }
    refresh()
  }
  function exchange(report){
    if(!report.specificity)return ""
    return `<section id="study-exchange" hidden>
      <h2>Which sound belongs to which forecast?</h2>
      <div class="lineup-switch" role="group" aria-label="Matching problem"><button id="exchange-two" type="button" aria-pressed="true">Swap two sounds</button><button id="exchange-all" type="button" aria-pressed="false">Match the full set</button></div>
      <p id="exchange-brief">Two simulated recorders, two forecasts. Each forecast uses a first pass to predict the next. Compare the original pairings with the same sounds exchanged.</p>
      <p class="experiment-note" id="exchange-caveat"></p>
      <div class="bench-pick">
       <label>Simulation group<select id="exchange-cohort"><option value="new">24 new cases</option><option value="discovery">24 earlier cases</option></select></label>
       <label>Prediction test<select id="exchange-rule"><option value="1">Whole curves</option><option value="0">Separate intervals</option><option value="2">Interval score alone</option><option value="3">Curve score alone</option></select></label>
      </div>
      ${SkyLineupView.html()}
      <div id="exchange-panel">
      <div class="bench-comparison">
       <div class="bench-result" role="status" aria-atomic="true">
        <strong id="exchange-rate"></strong><p id="exchange-summary"></p>
       </div>
       <dl><div><dt>Coin flip</dt><dd>50%</dd></div><div><dt>Disjoint pairs</dt><dd id="exchange-subset"></dd></div>
       <div><dt>Cases used</dt><dd id="exchange-n"></dd></div></dl>
      </div>
      <p id="exchange-retrieval"></p>
      <div class="exchange-lab">
       <section>
        <h3>Choose a pair</h3>
        <p id="exchange-instructions">Choose a square or use the case selectors. Both axes follow the same case order. Each pair appears twice.</p>
        <canvas id="exchange-cells" width="768" height="768" role="img" aria-label="Which assignment the test favours" aria-describedby="exchange-instructions"></canvas>
        <p class="exchange-key"><span>● Original</span><span>× Exchanged</span><span>– Tie</span></p>
       </section>
       <section>
        <div class="exchange-selectors">
         <label>Case A<select id="exchange-a"></select></label>
         <label>Case B<select id="exchange-b"></select></label>
        </div>
        <div class="exchange-controls">
         <button id="exchange-fail" type="button">Find a wrong pairing</button>
         <button id="exchange-change" type="button">Find a disagreement</button>
        </div>
        <div id="exchange-verdict" aria-live="polite" aria-atomic="true"><h3 id="exchange-heading"></h3><p id="exchange-reading"></p></div>
        <div id="exchange-matches"></div>
        <p id="exchange-model"></p>
        <p id="exchange-compare"></p>
       </section>
      </div>
      <details><summary>Why make the comparison twice?</summary>
       <p>Some sounds are easy to predict even with the wrong traffic. Some forecasts give a good score to almost any sound. Each of the two possible assignments uses both sounds and both forecasts once. Adding any fixed advantage to one sound or forecast cancels.</p>
       <p>Imagine two forecasts. The first predicts falls of 5% then 20%, or 20% then 5%. The second predicts 5% twice or 20% twice. At each instant they offer identical choices. Only the first offers a fall of 5% followed by a fall of 20%.</p>
       <p>Separate intervals score the predicted pitch change at each time. Whole curves require each candidate flight, position, time and speed to stay together through all 17 changes. Both compare the score with traffic alone. The last two menu options use the prediction scores directly.</p>
       <p id="exchange-limits"></p>
      </details>
      <details><summary>All pairings as a table</summary><div class="tablebox" role="region" tabindex="0" aria-label="All simulated exchanges" id="exchange-ledger"></div></details>
      <p class="study-links"><a href="Skyharmonic-Match.html#unheard">Hold out a whole pass</a>
        <a href="Skyharmonic-Match.html#clock-fault">Try a clock error</a>
        <a href="https://github.com/nazeeh111/Skyharmonic/blob/main/docs/specificity-check.md" rel="noreferrer" target="_blank">Design and results</a></p>
      </div>
     </section>`
  }
  function attachExchange(report){
    if(!report.specificity||!$("exchange-cohort"))return
    const group=$("exchange-cohort"),rule=$("exchange-rule"),a=$("exchange-a"),b=$("exchange-b")
    const lineup=SkyLineupView.attach(),brief=$("exchange-brief").textContent
    function toggle(all){
      $("lineup-panel").hidden=!all
      $("exchange-panel").hidden=all
      $("exchange-caveat").hidden=all
      $("exchange-two").setAttribute("aria-pressed",String(!all))
      $("exchange-all").setAttribute("aria-pressed",String(all))
      put("exchange-brief",all?"Each simulation predicts a second flyover from its first. Use each sound exactly once, then remove a forecast and a sound to test what changes.":brief)
    }
    $("exchange-two").onclick=()=>toggle(false)
    $("exchange-all").onclick=()=>toggle(true)
    const chart=$("exchange-cells")
    const labels=["marginal","coherent","absolute","log"]
    let data,key,method
    const correct=t=>rate(t[0]+t[1]/2,t[0]+t[1]+t[2])
    const describe=x=>x>0?"Original":x<0?"Exchanged":"Tie"
    const number=x=>(x/1e6).toFixed(3)
    const active=()=>[Number(a.value),Number(b.value)]
    const margin=(i,j,k=key)=>data.matrix[i][i][k]+data.matrix[j][j][k]-data.matrix[i][j][k]-data.matrix[j][i][k]
    function draw(i,j){
      const c=chart.getContext("2d"),w=chart.width,step=w/data.n
      c.fillStyle="#0a151e";c.fillRect(0,0,w,w)
      for(let row=0;row<data.n;row++)for(let col=0;col<data.n;col++){
        if(col===row)continue
        const x=col*step,y=row*step,m=margin(row,col)
        c.fillStyle=m>0?"#234945":m<0?"#553b2b":"#293544"
        c.fillRect(x+1,y+1,step-2,step-2)
        if(m>0){
          c.fillStyle="#89e9d2";c.beginPath();c.arc(x+step/2,y+step/2,step*.17,0,Math.PI*2);c.fill()
        }else{
          const r=step*.32,h=step-r
          c.lineWidth=3.6;c.beginPath();c.strokeStyle=m<0?"#ffd091":"#c7dce5"
          if(m===0){c.moveTo(x+r,y+step/2);c.lineTo(x+h,y+step/2)}
          else{
            c.moveTo(x+r,y+r);c.lineTo(x+h,y+h);c.moveTo(x+h,y+r);c.lineTo(x+r,y+h)
          }
          c.stroke()
        }
      }
      c.lineWidth=4;c.strokeStyle="#f5f7f9";c.strokeRect(step*j+2,step*i+2,step-4,step-4)
      chart.setAttribute("aria-label","Cases "+data.seeds[i]+" and "+data.seeds[j]+". "+describe(margin(i,j))+
        ". Choose the first and second case from the lists or read the full table below.")
    }
    function select(i,j){
      if(i===j)j=(i+1)%data.n
      a.value=String(i);b.value=String(j)
      const m=margin(i,j),row=data.matrix
      const original=row[i][i][key]+row[j][j][key],swapped=row[i][j][key]+row[j][i][key]
      const badge=$("exchange-verdict")
      badge.classList.toggle("wrong",m<0)
      put("exchange-heading",m>0?"The original pairing wins":m<0?"The exchanged sounds win":"The pairings tie")
      put("exchange-reading","Cases "+data.seeds[i]+" and "+data.seeds[j]+". "+(m===0?"The test cannot choose.":
        "The winning total is higher by "+(Math.abs(m)<1000?"less than 0.001":number(Math.abs(m)))+"."))
      const label=k=>"Sound "+data.seeds[k]
      $("exchange-matches").innerHTML=table("Score by forecast and sound · higher is better",
        ["Forecast",label(i),label(j)],[i,j].map(q=>[data.seeds[q],number(row[q][i][key]),number(row[q][j][key])]))
      put("exchange-model","Original total "+number(original)+" · Exchanged total "+number(swapped)+". "+
        (key%2?"Values use natural log support.":"Values use pitch-change percentage points.")+
        " Rounded for display.")
      const m0=margin(i,j,0),m1=margin(i,j,1)
      put("exchange-compare","Separate intervals · "+describe(m0)+". Whole curves · "+describe(m1)+
        ". The same measured changes enter both comparisons.")
      draw(i,j)
    }
    const failures=([i,j])=>margin(i,j)<0
    const disagreements=([i,j])=>Math.sign(margin(i,j,0))!==Math.sign(margin(i,j,1))
    function step(test){
      const [x,y]=active(),index=data.margins.findIndex(([i,j])=>Math.min(x,y)===i&&Math.max(x,y)===j)
      for(let t=1;t<=data.pairs;t++){
        const item=data.margins[(index+t)%data.pairs]
        if(test(item)){select(item[0],item[1]);return}
      }
    }
    function ledger(){
      const box=$("exchange-ledger")
      box.innerHTML=box.parentElement.open?table("All usable pairs · original minus exchanged score",
        ["A","B","Separate intervals","Whole curves","Selected test"],
        data.margins.map(([i,j,v])=>[data.seeds[i],data.seeds[j],number(v[0]),number(v[1]),describe(v[key])])):""
    }
    function refresh(){
      key=Number(rule.value);method=data.methods[labels[key]]
      const [win,tie,loss]=method.all
      put("exchange-rate",correct(method.all))
      lineup(data,key,correct(method.all))
      put("exchange-summary",win+" original, "+loss+" exchanged, "+tie+" tied in "+data.pairs+" pairs. Ties count half.")
      put("exchange-subset",correct(method.disjoint))
      put("exchange-n",data.n+" of "+data.attempts)
      const qualified=method.row_ranks.filter(([place,tie])=>place===1&&tie===1).length
      put("exchange-limits","Repeated pairs share cases. The disjoint check uses "+data.fixed+
        " preassigned pairs with no reuse. "+(data.attempts-data.n)+" cases could not be scored. "+
        "These calculated scores cannot certify a recorder or measure field accuracy.")
      put("exchange-retrieval","With all "+data.n+" sounds competing at once, this test ranked the correct sound strictly first for "+
        qualified+" of "+data.n+" forecasts. "+data.reasons.anchor+" first passes had no fit.")
      $("exchange-fail").disabled=!data.margins.some(failures)
      $("exchange-change").disabled=!data.margins.some(disagreements)
      select(...active());ledger()
    }
    function load(){
      data=report.specificity[group.value]
      a.innerHTML=b.innerHTML=data.seeds.map((s,i)=>'<option value="'+i+'">'+s+'</option>').join("")
      a.value="0";b.value="1"
      refresh()
    }
    const t=report.unheard.turning
    put("exchange-caveat","In the earlier cases, borrowing the first pass improved "+t.intact.paired[0]+" of "+t.intact.observed.graded+
      " forecasts. After a sound swap it still improved "+t.swapped.paired[0]+" of "+t.swapped.observed.graded+
      ". Here both sounds have to fit the right forecast.")
    group.value="new";rule.value="1"
    group.onchange=load;rule.onchange=refresh
    a.onchange=()=>select(...active())
    b.onchange=()=>{
      const [i,j]=active()
      select(i===j?(i+1)%data.n:i,j)
    }
    $("exchange-fail").onclick=()=>step(failures)
    $("exchange-change").onclick=()=>step(disagreements)
    $("exchange-ledger").parentElement.ontoggle=ledger
    chart.onclick=e=>{
      const r=chart.getBoundingClientRect()
      if(!(r.width>0&&r.height>0))return
      const idx=t=>Math.min(data.n-1,Math.max(0,Math.floor(t*data.n)))
      const i=idx((e.clientY-r.top)/r.height),j=idx((e.clientX-r.left)/r.width)
      if(i!==j)select(i,j)
    }
    load()
  }
  return {html,attach,choose,exchange}
})()
