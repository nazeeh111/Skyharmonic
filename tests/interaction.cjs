// Exercise the actual shipping scripts, DOM events, embedded data and Canvas
// renderer. This is a DOM test, not a browser-layout or networking test.
const {readFileSync,writeFileSync,existsSync,mkdirSync}=require("node:fs")
const assert=require("node:assert/strict")
const {Window}=require(process.env.SKY_TEST_DOM||"happy-dom")
const {createCanvas,GlobalFonts}=require(process.env.SKY_TEST_CANVAS||"@napi-rs/canvas")
const vm=require('node:vm')
GlobalFonts.registerFromPath("web/assets/PublicSans.ttf","Public Sans")
const filename=process.argv[2]||"Skyharmonic.html"
const html=readFileSync(filename,"utf8")
const win=new Window({settings:{disableJavaScriptEvaluation:true,disableJavaScriptFileLoading:true,
  disableCSSFileLoading:true,disableIframePageLoading:true,enableFileSystemHttpRequests:false}})
const doc=win.document
const $=id=>doc.getElementById(id)
doc.write(html)
doc.close()
const scripts=[...doc.querySelectorAll("script")]
assert.equal(scripts.length,11)
assert(!doc.querySelector('script[src]'))
const packed=JSON.parse(scripts[0].textContent.slice('window.SKY_START='.length))
const source=JSON.parse(require("node:zlib").inflateSync(Buffer.from(packed,"base64")))
assert(source.data.flights.length>0)
assert(source.airports.length>3500)
assert(source.atlas.cities.length>1000)
assert.equal(source.data.summary.positions,source.data.flights.reduce((s,f)=>s+f.n,0))
if(!filename.includes(".local"))assert.equal(source.data.summary.source.kind,"demo")
const canvases=new WeakMap()
let width=1440,height=900
const rect=(w,h)=>({width:w,height:h,top:0,left:0,bottom:h,right:w})
win.HTMLCanvasElement.prototype.getBoundingClientRect=function(){
  const chart=width<=740?[width,Math.max(390,.62*height)-125]:[width-(width<=980?328:410),height-68-148]
  if(this.id==='chart')return rect(...chart)
  if(this.id==='profile')return rect(width<741?width-36:310,104)
  if(this.id==='density')return rect(chart[0]-56,40)
  return rect(width<=740?width-64:480,210)
}
win.HTMLCanvasElement.prototype.getContext=function(){
  if(!canvases.has(this)||canvases.get(this).width!==this.width||canvases.get(this).height!==this.height)
    canvases.set(this,createCanvas(this.width||1,this.height||1))
  const ctx=canvases.get(this).getContext("2d")
  if(!ctx.patched){
    const draw=ctx.drawImage.bind(ctx)
    ctx.drawImage=(el,...args)=>draw(canvases.get(el)||el,...args)
    ctx.patched=true
  }
  return ctx
}
const onlyReplies=process.argv.includes("--replies")
if(onlyReplies)win.location.hash="#replies"
win.SKY_START=packed
const errors=[]
let ready
const done=new Promise((res,rej)=>{ready=res;win.SKY_TEST_READY=res;setTimeout(()=>rej(Error("boot timeout")),90000).unref()})
const frameQueue=[],heartbeat=[]
function advance(ts){for(const cb of frameQueue.splice(0))cb(ts)}
const context=vm.createContext({window:win,document:doc,console:{...console,error:e=>{errors.push(e);console.error(e)}},
  innerWidth:width,URLSearchParams,AbortSignal,TextDecoder,atob,crypto:globalThis.crypto,Blob,DecompressionStream,setTimeout,clearTimeout,queueMicrotask,
  requestAnimationFrame:f=>frameQueue.push(f),setInterval:(fn,ms)=>{if(ms===5000)heartbeat.push(fn)},
  fetch:async()=>{throw Error("Offline check")}})
for(const script of scripts.slice(1))new vm.Script(script.textContent).runInContext(context)
const wait=ms=>new Promise(r=>setTimeout(r,ms))
const input=(el,v)=>{el.value=v;el.dispatchEvent(new win.Event("input",{bubbles:true}))}
const save=(id,suffix="")=>{
 if(!process.env.SKY_RENDER||source.data.summary.source.kind!=='demo')return
 mkdirSync(".local/verify",{recursive:true})
 writeFileSync(".local/verify/"+id+suffix+".png",canvases.get($(id)).toBuffer("image/png"))
}
// Exercise the shipped travel-time dialog. Real aircraft data, when
// provided, stay in memory. Output contains only functional checks.
async function replayArrival(s,real=false){
  const f=s.focus(),engine=vm.runInContext("SkyArrival",context)
  const original=s.clock()
  let selected=null
  const pool=[...f.points].sort((a,b)=>Math.abs(a[0]-original)-Math.abs(b[0]-original))
  for(const p of pool){
    if(!engine.usable(p))continue
    const [airport]=engine.choices(p,source.airports)
    if(!airport)continue
    const d=engine.prepare(f.points,p,airport)
    if(d?.duration>=2){selected=p;break}
  }
  assert(selected,"expected a tested virtual airport")
  s.seek(selected[0])
  assert(!$("arrival-open").hidden)
  $("arrival-open").click()
  assert($("modal").open&&!$("arrival-player").hidden)
  assert($("arrival-summary").textContent.includes(real?"Archived":"Simulated"))
  const first=$("arrival-from").textContent
  const dt=parseFloat($("arrival-delay").textContent)
  assert(Number.isFinite(dt)&&dt>0)
  assert($("arrival-plot").getAttribute("aria-label").includes("219 Hz"))
  $("arrival-cursor").value="0";$("arrival-cursor").oninput()
  const lo=$("arrival-from").textContent
  $("arrival-cursor").value=$("arrival-cursor").max;$("arrival-cursor").oninput()
  assert.notEqual($("arrival-from").textContent,lo)
  $("arrival-mark").click();assert.equal($("arrival-from").textContent,first)
  const old=win.AudioContext,cancel=context.cancelAnimationFrame
  let buffers=0,ended=0,stopped=0
  context.cancelAnimationFrame=()=>{}
  win.AudioContext=class {
    constructor(){this.currentTime=0;this.destination={}}
    async resume(){}
    async close(){ended++}
    createGain(){return {gain:{value:0,setTargetAtTime(){}},connect(){}}}
    createBuffer(c,n,r){
      assert.equal(r,12000);assert.equal(c,2);assert(n>=2*r&&n<=24*r)
      const channels=[new Float32Array(n),new Float32Array(n)]
      return {getChannelData:i=>channels[i]}
    }
    createBufferSource(){
      return {connect(){},disconnect(){},stop(){stopped++},start(){
        assert([0,1].some(i=>this.buffer.getChannelData(i).some(k=>Math.abs(k)>.01)))
        buffers++
      }}
    }
  }
  try{
    assert.equal(buffers,0)
    await $("arrival-play").onclick()
    assert.equal(buffers,1)
    assert.equal($("arrival-play").textContent,"Pause")
    $("arrival-volume").value="17";$("arrival-volume").oninput()
    $("arrival-cursor").value="1";$("arrival-cursor").oninput()
    assert.equal(stopped,1)
    if($("arrival-airport").children.length>1){
      $("arrival-airport").value="1";$("arrival-airport").onchange()
      assert($("arrival-support").textContent.includes("slant range"))
      $("arrival-airport").value="0";$("arrival-airport").onchange()
    }
    await $("arrival-play").onclick();assert.equal(buffers,2)
    $("dismiss").click();await wait(30)
    assert.equal(ended,2)
    assert.equal(stopped,2)
    assert(!$("arrival-player"))
  }finally{
    win.AudioContext=old;context.cancelAnimationFrame=cancel
  }
  s.seek(original)
  console.log("PASS · "+(real?"indexed":"generated")+" airport replay, two clock readings, audio buffers, scrubbing and disposal")
}
const fixtureDir=process.env.SKY_REPLY_DIR
const fixturePath=name=>require("node:path").join(fixtureDir,name+".json")
const pairedReplyFiles=fixtureDir&&["hub01","hub02"].every(k=>existsSync(fixturePath(k)))
async function savedReplies(s){
  if(!process.env.SKY_SNAPSHOTS)return
  const pair=pairedReplyFiles?["hub01","hub02"].map(k=>s.normalise(JSON.parse(readFileSync(fixturePath(k))))):null
  await require("./capture-index.cjs")(process.env.SKY_SNAPSHOTS,s,$,pair)
}
async function exerciseReplies(s,opened=false){
  const first=Date.UTC(2026,0,1,16,15)/1000
  if(!opened){
    $("live").click()
    assert(!$("reply-example").disabled)
    input($("snapshot-text"),"bad input")
    assert($("reply-example").disabled)
    input($("snapshot-text"),"")
    assert(!$("reply-example").disabled)
    await $("reply-example").onclick()
  }
  assert.equal($("day").value,"reply-example")
  assert(!$("capture-tools").hidden&&!$("capture-picker").hidden)
  assert.equal($("capture-picker").getAttribute("aria-label"),"Simulated response")
  assert.equal($("capture-picker").querySelectorAll("option").length,6)
  assert.equal(s.clock(),first+80)
  assert($("count").textContent.startsWith("Simulated ·"))
  assert($("reply-next").disabled&&!$("reply-back").disabled)
  assert.equal(s.onscreen().length,4)
  assert(s.onscreen().every(q=>q.match.exact))
  $("reply-info").click()
  assert($("modal").open&&$("reply-current").textContent.includes("Simulated reply 5 of 5"))
  const stats=()=>Object.fromEntries(Array.from(doc.querySelectorAll(".reply-summary div"),q=>[q.querySelector("dt").textContent,q.querySelector("dd").textContent]))
  assert.deepEqual(stats(),{"Present now":"4","Median position age":"12.0 s","New to this reply":"1","Missing now":"1",
    "Newer position":"1","Repeated time":"1","Older position":"1","Present in both":"3"})
  assert($("reply-next-detail").disabled)
  assert($("dialog-body").textContent.includes("20 s after"))
  assert($("dialog-body").textContent.includes("13 s older"))
  await $("reply-older").onclick()
  assert(!$("modal").open)
  assert.equal(s.focus().call,"SIM303")
  assert($("timing").textContent.includes("13 s older")&&$("timing").textContent.includes("39.0 s"))
  assert($("reply-status").textContent.includes("5 of 5"))
  await $("reply-back").onclick()
  assert.equal(s.focus().call,"SIM303")
  assert.equal($("support").textContent,"Reported")
  assert($("timing").textContent.includes("New to this reply"))
  await $("reply-next").onclick()
  assert.equal(s.focus().call,"SIM303")
  $("reply-info").click()
  await $("reply-prev-detail").onclick()
  assert.equal(stats()["New to this reply"],"4")
  assert.equal(doc.activeElement,$("reply-prev-detail"))
  await $("reply-prev-detail").onclick()
  assert.equal(s.clock(),first+40)
  assert.equal(stats()["Present now"],"0")
  assert.equal(stats()["Missing now"],"4")
  assert.equal(s.focus().call,"SIM303")
  assert.equal($("support").textContent,"No position")
  assert(!$("reply-older"))
  assert.equal(stats()["Median position age"],"—")
  assert.equal(s.onscreen().length,0)
  assert.equal($("area").textContent,"Empty response")
  assert($("dialog-body").textContent.includes("No eligible reports"))
  await $("reply-next-detail").onclick()
  assert.equal($("capture-picker").value,String(first+60))
  $("dismiss").click()
  s.seek(first+40.5)
  assert.equal($("capture-picker").value,"")
  assert($("reply-info").disabled&&$("count").textContent.startsWith("Simulated timeline"))
  await $("reply-back").onclick()
  assert.equal(s.clock(),first+40)
  assert.equal(s.onscreen().length,0)
  s.seek(first+40.5)
  assert.notEqual($("area").textContent,"Empty response")
  await $("reply-next").onclick()
  assert.equal(s.clock(),first+60)
  assert.equal(s.onscreen().length,4)
  await $("reply-back").onclick()
  await $("reply-back").onclick()
  await $("reply-back").onclick()
  assert.equal(s.clock(),first)
  assert($("reply-back").disabled&&!$("reply-next").disabled)
  $("reply-info").click()
  assert($("reply-prev-detail").disabled)
  assert.equal(Object.keys(stats()).length,2)
  assert($("dialog-body").textContent.includes("no earlier reply"))
  $("dismiss").click()
  console.log("PASS · five simulated replies, position age, missing and late reports, exact steps and interpolated timeline")
}
;(async()=>{
  const s=await done
  if(onlyReplies){
    await exerciseReplies(s,true)
    const check=require("./capture-index.cjs")
    await check(check.fixture(),s,$)
    assert($("reply-current").textContent.includes(".375 UTC"))
    assert.equal($("area").textContent,"Empty response")
    await savedReplies(s)
    assert(!errors.length)
    await win.happyDOM.abort()
    return
  }
  assert.equal(win.SKY_START,undefined)
  const size=s.onscreen().length
  console.log("Collection",source.data.summary.source.kind,"in view",size)
  assert(size>0);assert(s.focus());assert($("profile"))
  for(const [w,h] of [[1440,900],[768,1024],[390,844]]){
    width=w;height=h;context.innerWidth=w;s.draw()
    assert(s.onscreen().some(x=>x.f.id===s.focus().id))
    save("chart","-"+w)
  }
  width=1440;height=900;s.draw()
  save("profile");save("density")
  const map=vm.runInContext("SkyMap",context)
  const p=[0,0,179.999,2000,200,359,0,2100,false],b=[5,0,-179.999,3000,220,1,0,3100,false]
  const mid=map.position([p,b],2.5)
  assert(!mid.exact);assert(Math.abs(Math.abs(mid.p[2])-180)<1e-4);assert.equal(mid.p[5],0)
  assert.equal(map.position([p,[85,...b.slice(1)]],4),null)
  assert.equal(map.position([p,b],-1),null)
  const record={id:4,points:[p,b]}
  assert.equal(map.atCursor(record,2.5,false,new Map()),null)
  assert.equal(map.atCursor(record,2.5,false,new Map([[4,5.1]])),null)
  assert.equal(map.atCursor(record,82,false,new Map([[4,5]])).reportAge,77)
  assert.equal(map.atCursor(record,82,false),null)
  assert.equal(map.atCursor(record,2.5,false).exact,false)
  assert($("capture-picker").hidden)
  if(source.data.summary.source.kind==="demo")await replayArrival(s)
  const chosen=s.focus().call
  input($('query'),chosen)
  await wait(25)
  assert($('matches').textContent.includes(chosen))
  const row=[...$('matches').querySelectorAll('button')].find(b=>b.textContent.includes(chosen))
  row.click();await wait(25);assert.equal(s.focus().call,chosen)
  assert($("matches").hidden)
  $("jump-track").click();await wait(100);assert.equal($("support").textContent,"Observed")
  $("follow").click();assert.equal(Number($('seek').min),s.focus().t0)
  assert.equal(s.onscreen().length,1)
  if(source.data.summary.source.kind==='demo'){
    assert($('gap'));$('gap').click()
    assert.equal(s.onscreen().length,0)
    assert($("timing").textContent.includes("110 s"))
    assert($("arrival-open").hidden)
    assert($("count").textContent.includes("No position"))
    $("gap").click()
    assert.equal($("support").textContent,"Observed")
    assert.equal(s.onscreen().length,1)
    $("jump-track").click()
  }
  $("follow").click()
  if(source.data.summary.source.kind==='demo'){
    const setUTC=value=>{$("time").value=value;$("time").onchange({target:$("time")})}
    setUTC("16:17:30")
    assert.equal(new Date(1000*s.clock()).toISOString().slice(11,19),"16:17:30")
    assert.equal($("support").textContent,"No position")
    const gap=s.clock()
    setUTC("28:25:59");assert.equal(s.clock(),gap)
    setUTC("161605");assert.equal(s.clock(),gap-85)
    assert.equal($("support").textContent,"Interpolated")
    $("jump-track").click();await wait(100)
  }
  const t=s.clock();$("next").click();await wait(140)
  assert(Math.abs(s.clock()-Math.min(t+60,source.data.summary.t1))<.1)
  $("back").click();await wait(140)
  input($("seek"),String((s.focus().t0+s.focus().t1)/2));await wait(100)
  const start=s.clock()
  $("play").click();advance(1000);advance(1090);await wait(10);advance(1180);$("play").click();assert(s.clock()>start,JSON.stringify({start,after:s.clock()}))
  const oldWidth=s.view.width;$("zoom-in").click();assert(s.view.width<oldWidth)
  $("world").click();await wait(100);assert.equal(s.view.width,360);save("chart","-world")
  $("recenter").click();await wait(60)
  $("show-all").click();assert(!$("fleet").hidden)
  input($("filter"),"zz-nothing");assert($("fleet-result").textContent.includes("No aircraft"))
  input($("filter"),"")
  doc.querySelector('[data-view=sources]').click();assert($("inventory").textContent.includes("Reports"))
  if(source.report?.archive_check)assert($("inventory").textContent.includes("46,716,427"))
  doc.querySelector('[data-view=study]').click()
  if(source.report){
    assert($("research").textContent.includes("AircraftWitness"))
    assert($("study-jump").textContent.includes("Sessions"))
    if(source.report.tournament){
      const d=source.report.tournament
      $("show-bench").click()
      assert(!$("study-bench").hidden&&$("study-pitch").hidden)
      assert.equal($("bench-score").textContent,"55.51%")
      assert.equal($("bench-base").textContent,"53.36%")
      assert($("bench-variation").textContent.includes("Omit Z01")&&$("bench-variation").textContent.includes("12 recordings"))
      assert($("bench-impact").textContent.includes("Pitch leads"))
      assert.equal($("bench-omit").textContent,"Without Z01")
      assert.equal($("bench-null").textContent,"1.61%")
      assert($("bench-caption").textContent.includes("200,692,440"))
      assert($("bench-risk").textContent.includes("60.68%"))
      assert($("bench-strict").textContent.includes("18.37%"))
      assert($("bench-time").textContent.includes("16.3×")&&$("bench-time").textContent.includes("11.0×"))
      assert.equal($("bench-ranks").querySelectorAll("tbody tr").length,6)
      assert($("bench-fit-body").textContent.includes("54.2 / 164.1"))
      assert($("bench-fit-body").textContent.includes("34.4 / 88.4")&&$("bench-fit-body").textContent.includes("20 / 24"))
      assert.equal($("bench-days").querySelectorAll("tbody tr").length,6)
      let combinations=0
      for(const [count,cases] of Object.entries(d.sizes)){
        $("bench-size").value=count
        for(const [method,summary] of Object.entries(cases.scores)){
          $("bench-method").value=method
          for(const metric of ["flight","joint"]){
            $("bench-metric").value=metric
            $("bench-metric").onchange()
            const correct=summary[metric==="joint"?2:1]
            assert.equal($("bench-score").textContent,(100*correct/cases.tests).toFixed(2)+"%")
            combinations++
          }
        }
      }
      assert.equal(combinations,60)
      $("bench-size").value="5";$("bench-method").value="direction";$("bench-size").onchange()
      $("bench-pixels").onclick({clientX:480,clientY:210})
      assert.equal($("bench-signal").value,"39")
      assert.equal($("bench-offset").value,"30")
      assert($("bench-next").disabled)
      $("bench-prev").click();assert.equal($("bench-signal").value,"38")
      $("bench-next").click();assert.equal($("bench-signal").value,"39")
      $("bench-pixels").onclick({clientX:0,clientY:0})
      assert.equal($("bench-offset").value,"-30")
      assert($("bench-prev").disabled)
      for(let i=-30;i<=30;i++){
        $("bench-offset").value=String(i);$("bench-offset").oninput()
        assert($("bench-offset").getAttribute("aria-valuetext").endsWith(Math.abs(i)+" seconds"))
        assert($("bench-why").textContent.includes("%"))
      }
      const unsupported=d.matrix.direction.findIndex(row=>row.includes(-1))
      assert(unsupported>=0)
      $("bench-signal").value=String(unsupported)
      $("bench-offset").value=String(d.matrix.direction[unsupported].indexOf(-1)-30)
      $("bench-signal").onchange()
      assert($("bench-detail").textContent.includes("Unsupported"))
      const ledger=$("bench-ledger").parentElement
      ledger.open=true;ledger.ontoggle()
      assert.equal($("bench-ledger").querySelectorAll("tbody tr").length,40)
      const last=$("bench-detail").textContent
      win.dispatchEvent(new win.Event("resize"))
      assert(!$("study-bench").hidden&&ledger.open)
      assert.equal($("bench-detail").textContent,last)
      assert($("bench-pixels").getAttribute("aria-label").includes("Unsupported"))
      ledger.open=false;ledger.ontoggle()
      assert(!$("bench-ledger").children.length)
      $("bench-swap").click()
      assert(!$("study-exchange").hidden&&$("study-bench").hidden)
      assert.equal($("exchange-rate").textContent,"88.24%")
      assert($("exchange-retrieval").textContent.includes("2 of 18"))
      const display=v=>(100*(v[0]+v[1]/2)/(v[0]+v[1]+v[2])).toFixed(2)+"%"
      let countPairs=0,links=0
      for(const group of ["new","discovery"]){
        const q=source.report.specificity[group]
        $("exchange-cohort").value=group;$("exchange-cohort").onchange()
        for(const [k,method] of ["marginal","coherent","absolute","log"].entries()){
          $("exchange-rule").value=String(k);$("exchange-rule").onchange()
          assert.equal($("exchange-rate").textContent,display(q.methods[method].all))
          assert.equal($("exchange-subset").textContent,display(q.methods[method].disjoint))
          $("exchange-all").click()
          assert(!$("lineup-panel").hidden&&$("exchange-panel").hidden)
          assert.equal($("lineup-hits").textContent,(group==="new"?[4,1,7,7]:[4,10,2,12])[k]+" of "+q.n)
          $("lineup-all").open=true;$("lineup-all").ontoggle()
          const cells=()=>[...$("lineup-ledger").querySelectorAll("tbody tr")].map(r=>[...r.children].map(c=>c.textContent))
          const baseline=cells()
          assert.equal(baseline.length,q.n)
          const best=baseline.reduce((z,row,i)=>z+q.matrix[i][q.seeds.indexOf(Number(row[1]))][k],0)
          if(!$("lineup-wrong").disabled){
            $("lineup-wrong").click()
            assert($("lineup-status").classList.contains("wrong")&&$("lineup-drop").disabled)
            assert($("lineup-stability").textContent.includes((q.n-1)**2+" of"))
          }
          $("lineup-fragile").click()
          $("lineup-drop").click()
          assert.equal(cells().filter(row=>row[2]==="—").length,1)
          $("lineup-drop").click()
          assert.deepEqual(cells(),baseline)
          for(let r=0;r<q.n;r++){
            $("lineup-pick").value=String(r);$("lineup-pick").onchange()
            $("lineup-ban").click()
            const forced=cells()
            assert.notEqual(forced[r][1],forced[r][2])
            assert($("lineup-current").textContent.includes(forced[r][2]))
            assert.equal($("lineup-current").classList.contains("wrong"),forced[r][3]==="No")
            assert.equal(new Set(forced.map(v=>v[2])).size,q.n)
            const total=forced.reduce((z,row,i)=>z+q.matrix[i][q.seeds.indexOf(Number(row[2]))][k],0)
            assert(total<best)
            assert($("lineup-effect").textContent.includes(((best-total)/1e6).toFixed(6)))
            links++
          }
          $("lineup-ban").click()
          assert.equal($("lineup-current").textContent,"")
          $("lineup-all").open=false;$("lineup-all").ontoggle()
          $("exchange-two").click()
          assert($("lineup-panel").hidden&&!$("exchange-panel").hidden)
          assert.equal($("exchange-fail").disabled,q.methods[method].all[2]===0)
          if(!$("exchange-fail").disabled){
            $("exchange-fail").click()
            assert($("exchange-verdict").classList.contains("wrong"))
          }
          if(!$("exchange-change").disabled){
            $("exchange-change").click()
            const i=Number($("exchange-a").value),j=Number($("exchange-b").value)
            const v=q.margins.find(([a,b])=>a===Math.min(i,j)&&b===Math.max(i,j))[2]
            assert.notEqual(Math.sign(v[0]),Math.sign(v[1]))
          }
        }
        const ledger=$("exchange-ledger").parentElement
        ledger.open=true;ledger.ontoggle()
        const rows=$("exchange-ledger").querySelectorAll("tbody tr")
        assert.equal(rows.length,q.pairs)
        countPairs+=rows.length
        for(const [index,[i,j,v]] of q.margins.entries()){
          const row=rows[index]
          assert.equal(row.children[0].textContent,String(q.seeds[i]))
          assert.equal(row.children[1].textContent,String(q.seeds[j]))
          assert.equal(row.children[4].textContent,v[3]>0?"Original":v[3]<0?"Exchanged":"Tie")
        }
        ledger.open=false;ledger.ontoggle()
        $("exchange-cells").onclick({clientX:480,clientY:0})
        assert.equal($("exchange-a").value,"0")
        assert.equal($("exchange-b").value,String(q.n-1))
        $("exchange-b").value="0";$("exchange-b").onchange()
        assert.notEqual($("exchange-a").value,$("exchange-b").value)
        const reading=$("exchange-reading").textContent
        win.dispatchEvent(new win.Event("resize"))
        assert(!$("study-exchange").hidden&&$("exchange-reading").textContent===reading)
      }
      assert.equal(links,164)
      console.log("PASS · all",links,"simulated links, scores after a ban, deleted pairs, alternative tables and restoration")
      assert.equal(countPairs,406)
      console.log("PASS ·",countPairs,"distinct pair comparisons across two cohorts, both directions, all rules and failure shortcuts")
      $("show-pitch").click()
      console.log("PASS · 60 ranking views, 61 clock settings, 40-row text table, supported and unsupported cases, selection on resize")
    }
    if(source.report.allowance){
      assert.equal($("pitch-strips").querySelectorAll("i").length,120)
      assert($("pitch-conclusion").textContent.includes("23 of the 35"))
      assert($("pitch-conclusion").textContent.includes("5 of 35"))
      for(const value of [25,50,100,200,500]){
        $("pitch-budget").value=String(value)
        for(const seconds of [8,16,24]){
          $("pitch-length").value=String(seconds)
          $("pitch-length").onchange()
          const x=source.report.allowance.total.settings[String(value*100)]
          assert($("pitch-conclusion").textContent.includes(x[String(seconds)]+" of the 35"))
          assert($("pitch-decision").textContent.includes(x.wrong.toLocaleString("en-US")))
        }
      }
      $("pitch-id").value="2";$("pitch-id").onchange()
      assert($("pitch-detail").textContent.includes("Z03")&&$("pitch-detail").textContent.includes("unavailable"))
      $("show-learn").click()
      assert($("study-pitch").hidden&&!$("study-learn").hidden)
      assert.equal($("learn-rows").children.length,6)
      assert($("learn-control").textContent.includes("1,196"))
      for(const [key,day] of Object.entries(source.report.learning.days)){
        $("learn-day").value=key;$("learn-day").onchange()
        assert($("learn-overview").textContent.includes(day.queries.toLocaleString("en-US")))
        assert($("learn-rows").textContent.includes(day.methods.full.conditional.toFixed(3)))
      }
      if(source.report.spectrum){
        $("study-jump").value="spectrum-method";$("study-jump").onchange()
        assert(!$("study-spectrum").hidden)
        assert($("spectrum-summary").textContent.includes("11,725"))
        const chart=$("spectrum-days")
        assert.equal(chart.children.length,6)
        chart.children[0].click();assert.equal($("spectrum-group").value,"B1")
        assert($("spectrum-summary").textContent.includes("512 gained and 87 lost"))
        chart.children[0].click();assert.equal($("spectrum-group").value,"total")
        $("spectrum-method").value="combined";$("spectrum-method").onchange()
        assert($("spectrum-summary").textContent.includes("0 gained and 0 lost"))
        $("spectrum-group").value="below";$("spectrum-group").onchange()
        assert($("spectrum-summary").textContent.includes("18,432"))
        assert.equal($("spectrum-rows").children.length,7)
      }
      $("study-jump").value="finite-setting";$("study-jump").onchange()
      assert(!$("study-finite").hidden&&$("study-learn").hidden)
      assert($("finite-note").textContent.includes("701, 702"))
      $("finite-setting").value="50";$("finite-setting").onchange()
      assert($("finite-miss").textContent.includes("lost 6"))
      if(source.report.enclosure){
        assert($("finite-fine").textContent.includes("recovered 3 of the 6"))
        assert($("finite-outer").textContent.includes("675"))
        $("finite-setting").value="500";$("finite-setting").onchange()
        assert($("finite-controls").textContent.includes("including 2 narrow"))
        if(source.report.continuous){
          $("finite-setting").value="50";$("finite-setting").onchange()
          assert($("finite-meaning").textContent.includes("witness in 6"))
          assert.equal($("finite-outcomes").querySelector("strong").textContent,"3")
          $("finite-setting").value="200";$("finite-setting").onchange()
          assert($("finite-warning").textContent.includes("104, 111, 705"))
          if(source.report.radius){
            assert(!$("finite-disc").hidden&&$("disc-result").textContent.includes("12 remained unresolved"))
            assert.equal($("disc-rows").querySelectorAll("tbody tr").length,12)
            assert($("disc-rows").textContent.includes("39.4 m"))
            assert($("disc-rows").textContent.includes("280.5 m"))
            if(source.report.projection){
              $("study-jump").value="proof-set";$("study-jump").onchange()
              const buttons=()=>$("proof-scenes").querySelectorAll("button")
              assert(!$("study-cases").hidden&&buttons().length===12)
              assert($("proof-condition").textContent.includes("705")&&$("proof-earlier").textContent.includes("39.4 m"))
              assert.equal($("proof-title").textContent,"No compatible fit")
              $("proof-111").click()
              assert.equal(buttons().length,24)
              assert($("proof-meaning").textContent.includes("different virtual recorders"))
              assert.equal($("proof-set").value,"swapped-200")
              buttons()[10].dispatchEvent(new win.KeyboardEvent("keydown",{key:"ArrowRight",bubbles:true}))
              assert($("proof-condition").textContent.includes("112"))
              assert.equal(doc.activeElement,buttons()[11])
              let count=0
              for(const option of $("proof-set").querySelectorAll("option")){
                if(option.value==="all-open")continue
                $("proof-set").value=option.value;$("proof-set").onchange()
                for(const button of buttons()){
                  button.click()
                  assert.equal(button.getAttribute("aria-checked"),"true")
                  assert($("proof-meaning").textContent.length>30&&$("proof-work").textContent)
                  const common=button.dataset.result==="bounded"&&!option.value.startsWith("swapped")
                  assert.equal(!$("proof-truth").hidden,common)
                  assert.equal($("proof-truth").textContent.includes("virtual recorder"),common)
                  count++
                }
              }
              assert.equal(count,480)
              $("proof-705").click()
              assert.equal(buttons().length,12)
              win.dispatchEvent(new win.Event("resize"))
              assert(!$("study-cases").hidden&&$("proof-condition").textContent.includes("705"))
              $("show-finite").click()
              console.log("PASS · every simulation, projection outcomes, false precision and keyboard navigation")
            }
          }
        }
      }
      if(source.report.choice){
        $("study-jump").value="choice-policy";$("study-jump").onchange()
        assert(!$("study-choice").hidden&&$("study-finite").hidden)
        assert.equal($("choice-policy").value,"separate")
        for(const d of ["6","0","30"])for(const g of ["forecast","updated"]){
          $("choice-delay").value=d;$("choice-model").value=g
          const info=source.report.choice.total[d][g]
          for(const p of Object.keys(info.policies)){
            $("choice-policy").value=p;$("choice-policy").onchange()
            assert.equal($("choice-rows").children.length,8)
            assert.equal($("choice-counts").querySelector("strong").textContent,String(info.policies[p].answers))
            assert($("choice-meaning").textContent.includes(info.bound.tested+" combinations"))
          }
          const buttons=$("choice-day").children
          assert.equal(buttons.length,32)
          buttons[31].click()
          assert($("choice-inspected").textContent.includes("23:15–24:00 UTC"))
          assert.equal($("choice-window").value,"31")
          buttons[31].onkeydown({key:"Home",preventDefault(){}})
          assert.equal($("choice-window").value,"0")
          assert.equal(buttons[0].tabIndex,0)
          $("choice-window").value="7";$("choice-window").onchange()
          assert.equal(buttons[7].getAttribute("aria-pressed"),"true")
        }
        console.log("PASS · 32 chronological windows, 48 policy comparisons, hindsight counts and keyboard inspection")
      }
      if(source.report.allocation){
        $("study-jump").value="assign-measure";$("study-jump").onchange()
        const d=source.report.allocation.histograms,buttons=$("assign-day").children
        assert.equal(buttons.length,32)
        const summary=()=>$("assign-count").querySelector("strong").textContent
        for(const [key,h] of Object.entries(d)){
          $("assign-measure").value=key;$("assign-measure").onchange()
          assert.equal(summary(),String(h.observed))
          assert.equal($("assign-values").children.length,h.high-h.low+1)
          assert($("assign-caption").textContent.includes(BigInt(h.n).toLocaleString("en-US")))
          for(let j=0;j<31;j+=5){
            buttons[j].click();buttons[j+1].click()
            let count=h.observed
            for(const k of [j,j+1])count+=Number(h.windows[k][(j+j+1-k)%4])-Number(h.windows[k][k%4])
            assert.equal(summary(),String(count))
            $("assign-reset").click()
            assert.equal(summary(),String(h.observed))
          }
          buttons[0].onkeydown({key:"End",preventDefault(){}})
          assert.equal($("inspect-window").value,"31")
          assert.equal(doc.activeElement,buttons[31])
          buttons[31].click();buttons[31].click()
          assert($("assign-feedback").textContent.includes("cleared"))
        }
        console.log("PASS · four crossed outcomes, exact schedule counts, swap and keyboard")
      }
      $("show-pitch").click()
      assert(!$("study-pitch").hidden)
      console.log("PASS · measured and constructed pitch, held-out days, missing paths and narrow simulated errors")
    }
    assert($("study-paper").getAttribute("href").endsWith("Skyharmonic.pdf"))
    $("study-jump").value="case-set";$("study-jump").onchange()
    assert.equal($("study-jump").value,"")
    $("study-top").click();assert.equal($("study").scrollTop,0)
    if(source.report.demo){
      save("spectro");save("regions","-1")
      $("combined").click();save("regions","-2");assert($("combined").disabled)
      $("overlay").click();$("first-pass").click()
      if(source.report.sessions){
        assert($("case-result").textContent.includes("V01"))
        assert($("match-caption").textContent.includes("12 of 20"))
        $("match-rate").value="0";$("match-rate").onchange()
        assert($("match-caption").textContent.includes("4 of 20"))
        assert($("match-rows").textContent.includes("Geometry"))
        assert($("research").textContent.includes("14,349"))
        if(source.report.prediction){
          assert($("study-jump").textContent.includes("Flight and clock"))
          assert.equal($("predict-clock").value,"30")
          for(const k of ["0","30"]){
            $("predict-clock").value=k;$("predict-clock").onchange()
            const report=source.report.prediction[k]
            assert.equal($("order-days").children.length,6)
            assert($("order-limit").textContent.includes("one recording"))
            assert($("order-bars").textContent.includes(report.ordered.forced.toFixed(1)+"%"))
            assert($("predict-bars").textContent.includes(report.ranking_percent.reversed.toFixed(1)+"%"))
            assert($("predict-controls").textContent.includes("13,185"))
            assert($("order-timing").textContent.includes(k==="30"?"27 / 40":"35 / 40"))
          }
          console.log("PASS · held middle, ordered and reversed pitch, day breakdown and clock recovery")
        }
        if(source.report.pairing){
          const data=source.report.pairing,ex=data.example
          assert($("study-jump").textContent.includes("Place and time"))
          assert($("pairs-study").textContent.includes("4,902 combinations"))
          assert($("pairs-study").textContent.includes("238 combinations"))
          assert($("pairs-study").textContent.includes("86.1%"))
          for(const j of [0,12,28,37,56]){
            $("pairs-clock").value=String(ex.lo+j);$("pairs-clock").oninput()
            const count=ex.pairs.filter(p=>p[1]===j).length
            assert($("pairs-read").textContent.includes(", "+count+" of the 86"))
          }
          for(const k of ["101","701"]){
            $("pairs-set").value=k;$("pairs-set").onchange()
            const controls=data.groups[k].swapped
            assert($("pairs-results").textContent.includes("accepted "+controls.answered+" of those swaps."))
            assert($("pairs-results").textContent.includes("in "+controls.qualified+" of 12 cases"))
          }
          const pixels=id=>canvases.get($(id)).toBuffer("image/png")
          assert(!pixels("pair-product").equals(pixels("pair-observed")))
          assert($("pairs-study").querySelector('a[href$="#pair-check"]'))
          assert($("pairs-study").querySelector('a[href$="#swap"]'))
          assert($("pairs-study").querySelector('a[href$="#mirror"]'))
          console.log("PASS · separate and paired heatmaps, clock slices, two simulation cohorts and controls")
        }
        if(source.report.recordings){
          const wave=source.report.recordings
          assert.equal($("wave-bars").querySelectorAll("i").length,6)
          assert.equal($("wave-clock").value,"30")
          for(const k of ["0","30"]){
            $("wave-clock").value=k;$("wave-clock").onchange()
            assert($("wave-bars").textContent.includes((wave.by_clock[k].rates.spectrum*100).toFixed(1)+"%"))
            assert($("wave-control").textContent.includes("20,480"))
          }
        }
        if(source.report.event){
          assert($("event-rows").textContent.includes("77.7%"))
          assert($("event-gain").textContent.includes("51.2 percentage points"))
          $("event-clock").value="0";$("event-clock").onchange()
          assert($("event-rows").textContent.includes("85.8%"))
          assert($("event-gain").textContent.includes("21.9 percentage points"))
          assert.equal($("event-rows").querySelectorAll("i").length,7)
        }
        $("case-next").click();assert($("case-result").textContent.includes("V02"))
        $("case-next").click();$("case-next").click()
        assert($("case-result").textContent.includes("no eligible pass"))
        $("case-prev").click();assert.equal($("case-id").value,"2")
        for(const [kind,count] of [["D",12],["A",25],["V",20],...(source.report.background?[["G",32],["L",32]]:[])]){
          $("case-set").value=kind;$("case-set").onchange()
          assert.equal($("case-id").querySelectorAll("option").length,count)
          assert($("case-result").textContent.includes((kind==="L"?"G":kind)+"01"))
          assert($("case-prev").disabled)
        }
      }
    }
  }
  $("help").click();assert($("modal").open);$("dismiss").click();assert(!$("modal").open)
  $("live").click();assert($("modal").open)
  input($("hub-code"),"x-x");assert($("connect").disabled)
  input($("hub-code"),"JFK");assert(!$("connect").disabled)
  $("auto-check").checked=false
  await $("connect").onclick()
  assert($("notice").textContent.includes("unavailable"))
  assert(!$("auto-check").checked)
  assert.equal($("archive").getAttribute("aria-pressed"),"true")
  assert($("modal").open);assert($("snapshot-link").getAttribute("href").startsWith("https://api.adsb.lol/v2/point/"))
  async function importJSON(data){
    const field=$("snapshot-file")
    Object.defineProperty(field,"files",{value:[{size:data.length,text:async()=>data}],configurable:true})
    await field.onchange()
  }
  await importJSON("invalid json")
  assert(!$("feed-error").hidden)
  assert($("modal").open)
  const saved=JSON.stringify({now:1750000000,ac:[]})
  await importJSON(saved)
  assert.equal($("live").getAttribute("aria-pressed"),"true")
  assert($("live-summary").textContent.includes("Saved"))
  assert($("live-summary").textContent.includes("0 eligible of 0"))
  $("archive").click();await wait(100)
  $("live").click()
  input($("snapshot-text"),"{}")
  assert($("use-text").disabled&&$("snapshot-text").getAttribute("aria-invalid")==="true")
  assert($("snapshot-open").disabled&&$("connect").disabled)
  $("snapshot-clear").click()
  assert(!$("snapshot-open").disabled&&!$("connect").disabled)
  input($("snapshot-text"),saved)
  assert($("snapshot-preview").textContent.includes("0 reports"))
  assert(!$("use-text").disabled)
  await $("use-text").onclick()
  assert($("live-summary").textContent.includes("Saved"))
  assert.equal($("snapshot-text").value,"")
  $("archive").click();await wait(100)
  if(fixtureDir)for(const which of ["hub01","hub02","hub03"]){
    const path=fixturePath(which)
    if(existsSync(path)){
      const raw=JSON.parse(readFileSync(path))
      const data=s.normalise(raw)
      assert.equal(data.stats.eligible,({hub01:18,hub02:19,hub03:122})[which])
      $("live").click()
      await importJSON(JSON.stringify(raw))
      assert.equal($("live").getAttribute("aria-pressed"),"true")
      assert($("live-summary").textContent.includes("Saved"))
      assert($("live-summary").textContent.includes(data.stats.eligible+" eligible of "+data.stats.reported))
      assert(s.onscreen().length>0)
      assert(s.focus())
      $("archive").click();await wait(100)
      assert.equal($("archive").getAttribute("aria-pressed"),"true")
    }
  }
  // Direct multi-JSON import exercises the Pages fallback with no server.
  const lastArchive=$("day").value
  const sample={hex:"a12345",type:"adsb_icao",flight:"UAL42",r:"DEMO",t:"B738",
    lat:40.7,lon:-74,alt_baro:32000,seen_pos:.25,gs:400,track:359}
  const reply=(now,ac=[sample])=>JSON.stringify({now,ac})
  const epoch=1750032000
  // Simulate replies on the application’s actual live control path. Delay
  // position time independently of provider time. No real request is made.
  {
    const originalFetch=context.fetch,originalTimeout=context.setTimeout
    let now=Math.ceil(Date.now()/1000)+60,raw,requests=0
    const post=(seen,extra={})=>{raw={now,ac:[{...sample,seen_pos:seen,...extra}]}}
    const refresh=async(seen,extra={})=>{now+=20;post(seen,extra);await $("refresh").onclick()}
    context.Date=class extends Date{static now(){return now*1000}}
    context.setTimeout=(fn,d,...args)=>d===20000?0:originalTimeout(fn,d,...args)
    context.fetch=async (url,options)=>{
      assert(url.startsWith("https://api.adsb.lol/v2/point/")&&url.endsWith("/80"))
      assert.equal(options.credentials,"omit");assert.equal(options.referrerPolicy,"no-referrer")
      requests++
      return {ok:true,json:async()=>raw}
    }
    post(.5)
    $("live").click();input($("hub-code"),"JFK")
    $("auto-check").checked=true;await $("connect").onclick()
    assert.equal(requests,1)
    assert($("live-summary").textContent.includes("Median position age 0.5 s at feed time"))
    assert($("timing").textContent.includes("Age now")&&$("timing").textContent.includes("Age in snapshot"))
    assert.equal($("hear-name").textContent,"Hear live")
    await refresh(.5,{lat:40.71})
    assert.equal(s.focus().points.length,2)
    await refresh(20.5,{lat:40.711})
    assert.equal(s.focus().points.length,2)
    assert.equal(s.focus().points.at(-1)[1],40.711)
    await refresh(43)
    assert.equal(s.focus().points.length,2)
    assert(s.focus().points.every(p=>p[0]<=now-43))
    assert($("timing").textContent.includes("predates")&&$("hear-name").textContent==="Hear flight")
    await refresh(63)
    assert(s.focus().outOfOrder)
    await refresh(1)
    assert($("hear-name").textContent==="Hear live"&&!s.focus().outOfOrder)
    await refresh(49)
    assert($("timing").textContent.includes("predates"))
    await refresh(35)
    assert.equal($("hear-name").textContent,"Hear live")
    now+=26;assert(heartbeat.length>0);heartbeat.forEach(fn=>fn())
    assert.equal($("hear-name").textContent,"Hear flight")
    assert($("timing").textContent.includes("stale")&&$("live-summary").textContent.includes("Live"))
    now+=36;heartbeat.forEach(fn=>fn())
    assert($("live-summary").textContent.includes("Stale"))
    assert($("auto").getAttribute("aria-pressed")==="false")
    assert.equal(requests,8)
    $("archive").click();await wait(120)
    context.fetch=originalFetch;context.setTimeout=originalTimeout;delete context.Date
    console.log("PASS · live refresh events, corrected position, late reports, stale position before stale feed and live sound cutoff")
  }
  async function multiple(values){
    const field=$("snapshot-file")
    const files=values.map(v=>({size:v.length,text:async()=>v}))
    Object.defineProperty(field,"files",{value:files,configurable:true})
    await field.onchange()
  }
  $("live").click()
  assert($("snapshot-file").multiple)
  await multiple([reply(epoch),reply(epoch)])
  assert($("modal").open&&$("feed-error").textContent.includes("different response times"))
  await multiple([reply(epoch),reply(epoch,[])])
  assert($("modal").open&&$("feed-error").textContent.includes("disagree"))
  await multiple([reply(epoch),"invalid json"])
  assert($("modal").open&&$("day").value===lastArchive)
  await multiple([reply(epoch+10),reply(epoch+5,[]),reply(epoch-10)])
  assert(!$("modal").open&&$("day").value.startsWith("saved-"))
  const picker=$("capture-picker")
  const choose=async ts=>{picker.value=String(ts);await picker.onchange({target:picker})}
  assert.equal(s.clock(),epoch+10)
  assert.equal(s.onscreen().length,1)
  assert.equal($("support").textContent,"Reported")
  await choose(epoch+5)
  assert.equal(s.onscreen().length,0)
  assert.equal($("support").textContent,"No position")
  s.seek(epoch)
  assert.equal($("support").textContent,"Interpolated")
  await choose(epoch-10)
  assert.equal(s.onscreen().length,1)
  // Manual live fallback. Keep the original timestamp and reject the wrong airport.
  $("live").click()
  input($("snapshot-text"),reply(epoch+10))
  await $("snapshot-stage").onclick()
  assert(!$("snapshot-text").value&&$("snapshot-queue").textContent.includes("1 saved"))
  input($("hub-code"),"LHR")
  assert($("use-text").disabled&&$("snapshot-preview").textContent.includes("JFK"))
  input($("hub-code"),"JFK")
  input($("snapshot-text"),reply(epoch+10))
  await $("use-text").onclick()
  assert($("modal").open&&$("feed-error").textContent.includes("already saved"))
  input($("snapshot-text"),reply(epoch-86400))
  await $("snapshot-stage").onclick()
  assert($("feed-error").textContent.includes("24-hour"))
  input($("snapshot-text"),reply(epoch+5,[]))
  await $("snapshot-stage").onclick()
  input($("snapshot-text"),reply((epoch-10)*1000))
  assert($("use-text").textContent==="Open replay")
  await $("use-text").onclick()
  assert(!$("modal").open&&$("day").value.startsWith("saved-"))
  assert.deepEqual(Array.from(picker.querySelectorAll("option"),q=>q.value).filter(Boolean).map(Number).sort((a,b)=>a-b),[epoch-10,epoch+5,epoch+10])
  assert.equal(s.clock(),epoch+10)
  await choose(epoch+5)
  assert.equal(s.onscreen().length,0)
  await choose(epoch-10)
  assert.equal(s.onscreen().length,1)
  $("live").click()
  input($("snapshot-text"),reply(epoch+10))
  await $("snapshot-stage").onclick()
  $("dismiss").click();$("live").click()
  assert(!$("snapshot-queue").textContent&&$("use-text").disabled)
  $("dismiss").click()
  if(pairedReplyFiles){
    $("live").click()
    input($("snapshot-text"),readFileSync(fixturePath("hub02"),"utf8"))
    await $("snapshot-stage").onclick()
    input($("snapshot-text"),readFileSync(fixturePath("hub01"),"utf8"))
    await $("use-text").onclick()
    assert.equal(s.onscreen().length,19)
    await choose(picker.querySelectorAll("option")[1].value)
    assert.equal(s.onscreen().length,18)
    $("live").click()
    await multiple(["hub02","hub01"].map(k=>readFileSync(fixturePath(k),"utf8")))
    assert.equal(s.onscreen().length,19)
    await choose(picker.querySelectorAll("option")[1].value)
    assert.equal(s.onscreen().length,18)
  }
  await exerciseReplies(s)
  $("day").value=lastArchive
  await $("day").onchange({target:$("day")})
  assert($("capture-picker").hidden&&$("capture-tools").hidden)
  await savedReplies(s)
  if(process.env.SKY_DISK){
    const fs=require("node:fs")
    const file=await fs.openAsBlob(process.env.SKY_DISK)
    await s.addLocal(file)
    assert($("day").value.startsWith("disk-"))
    const selected=s.focus()
    assert(selected&&selected.n>2&&s.onscreen().length>0)
    const hits=await s.api("find",{q:selected.hex})
    assert(hits.some(x=>x.id===selected.id))
    const j=selected.points.findIndex((p,index)=>index&&map.canJoin(selected.points[index-1],p))
    assert(j>0)
    $("follow").click()
    await replayArrival(s,true)
    const first=selected.points[j-1],second=selected.points[j]
    s.seek(first[0]);assert.equal($("support").textContent,"Observed")
    s.seek((first[0]+second[0])/2);assert.equal($("support").textContent,"Interpolated")
    const before=s.clock()
    $("play").click();advance(1);advance(101);advance(201)
    assert(s.clock()>before)
    if($("play").getAttribute("aria-label")==="Pause")$("play").click()
    const didGap=!!$("gap")
    if(didGap){
      s.seek(first[0]);$("gap").click()
      assert.equal($("support").textContent,"No position")
      $("gap").click();assert.equal($("support").textContent,"Observed")
    }
    console.log("Indexed local UI verified",JSON.stringify({size:file.size,visible:s.onscreen().length,points:selected.n,gap:didGap,play:true}))
  }
  if(source.data.summary.source.kind==="demo"){
    // Exercise the real UI and timers with generated PCM and two provider-shaped
    // replies. This harness never opens a device or makes a network request.
    const scheduled=new Map(),callbacks=new Map()
    let counter=1,now=1800000000000,requests=0,opened=0,ended=0,physical=0
    const cables=[]
    const realClock=context.Date
    const clockDate=class extends Date {static now(){return now}}
    context.Date=clockDate
    context.setTimeout=(fn,delay)=>{
      if(delay===20000||delay===900000){
        const key="test-"+counter++;scheduled.set(key,{fn,delay});return key
      }
      return setTimeout(fn,delay)
    }
    context.clearTimeout=id=>scheduled.delete(id)||clearTimeout(id)
    context.requestAnimationFrame=fn=>{callbacks.set(counter,fn);return counter++}
    context.cancelAnimationFrame=id=>callbacks.delete(id)
    const runFrame=()=>{const tick=[...callbacks.values()];callbacks.clear();tick.forEach(f=>f(1000))}
    function fire(delay){
      const item=[...scheduled].find(([key,t])=>t.delay===delay)
      assert(item,"Missing timer "+delay)
      scheduled.delete(item[0]);now+=delay;item[1].fn()
    }
    const param=()=>({value:0,setTargetAtTime(v){assert(Number.isFinite(v));this.value=v}})
    const make=kind=>({kind,connect(n){cables.push([this.kind,n.kind])},disconnect(){},start(){},stop(){},
       gain:param(),pan:param(),frequency:param()})
    win.AudioContext=class {
      constructor(){this.currentTime=0;this.sampleRate=48000;this.destination={kind:"speakers"};opened++}
      resume(){return Promise.resolve()}
      close(){ended++;return Promise.resolve()}
      createGain(){return make("gain")}
      createMediaStreamSource(){return make("mic")}
      createOscillator(){return make("oscillator")}
      createStereoPanner(){return make("pan")}
      createBuffer(c,n,hz){assert.equal(c,2);assert.equal(n/hz,10);return {getChannelData:()=>new Float32Array(n)}}
      createBufferSource(){return make("sample")}
      createAnalyser(){return {...make("analyser"),frequencyBinCount:2048,getByteFrequencyData(buf){buf[32]=180}}}
    }
    Object.defineProperty(win,"isSecureContext",{value:true,configurable:true})
    let getAudio=()=>Promise.reject(Object.assign(new Error("denied"),{name:"NotAllowedError"}))
    Object.defineProperty(win.navigator,"mediaDevices",{configurable:true,value:{
      getUserMedia(opts){assert.equal(opts.audio,true);assert.equal(opts.video,false);physical++;return getAudio()}
    }})
    const fakeAir={...sample,lat:40.7,lon:-74,track:90,gs:370}
    const goLive=async()=>{
      $("live").click()
      input($("hub-code"),"London")
      assert($("quick-hubs").querySelectorAll("button").length>0)
      input($("hub-code"),"JFK")
      assert($("auto-check").checked)
      await $("connect").onclick()
    }
    context.fetch=async(url,extra)=>{
      assert(String(url).startsWith("https://api.adsb.lol/v2/point/"))
      assert.equal(extra.credentials,"omit")
      requests++
      return {ok:true,json:async()=>({now:now/1000,ac:[{...fakeAir,lon:requests===1?-74:-73.64}]})}
    }
    await goLive()
    assert.equal(requests,1)
    assert.equal($("auto").getAttribute("aria-pressed"),"true")
    assert.equal($("hear-name").textContent,"Hear live")
    await $("hear").onclick()
    runFrame();assert($("sound-note").textContent.includes("Approaching"))
    assert.equal(physical,0);assert(cables.some(x=>x[1]==="speakers"))
    fire(20000);await wait(90)
    assert.equal(requests,2);assert.equal(s.focus().points.length,2)
    assert($("sound-note").textContent.includes("Departing"))
    $("auto").click()
    assert.equal($("sound-strip").dataset.mode,"idle")
    assert.equal(scheduled.size,0)
    await $("hear").onclick();runFrame();assert($("sound-note").textContent.includes("Hz"))
    await $("hear").onclick();assert.equal(ended,opened)
    $("mic").click();assert.equal(physical,0)
    $("mic-back").click();assert.equal(physical,0)
    $("mic").click();$("mic-start").click();await wait(10)
    assert.equal(physical,1);assert.equal(opened,ended)
    assert($("notice").textContent.includes("denied"))
    let resolveMic,stops=0
    const track={stop(){stops++}}
    const stream={getAudioTracks:()=>[track],getTracks:()=>[track]}
    getAudio=()=>new Promise(resolve=>{resolveMic=resolve})
    $("mic").click();$("mic-start").click()
    assert.equal($("sound-strip").dataset.mode,"request")
    $("mic").click();resolveMic(stream);await wait(10)
    assert.equal(stops,1)
    getAudio=async()=>stream
    cables.length=0
    $("mic").click();$("mic-start").click();await wait(10)
    runFrame();assert.equal($("sound-strip").dataset.mode,"mic")
    assert($("sound-note").textContent.includes("375 Hz"))
    assert.deepEqual(cables,[["mic","analyser"]])
    assert($("hear").disabled)
    fire(900000);assert.equal(stops,2)
    $("mic").click();assert(!$("mic-audio").checked)
    $("mic-audio").checked=true
    $("mic-start").click();await wait(10)
    assert(cables.some(x=>x[1]==="speakers"))
    assert.equal($("sound-volume").max,"18")
    doc.querySelector('[data-view=sources]').click()
    assert.equal(stops,3);assert.equal(opened,ended)
    assert.equal(requests,2);assert.equal(callbacks.size,0)
    doc.querySelector('[data-view=explore]').click()
    $("auto").click()
    Object.defineProperty(doc,"hidden",{value:true,configurable:true})
    doc.dispatchEvent(new win.Event("visibilitychange"))
    assert.equal(scheduled.size,0)
    Object.defineProperty(doc,"hidden",{value:false,configurable:true})
    context.Date=realClock
    console.log("PASS · audio render, synthetic mic stop/denial/cancel, no feedback, refresh clock, retuning and privacy")
  }
  assert(!errors.length)
  console.log("PASS · search, selector, UTC entry, replay, gaps, map layers, filters, study, live failure, local snapshot and recovery")
  await win.happyDOM.abort()
})().catch(e=>{console.error(e);process.exitCode=1;win.happyDOM.abort()})
