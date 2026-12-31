// Exercise the shipped document with synthetic files only, including a real
// seekable traffic index built in the ignored project directory.
const fs=require("node:fs"),assert=require("node:assert/strict")
const {execFileSync}=require("node:child_process")
const {Window}=require(process.env.SKY_TEST_DOM||"happy-dom")
const {createCanvas}=require(process.env.SKY_TEST_CANVAS||"@napi-rs/canvas")
const html=fs.readFileSync("Skyharmonic-Match.html","utf8")
assert(html.includes("connect-src 'none'"))
const win=new Window({settings:{disableJavaScriptEvaluation:true,disableJavaScriptFileLoading:true,
  disableCSSFileLoading:true,disableIframePageLoading:true,enableFileSystemHttpRequests:false}})
const doc=win.document
doc.write(html);doc.close()
const $=id=>doc.getElementById(id)
const canvases=new Map()
let painted=0
let aircraft=[]
win.HTMLCanvasElement.prototype.getContext=function(){
 if(!canvases.has(this.id)){
   const surface=createCanvas(this.width,this.height)
   canvases.set(this.id,surface)
   if(this.id==="marker"){
     const ctx=surface.getContext("2d")
     // Capture the polygon vertices the renderer actually sent to the canvas.
     let vertices=[]
     for(const name of ["clearRect","beginPath","moveTo","lineTo","closePath"]){
       const draw=ctx[name].bind(ctx)
       ctx[name]=(...args)=>{
         if(name==="clearRect")aircraft=[]
         if(name==="beginPath")vertices=[]
         if(name==="moveTo"||name==="lineTo")vertices.push(args)
         if(name==="closePath"&&vertices.length>10)aircraft.push(vertices)
         return draw(...args)
       }
     }
   }
   if(this.id==="surface"){
     const ctx=surface.getContext("2d"),draw=ctx.fillRect.bind(ctx)
     ctx.fillRect=(x,y,w,h)=>{
       if(w===surface.width&&h===surface.height)painted=0
       else painted++
       draw(x,y,w,h)
     }
   }
 }
 return canvases.get(this.id).getContext("2d")
}
const code=Array.from(doc.querySelectorAll("script"),node=>node.textContent).join(";\n")
assert.equal(doc.querySelectorAll("script[src]").length,0)
assert(!/\b(fetch|localStorage|sessionStorage|indexedDB|getUserMedia|sendBeacon|XMLHttpRequest)\b/.test(code))
const Option=function(title,value){
 const element=doc.createElement("option")
 element.textContent=title;element.value=String(value);return element
}
const app=new Function("window","document","location","Option","cancelAnimationFrame",code+";return {M:SkyMatch,jobs:SkyJobs}")
const guided=process.argv.includes("--scenes")
const lesson=process.argv.includes("--studio")
const refinement=process.argv.includes("--refine")
const unheard=process.argv.includes("--unheard")
const turns=process.argv.includes("--turning")
const badClock=process.argv.includes("--clock-fault")
const reach=process.argv.includes("--reach"),trial=process.argv.includes("--cases")
const route={protocol:"file:",hash:trial?"#clock-cases":reach?"#reach":badClock?"#clock-fault":turns?"#turning":unheard?"#unheard":refinement?"#refine":lesson?"#twins":guided?"#pair-check":""}
const {M,jobs}=app(win,doc,route,Option,()=>{})
const navigate=hash=>{route.hash=hash;win.dispatchEvent(new win.Event("hashchange"))}
function input(id,files){Object.defineProperty($(id),"files",{value:files,configurable:true})}
function data(index=0){return bytes(M.examplePass(index).y)}
function bytes(y){
 const b=Buffer.alloc(44+y.length*2)
 b.write("RIFF");b.writeUInt32LE(b.length-8,4);b.write("WAVEfmt ",8);b.writeUInt32LE(16,16)
 b.writeUInt16LE(1,20);b.writeUInt16LE(1,22);b.writeUInt32LE(4096,24);b.writeUInt32LE(8192,28)
 b.writeUInt16LE(2,32);b.writeUInt16LE(16,34);b.write("data",36);b.writeUInt32LE(y.length*2,40)
 y.forEach((v,i)=>b.writeInt16LE(Math.round(v*32767),44+2*i))
 return b
}
async function wait(test){
 const start=Date.now()
 while(!test()){
   if(Date.now()-start>Number(process.env.SKY_UI_WAIT||240000)||$("state").className==="bad")throw Error($("state").textContent)
   await new Promise(r=>setTimeout(r,65))
 }
}
async function realDay(path){
 // Drive the application file controls with a virtual stationary receiver
 // and a real multi-hundred-megabyte archive. Do not load it into RAM.
 const {audio,area,tracks}=await require("./match.cjs").virtualReceiver(path)
 const archive=await fs.openAsBlob(path)
 for(const [index,signal] of [audio,M.example().y].entries()){
   input("audio",[new Blob([bytes(signal)])]);$("audio").onchange()
   input("archive",[archive])
   await $("archive").onchange()
   assert($("archive-note").textContent.includes("adsb.lol"))
   input("receipt",[new Blob(["simulation run only"])])
   $("permit").checked=true
   $("latitude").value=String(area.lat);$("longitude").value=String(area.lon)
   $("height").value=String(area.height)
   $("utc").value=new Date(area.utc*1000).toISOString().slice(0,19)
   $("setup").onsubmit({preventDefault(){}})
   await wait(()=>!$("results").hidden&&$("cancel").hidden)
   assert($("reveal").hidden)
   if(!index){
     assert($("no").hidden&&$("regions").children.length>0)
     assert($("checks-list").textContent.includes("of "+tracks.length+" paths"))
     const region=$("varea").textContent
     navigate("#unheard")
     assert.equal($("varea").textContent,region)
     assert(!$("unheard").open&&$("announce").textContent.includes("ignored"))
     await $("reach-open").onclick()
     assert($("reach").open&&$("reach-demo").hidden&&$("reach-steady").hidden)
     assert($("reach-origin").textContent.startsWith("Local recording"))
     assert($("reach-cover").textContent.endsWith("%"))
     $("reach-close").click()
     assert.equal($("varea").textContent,region)
     $("offset").value="4";$("offset").oninput()
     assert($("regions").children.length>0&&$("travel").textContent.includes("travel"))
   }else assert(!$("no").hidden&&!$("regions").children.length)
 }
 console.log("PASS · full-day archive via file controls, virtual flyover supported, unrelated waveform withheld")
}
;(async()=>{
 await wait(()=>!$("results").hidden&&!$("play").disabled&&$("cancel").hidden)
 if(process.argv.includes("--channels")){
   const {stereo}=require("./channels.cjs")
   const file=stereo(M.examplePass(0).y)
   const slice=file.slice.bind(file)
   let reads=0
   file.slice=(a,b)=>{reads++;return slice(a,b)}
   const select=()=>{
     input("audio",[file]);$("audio").onchange()
     input("receipt",[new Blob(["synthetic interface test"])])
   }
   select()
   await $("scan").onclick()
   assert.equal(reads,0)
   assert($("mix-review").hidden&&$("editor").hidden)
   $("permit").checked=true
   await $("scan").onclick()
   assert(reads>0&&$("editor").hidden&&!$("mix-review").hidden&&$("results").hidden)
   assert.equal(doc.activeElement,$("mix-review"))
   await $("mix-left").onclick()
   assert.equal($("sections").children.length,1)
   assert($("mix-review").hidden&&!$("editor").hidden&&$("source").textContent.includes("Left channel"))
   assert($("mix-reset").textContent.includes("clear cuts"))
   $("mix-reset").click()
   assert($("editor").hidden&&$("mix-used").hidden&&!$("sections").children.length)
   await $("scan").onclick();await $("mix-keep").onclick()
   assert(!$("editor").hidden&&$("source").textContent.includes("Original mix"))
   assert($("state").textContent.includes("No clear candidate"))
   $("mix-reset").click()
   await $("scan").onclick()
   $("permit").checked=false;$("setup").oninput({target:$("permit")})
   const count=reads
   await $("mix-right").onclick()
   assert.equal(reads,count)
   assert($("mix-review").hidden&&$("editor").hidden&&$("mix-used").hidden)
   $("permit").checked=true
   await $("scan").onclick();await $("mix-right").onclick()
   assert.equal($("sections").children.length,1)
   assert($("source").textContent.includes("Right channel"))
   select()
   assert(!$("permit").checked&&$("mix-used").hidden&&$("editor").hidden)
   assert.equal($("source").textContent,"Local recording")
   $("permit").checked=true
   let resume
   file.slice=()=>({arrayBuffer:()=>new Promise(r=>{resume=r})})
   const pending=$("scan").onclick()
   await wait(()=>!!resume)
   $("cancel").click()
   resume(await slice(0,4).arrayBuffer())
   await pending
   assert($("editor").hidden&&$("mix-review").hidden&&$("state").textContent.includes("stopped"))
   console.log("PASS · stereo choice, focus, consent, silent mix, both channels, reset and interrupted read")
   await win.happyDOM.abort();return
 }
 if(trial){
   await wait(()=>$("trial").open)
   const data=JSON.parse(fs.readFileSync("results/time-witness.json"))
   assert.equal(data.rows.length,15)
   assert.equal($("trial-id").value,"31214")
   assert($("trial-reveal").hidden&&!$("trial-grid-decision").textContent)
   let correct=0,optimized=0,wins=0
   const ids=new Set()
   for(let i=0;i<15;i++){
     const seed=Number($("trial-id").value)
     const row=data.rows.find(r=>r.seed===seed)
     assert(row&&!ids.has(seed));ids.add(seed)
     assert($("trial-reveal").hidden&&!$("trial-result").textContent)
     assert(!$("trial-best-time").textContent&&!$("trial-grid-out").textContent)
     assert(!$("trial-skip").hidden)
     $(["trial-grid","trial-best","trial-skip"][i%3]).click()
     assert(!$("trial-reveal").hidden&&$("trial-skip").hidden)
     assert.equal(doc.activeElement,$("trial-result"))
     for(const [j,k] of ["grid","best"].entries()){
       const item=id=>$("trial-"+k+"-"+id).textContent
       assert.equal(item("decision"),row.hits[j]?"Hit":"Miss")
       assert.equal(item("distance"),(row.errors[j][0]/100).toFixed(2)+" m")
       assert.equal(item("time"),(row.errors[j][1]/1000).toFixed(3)+" s")
       assert.equal(item("value"),(row.weights[j]/1e7).toFixed(2)+"%")
     }
     const text=$("trial-result").textContent
     $("trial-grid").click();$("trial-best").click()
     assert.equal($("trial-result").textContent,text)
     if(row.other)assert($("trial-tie").textContent.includes("72.33 m")&&$("trial-tie").textContent.includes("0.346 s"))
     correct+=row.hits[0];optimized+=row.hits[1];wins+=row.weights[0]<row.weights[1]
     $("trial-another").click()
   }
   assert.deepEqual([correct,optimized,wins],[11,6,15])
   $("trial-prev").click();$("trial-next").click()
   assert.equal($("trial-id").value,"31214")
   $("trial-cohort").open=true
   for(const k of ["tie","gain","loss"]){
     $("trial-"+k+"-open").click()
     $("trial-skip").click()
     const label=$("trial-lesson").textContent
     assert(label.includes({tie:"same model share",gain:"enough room",loss:"tie cannot rescue"}[k]))
   }
   $("trial-id").value="31204";$("trial-id").onchange()
   assert($("trial-reveal").hidden&&!$("trial-result").textContent)
   $("trial").dispatchEvent(new win.Event("cancel",{cancelable:true}))
   assert(!$("trial").open&&!$("trial-tie").textContent)
   navigate("#clock-cases")
   await wait(()=>$("trial").open)
   $("trial-best").click()
   assert(!$("trial-reveal").hidden)
   navigate("#reach")
   await wait(()=>$("reach").open&&$("reach-progress").hidden)
   assert(!$("trial").open&&!$("trial-result").textContent)
   $("reach-clock").click()
   $("budget-options").open=true
   $("budget-cases").click()
   assert($("trial").open&&$("reach").open)
   $("trial-close").click()
   assert.equal(doc.activeElement,$("budget-cases"))
   assert(!$("trial").open&&$("reach").open)
   $("reach-close").click()
   console.log("PASS · 15 masked cases, 11 vs 6 hits, tied witness, answer reset, shortcuts, modal focus and links")
   await win.happyDOM.abort();return
 }
 if(reach){
   await wait(()=>$("reach").open&&$("reach-progress").hidden)
   assert(!$("reach-work").hidden&&!$("reach-demo").hidden)
   const before=$("varea").textContent
   assert.equal($("reach-cover").textContent,"100%")
   assert.equal($("reach-floor").textContent,"3.04%")
   assert($("reach-verdict").textContent.includes("2.89%")&&$("reach-verdict").textContent.includes("3.04%"))
   assert($("reach-point").querySelector("time").textContent.endsWith(" UTC"))
   assert.equal($("reach-lines").children.length,3)
   assert($("reach-point").textContent.includes("UTC"))
   // In this example the 250 m disk contains every positive sample.
   // The adverse 3 s shift keeps only the weight at +6 s of +6,+7,+8.
   const demo=JSON.parse(fs.readFileSync("web/assets/examples.json","utf8")).examples
   const maps=demo.slice(0,2).map(d=>new Map(Array.from({length:d.joint.length/2},(_,j)=>d.joint.slice(2*j,2*j+2))))
   const peaks=maps.map(g=>Math.max(...g.values()))
   const mass=Array(61).fill(0)
   for(const [k,w] of maps[0])mass[k%61]+=Math.fround(Math.fround(w/peaks[0])*(maps[1].get(k)||0)/peaks[1])
   assert.deepEqual(mass.flatMap((v,i)=>v?[i-30]:[]),[6,7,8])
   const bound=(100*Math.min(mass[36],mass[38])/mass.reduce((s,v)=>s+v,0)).toFixed(2)+"%"
   assert.equal(bound,"16.73%")
   assert.equal($("reach-choose").textContent,bound)
   assert.equal($("reach-any").textContent,bound)
   for(let k=0;k<=12;k++){
     $("reach-bound").value=String(k/2);$("reach-bound").oninput()
     assert($("reach-tolerance").textContent===(k?"±"+k/2+" s":"Exact"))
     assert($("reach-any").textContent.endsWith("%"))
   }
   $("reach-steady").click()
   assert.equal($("reach-steady").getAttribute("aria-pressed"),"true")
   assert(!$("reach-verdict").textContent.includes("2.89%")&&$("reach-verdict").textContent.includes("3.04%"))
   const initial=$("reach-reading").textContent
   for(let t=-30;t<=30;t++){
     $("reach-seek").value=String(t);$("reach-seek").oninput()
     assert($("reach-seek").getAttribute("aria-valuetext").includes(Math.abs(t)+" s"))
   }
   $("reach-back").click()
   assert.equal($("reach-reading").textContent,initial)
   await $("reach-three").onclick()
   assert.equal($("reach-floor").textContent,"67.15%")
   assert.equal($("reach-lines").children.length,4)
   $("reach-clock").click()
   assert(!$("budget").hidden&&$("reach-standard").hidden)
   assert.equal($("budget-rows").children.length,13)
   assert.equal($("budget-columns").children.length,13)
   assert.equal($("budget-amount").textContent,"±2 s")
   assert.equal($("budget-low").textContent,"56.58%")
   assert.equal($("budget-high").textContent,"89.03%")
   assert($("budget-title").textContent.includes("±2 s"))
   assert($("budget-detail").textContent.includes("5.61%"))
   assert($("budget-summary").textContent.includes("56.58%"))
   assert.equal($("budget-fixed").textContent,"54.98%")
   assert.equal($("budget-move").textContent,"48 m · 0 s")
   assert.equal($("budget-window").textContent,"+7 s from the estimated start.")
   assert.equal($("budget-rail").querySelectorAll(".instant").length,1)
   assert($("budget-winners").textContent.includes("best correction is +7 s"))
   assert.equal($("budget-rows").children[4].children[1].textContent,"54.98%")
   assert($("budget-base").textContent.includes("UTC")&&$("budget-study").textContent.includes("11 times"))
   assert($("budget-case").textContent.includes("omit pass 2")&&$("budget-case").textContent.includes("−1.5 s"))
   $("budget-edge").click()
   assert.equal($("budget-bound").value,"2.5")
   assert.equal($("budget-low").textContent,"5.61%")
   assert(!$("budget-rail").children.length&&$("budget-window").textContent.includes("No start"))
   assert($("budget-point").textContent.includes("UTC"))
   $("budget-edge").click()
   assert.equal($("budget-bound").value,"2")
   $("budget-keep").value="90";$("budget-keep").onchange()
   assert($("budget-title").textContent.includes("cannot reach 90%"))
   $("budget-all").click()
   assert.equal($("budget-all").getAttribute("aria-pressed"),"true")
   assert($("budget-title").textContent.includes("±1 s"))
   const checked=JSON.parse(fs.readFileSync("web/assets/tolerance.json"))[3]
   const labels=v=>v===1e9?"100%":v===0?"0%":(v/1e7).toFixed(2)+"%"
   for(let j=0;j<13;j++){
     $("budget-bound").value=String(j/2);$("budget-bound").oninput()
     assert.equal($("budget-low").textContent,labels(checked[1][j]))
     assert.equal($("budget-high").textContent,labels(checked[0][j]))
     assert($("budget-rows").children[j].classList.contains("current"))
     assert.equal($("budget-columns").querySelectorAll(".active").length,1)
   }
   assert($("budget-point").textContent.includes("No single answer"))
   $("budget-delete").click()
   $("budget-keep").value="50";$("budget-keep").onchange()
   $("budget-bound").value="1.5";$("budget-bound").oninput()
   $("budget-options").open=true
   assert($("budget-point").textContent.includes(".5 UTC"))
   assert($("budget-summary").textContent.includes("61.88%"))
   assert.equal($("budget-move").textContent,"73 m · +0.5 s")
   assert($("budget-window").textContent.includes("+6.5 s to +7.5 s"))
   assert($("budget-winners").textContent.includes("best correction is +7.5 s"))
   assert($("budget-case").textContent.includes("omit pass 1")&&$("budget-case").textContent.includes("−1 s"))
   await $("reach-one").onclick()
   assert($("budget-delete").hidden&&$("budget-omit").hidden&&!$("budget-options").open)
   assert(!$("budget").hidden)
   $("reach-overview").click()
   assert($("budget").hidden&&!$("reach-standard").hidden)
   assert.equal($("reach-cover").textContent,"3.38%")
   assert($("reach-steady").hidden)
   await $("reach-two").onclick()
   assert.equal($("reach-floor").textContent,"3.04%")
   $("reach").dispatchEvent(new win.Event("cancel",{cancelable:true}))
   assert(!$("reach").open&&!$("reach-reading").textContent&&!$("reach-lines").children.length)
   assert(!$("reach-point").textContent&&!$("reach-bias-text").textContent&&!$("reach-any").textContent)
   assert(!$("budget-point").textContent&&!$("budget-rows").children.length&&!$("budget-summary").textContent)
   assert(!$("budget-fixed").textContent&&!$("budget-base").textContent&&!$("budget-move").textContent)
   assert(!$("budget-window").textContent&&!$("budget-rail").children.length&&!$("budget-winners").textContent)
   assert.equal($("varea").textContent,before)
   const pending=$("reach-open").onclick()
   $("reach-close").click()
   await pending
   assert(!$("reach").open&&$("reach-work").hidden)
   const originalJob=jobs.start
   try{
     jobs.start=async(...args)=>{
       const q=await originalJob(...args)
       q.robust.minimum=.4795
       return q
     }
     await $("reach-open").onclick()
     assert($("reach-work").hidden&&!$("reach-cover").textContent)
     assert($("reach-announcement").textContent.includes("checks disagree"))
     $("reach-close").click()
     jobs.start=async(...args)=>{
       const q=await originalJob(...args)
       q.curve[4].robust.value=.017
       return q
     }
     await $("reach-open").onclick()
     assert($("reach-work").hidden&&!$("budget-point").textContent)
     assert($("reach-announcement").textContent.includes("checks disagree"))
     $("reach-close").click()
   }finally{jobs.start=originalJob}
   navigate("#unheard")
   await wait(()=>$("unheard").open&&$("unheard-progress").hidden)
   navigate("#turning")
   await wait(()=>$("adjust").open)
   assert(!$("unheard").open&&$("scene-id").value==="8201")
   navigate("#reach")
   await wait(()=>$("reach").open&&$("reach-progress").hidden)
   assert(!$("adjust").open&&$("reach-floor").textContent==="3.04%")
   navigate("#clock-bias")
   await wait(()=>$("reach").open&&$("reach-bias").open&&$("reach-progress").hidden)
   assert($("reach-bias-text").textContent.includes("four seconds"))
   navigate("#clock-test")
   await wait(()=>$("reach").open&&!$("budget").hidden&&$("reach-progress").hidden)
   assert.equal($("reach-three").getAttribute("aria-pressed"),"true")
   assert.equal($("budget-low").textContent,"56.58%")
   assert.equal($("reach-clock").getAttribute("aria-pressed"),"true")
   assert.equal($("budget-keep").value,"50")
   assert.equal($("budget-bound").value,"2")
   assert(!$("reach-bias").open)
   navigate("#unknown")
   assert($("reach").open)
   $("reach-close").click()
   console.log("PASS · all pass counts, 61 clocks, 13 combined error bounds, target changes, anomaly guards, cancellation, same-tab links")
   return
 }
 if(turns||badClock){
   const trial=JSON.parse(fs.readFileSync("results/turning.json","utf8")).rows
   assert.equal($("scene-id").value,"8201")
   if(badClock){
     await wait(()=>$("unheard").open&&$("unheard-progress").hidden)
     assert($("unheard-limit").textContent.includes("four-second"))
     assert($("verdict-title").textContent.includes("Clock fault"))
     $("unheard-reveal").click()
     assert($("unheard-limit").textContent.includes("different")||$("unheard-limit").textContent.includes("do not share"))
     assert($("unheard-injected").textContent.includes("+4 s")&&$("unheard-injected").textContent.includes("wrong direction"))
     const q=$("unheard-consistency").textContent
     $("unheard-close").click()
     $("reveal").click();assert($("answer").textContent.includes("no correct shared clock"))
     $("refine-open").click();assert($("adjust-answer").hidden&&$("adjust-caution").textContent.includes("Clock fault"))
     $("adjust-close").click()
     console.log("PASS · clock error preserved in the fit, truth view and independent pass comparison",q)
     await win.happyDOM.abort();return
   }
   for(const [j,r] of trial.slice(0,3).entries()){
     if(j){
       $("scene-id").value=String(r.seed)
       $("scene").oninput()
       await $("scene").onsubmit({preventDefault(){}})
     }
     assert.equal($("no").hidden,r.decision==="answer")
     if(r.decision!=="answer"){
       assert($("refine-open").hidden)
       $("reveal-miss").click();assert($("answer-miss").textContent.includes("Simulated recorder"))
       continue
     }
     if(j)$("refine-open").click()
     else await wait(()=>$("adjust").open)
     assert(!$("adjust-main").hidden&&!$("adjust-turn").checked)
     const error=record=>Math.round(record.centimetres/100)+" m"
     $("adjust-answer").click()
     assert($("adjust-truth").textContent.includes("Local fit "+error(r.errors.phase)))
     const first=$("fit-start").textContent
     $("adjust-turn").checked=true;$("adjust-turn").onchange()
     assert($("adjust-arc").textContent.includes("Smoothing moved"))
     assert($("adjust-truth").textContent.includes("Smoothed "+error(r.errors.curve)))
     $("adjust-phase").checked=false;$("adjust-phase").onchange()
     assert($("adjust-turn").disabled&&!$("adjust-turn").checked)
     assert(!$("adjust-truth").textContent.includes("Smoothed"))
     $("adjust-phase").checked=true;$("adjust-phase").onchange()
     assert.equal($("fit-start").textContent,first)
     $("adjust-close").click()
     $("reveal").click()
     assert($("answer").textContent.includes("nearest whole second"))
     assert.equal(parseFloat($("varea").textContent),Number(r.area.toFixed(2)))
   }
   console.log("PASS · three consecutive turning scenes, a refusal, two off-grid times, two estimators and curved-path comparison")
   await win.happyDOM.abort();return
 }
 if(unheard){
   await wait(()=>$("unheard").open&&$("unheard-progress").hidden)
   assert(!$("unheard-reveal").hidden,$("unheard-state").textContent)
   assert($("unheard-state").textContent.includes("locked"))
   assert.equal($("unheard-pass").value,"1")
   assert(!$("unheard-work").hidden&&$("unheard-clock").hidden&&$("unheard-hear").hidden)
   const start=[$("varea").textContent,$("vtime").textContent]
   $("unheard-table").open=true;$("unheard-table").ontoggle()
   assert.equal($("unheard-values").querySelectorAll("tbody tr").length,17)
   assert(!$("unheard-values").textContent.includes("Measured"))
   assert.equal($("unheard-rows").children.length,0)
   assert(!$("unheard-tone").disabled&&$("unheard-tone").textContent.includes("Hear prediction"))
   assert($("unheard-tone-note").textContent.includes("240 Hz"))
   const frozen=$("unheard-point").textContent
   const before=canvases.get("unheard-chart").toBuffer("image/png")
   $("unheard-reveal").click()
   assert($("unheard-reveal").hidden&&!$("unheard-clock").hidden&&!$("unheard-hear").hidden)
   assert.equal($("unheard-rows").children.length,5)
   assert.equal(frozen,$("unheard-point").textContent)
   assert.equal($("unheard-tone").textContent,"Compare tones")
   assert($("unheard-tone-note").textContent.includes("measured change"))
   assert(!$("unheard-alternate").hidden&&$("unheard-stress-result").textContent.includes("of 16"))
   const originalScore=$("unheard-rows").textContent
   $("unheard-alternate").click()
   assert(!$("unheard-rotated").hidden&&$("unheard-values").textContent.includes("Shifted"))
   assert($("unheard-point").textContent.includes("Shifted")&&$("unheard-stress-result").textContent.includes("original sound"))
   $("unheard-alternate").click()
   assert($("unheard-rotated").hidden&&!$("unheard-values").textContent.includes("Shifted"))
   assert.equal(frozen,$("unheard-point").textContent);assert.equal(originalScore,$("unheard-rows").textContent)
   assert($("unheard-values").textContent.includes("Measured"))
   assert(!before.equals(canvases.get("unheard-chart").toBuffer("image/png")))
   assert($("unheard-consistency").textContent.includes("90%"))
   for(const method of ["place","both","clock","traffic"]){
     $("unheard-model").value=method;$("unheard-model").onchange()
     for(const j of [0,1,8,15,16]){
       $("unheard-seek").value=String(j);$("unheard-seek").oninput()
       assert($("unheard-seek").getAttribute("aria-valuetext").includes("Predicted"))
     }
   }
   assert($("unheard-ref").hidden)
   for(let i=-60;i<=60;i++){
     $("unheard-offset").value=String(i);$("unheard-offset").oninput()
     assert($("unheard-offset").getAttribute("aria-valuetext").includes(Math.abs(i)+" s"))
   }
   $("unheard-peak").click()
   assert($("unheard-offset-info").textContent.includes("In the 90% set"))
   const description=$("unheard-state").textContent
   $("unheard-pass").value="0"
   await $("unheard-pass").onchange()
   assert($("unheard-scores").hidden&&!$("unheard-reveal").hidden)
   assert(!$("unheard-rows").textContent&&!$("unheard-values").textContent&&$("unheard-clock").hidden)
   $("unheard-reveal").click()
   assert($("unheard-origin").textContent.includes("pass 2 to predict pass 1"))
   $("unheard").dispatchEvent(new win.Event("cancel",{cancelable:true}))
   assert(!$("unheard").open&&!$("unheard-rows").textContent&&!$("unheard-offset-info").textContent)
   assert.deepEqual([$("varea").textContent,$("vtime").textContent],start)
   const old=$("unheard-open").onclick()
   $("unheard-close").click()
   await old
   assert(!$("unheard").open&&!$("unheard-state").textContent&&$("unheard-work").hidden)
   await $("extend").onclick()
   await $("unheard-open").onclick()
   assert.equal($("unheard-pass").value,"2")
   assert(!$("unheard-reveal").hidden)
   $("unheard-reveal").click()
   assert($("unheard-origin").textContent.includes("pass 1 and 2 to predict pass 3"))
   assert.equal($("unheard-rows").children.length,5)
   $("unheard-close").click()
   console.log("PASS · whole-pass forecasts, all four priors, 121 offsets, both directions, cancellation, three passes and no stale scores",description)
   await win.happyDOM.abort();return
 }
 if(refinement){
   await wait(()=>$("adjust").open)
   assert($("adjust-source").textContent.includes("Simulation · Region 1 of 1 · 2 passes"))
   assert.equal($("adjust-answer").getAttribute("aria-pressed"),"false")
   assert($("adjust-truth").hidden&&!$("adjust-truth").textContent)
   assert.equal($("adjust-checks").children.length,4)
   $("adjust-close").click()
   assert(!$("adjust").open&&!$("refine-open").hidden)
   console.log("PASS · URL opens a fixed synthetic comparison without inputs or truth")
   await win.happyDOM.abort();return
 }
 assert.equal(painted,Math.round(parseFloat($("area").textContent)/(M.step/1000)**2))
 assert($("verdict-title").textContent.includes("2 possible regions"))
 assert.equal($("varea").textContent,$("area").textContent.split(" across")[0])
 assert($("refine-open").hidden&&!$("adjust").open)
 assert($("study-link").getAttribute("href").endsWith("#benchmarks"))
 assert($("vtime").textContent.includes("16:14:"))
 if(lesson){
   await wait(()=>$("why").open)
   await require("./studio.cjs")({$,doc,wait,canvases,guided:true})
   const sample=new win.File([data()],"test-station.WAV",{type:"audio/wav"})
   const receipt=new win.File(["simulation only"],"a.TXT",{type:"text/plain"})
   const archive=new win.File(["wrong format"],"archive.sky")
   const select=items=>{
     const transfer=new win.DataTransfer()
     for(const f of items)transfer.items.add(f)
     $("audio").files=transfer.files;$("audio").onchange()
   }
   let reads=0
   sample.slice=()=>{reads++;throw Error("premature read")}
   select([archive,sample,receipt])
   assert($("archive").files[0]===archive&&$("receipt").files[0]===receipt)
   assert(!$("permit").checked&&$("setup").hidden===false)
   assert.equal(reads,0)
   await $("scan").onclick()
   assert.equal(reads,0)
   assert($("state").textContent.includes("authorization"))
   select([sample,sample])
   assert.equal(reads,0)
   assert($("state").textContent.includes("Choose one"))
   assert($("receipt").files[0]===receipt)
   $("permit").checked=true
   const event=new win.Event("drop",{cancelable:true})
   Object.defineProperty(event,"dataTransfer",{value:{files:[sample,receipt]}})
   doc.dispatchEvent(event)
   assert(event.defaultPrevented&&!$("permit").checked)
   assert(!$("archive").files.length&&$("receipt").files[0]===receipt)
   $("clear").click()
   assert(!$("receipt").files.length&&!$("permit").checked)
   assert.equal(reads,0)
   console.log("PASS · grouped picker, drop, duplicates, reset and no audio read before permission")
   await win.happyDOM.abort();return
 }
 if(guided){
   await wait(()=>$("pair-check").open)
   assert.equal($("pair-title").textContent,"This pair has no support")
   assert.equal(doc.activeElement,$("pair-check").querySelector("summary"))
   $("pair-check").open=false;$("pair-check").ontoggle()
 }
 assert(!$("pair-check").hidden&&$("pair-mark").hidden)
 $("pair-check").open=true;$("pair-check").ontoggle()
 assert.match($("pair-overview").textContent,/238 of 4,902.*86\.1%/)
 assert.equal($("pair-second").children.length,61)
 assert.equal($("pair-location").children.length,86)
 const headline=[$("area").textContent,$("range").textContent,$("detail").textContent]
 assert.equal($("pair-title").textContent,"This pair has support")
 assert(!$("pair-miss").hidden)
 $("pair-miss").click()
 assert.equal($("pair-title").textContent,"This pair has no support")
 assert.equal($("pair-weight").textContent,"0%")
 assert.notEqual($("pair-time-weight").textContent,"0%")
 assert.notEqual($("pair-place-weight").textContent,"0%")
 const mismatch=$("pair-second").value,original=$("pair-location").value
 $("zoom").click()
 assert.equal($("pair-second").value,mismatch)
 const mark=$("pair-mark").style
 const click={clientX:parseFloat(mark.left)+.5*parseFloat(mark.width),clientY:parseFloat(mark.top)+.5*parseFloat(mark.height)}
 assert(click.clientX>0&&click.clientX<100&&click.clientY>0&&click.clientY<100)
 $("surface").getBoundingClientRect=()=>({left:0,top:0,width:100,height:100})
 $("pair-location").value=$("pair-location").lastElementChild.value
 $("pair-location").onchange()
 assert.notEqual($("pair-location").value,original)
 $("surface").onclick(click)
 assert.equal($("pair-location").value,original)
 $("pair-best").click()
 assert.equal($("pair-title").textContent,"This pair has support")
 assert.notEqual($("pair-second").value,mismatch)
 $("pair-chart").getBoundingClientRect=()=>({left:0,width:61})
 $("pair-chart").onclick({clientX:Number(mismatch)+.5})
 assert.equal($("pair-title").textContent,"This pair has no support")
 $("zoom").click()
 assert.deepEqual([$("area").textContent,$("range").textContent,$("detail").textContent],headline)
 $("pair-check").open=false;$("pair-check").ontoggle()
 assert($("pair-mark").hidden&&!$("pair-reading").textContent&&!$("pair-location").children.length)
 console.log("PASS · mismatched place and time, direct map and clock input, keyboard equivalents and unchanged estimate")
 assert(!$("nearest").disabled)
 $("nearest").click()
 const closest=Number($("seek").value)
 assert(closest>21&&closest<30)
 assert($("flight-displacement").textContent.includes("travelled"))
 $("seek").dispatchEvent(new win.KeyboardEvent("keydown",{key:"ArrowLeft",shiftKey:true}))
 assert(Math.abs(Number($("seek").value)-closest+5)<.1)
 $("next").click();assert(Math.abs(Number($("seek").value)-closest)<.1)
 $("previous").click();assert($("seek").getAttribute("aria-valuetext").includes("Hz"))
 $("delay").checked=false;$("delay").onchange()
 assert(!$("flight-displacement").textContent&&$("lag-note").hidden)
 $("delay").checked=true;$("delay").onchange()
 $("coupling").open=true;$("coupling").ontoggle()
 assert($("trend").textContent.includes("east"))
 $("axis").value="1";$("axis").onchange();assert($("positive").textContent.endsWith("N"))
 $("offset").value="-10";$("offset").oninput()
 assert($("vlabel").textContent.includes("Conditional")&&$("column-note").textContent.includes("weight"))
 $("restore").click()
 $("text-view").open=true;$("text-view").ontoggle()
 assert($("read-table").querySelectorAll("tbody tr").length>=40)
 assert($("text-summary").textContent.includes("observations"))
 const initial=$("varea").textContent
 $("predict").click()
 await wait(()=>$("lab").open&&!$("lab-panel").hidden||!$("lab").open&&$("lab-phase").textContent)
 assert($("test-summary").hidden&&$("prediction-text").textContent.includes("Hz"))
 $("uncover").click()
 assert(!$("test-summary").hidden&&$("flight-count").textContent==="54 / 54")
 assert($("test-title").textContent.includes("no clear advantage"))
 assert($("multi-score").textContent.includes("overlap"))
 $("reverse-test").click()
 assert($("flight-count").textContent!=="54 / 54"&&$("test-title").textContent.includes("little support"))
 $("reverse-test").click();assert.equal($("flight-count").textContent,"54 / 54")
 $("lab-close").click();assert(!$("lab").open&&!$("prediction-text").textContent)
 assert.equal(initial,$("varea").textContent)
 console.log("PASS · keyboard seeking, motion at reception, linked clock chart, text table, prediction before reveal and reversal")
 assert($("regions").children.length>=2)
 assert($("regions").textContent.includes("km N")&&$("regions").textContent.includes("km S"))
 assert($("range").textContent.includes("16:15"))
 assert($("regions").textContent.includes("UTC"))
 assert(!$("reveal").hidden&&$("answer").hidden)
 $("reveal").click()
 assert(!$("answer").hidden&&$("answer").textContent.includes("includes its cell"))
 assert($("answer").textContent.includes("+7 s"))
 $("reveal").click()
 assert($("answer").hidden)
 assert(!$("correct").hidden)
 $("correct").click()
 assert(!$("adjusted").hidden&&$("correct").getAttribute("aria-pressed")==="true")
 $("regions").children[1].click()
 assert($("adjusted").hidden&&$("correct").getAttribute("aria-pressed")==="false")
 $("candidate").value="0";$("candidate").onchange()
 assert($("pair-check").hidden)
 assert($("detail").textContent.includes("only this path"))
 console.log("PASS · self-contained demonstration renders the mirror regions, alternatives and times")
 $("candidate").value="-1";$("candidate").onchange()
 const first=$("area").textContent
 $("offset").value="-12";$("offset").oninput()
 assert($("area").textContent!==first&&$("conditional").textContent.includes("16:14:48"))
 $("histogram").getBoundingClientRect=()=>({left:10,width:610})
 $("histogram").onclick({clientX:385})
 assert.equal($("offset").value,"7")
 assert($("conditional").textContent.includes("16:15:07"))
 $("restore").click()
 assert.equal($("area").textContent,first)
 $("spectrum").getBoundingClientRect=()=>({left:0,width:420})
 $("spectrum").onclick({clientX:210})
 assert($("frequency").textContent.includes("Measured")&&$("elapsed").textContent.includes("21.0"))
 $("seek").value="18";$("seek").oninput()
 assert($("elapsed").textContent.includes("18.0"))
 const rendered=canvases.get("spectrum").toBuffer("image/png")
 assert(!$("cursor-pitch").hidden)
 $("show-pitch").checked=false;$("show-pitch").onchange()
 assert($("measured-label").hidden&&$("forecast").hidden&&$("cursor-pitch").hidden)
 assert(!rendered.equals(canvases.get("spectrum").toBuffer("image/png")))
 $("show-pitch").checked=true;$("show-pitch").onchange()
 assert(!$("measured-label").hidden&&!$("forecast").hidden&&!$("cursor-pitch").hidden)
 assert(rendered.equals(canvases.get("spectrum").toBuffer("image/png")))
 assert(!$("hear-moments").hidden)
 console.log("PASS · original spectrum, measured cursor, predicted pitch and keyboard seek")
 for(let i=2;i<=3;i++){
   $("extend").click()
   await wait(()=>!$("results").hidden&&!$("play").disabled&&$("cancel").hidden)
   assert($("gain").textContent.includes("Combined "+$("area").textContent.split(" km²")[0]))
   assert(parseFloat($("area").textContent)<parseFloat(first))
   assert(!$("refine-open").hidden)
   const initial=[$("varea").textContent,$("vtime").textContent,$("area").textContent,$("regions").textContent]
   $("refine-open").click()
   assert($("adjust").open&&!$("adjust-main").hidden)
   assert.equal($("adjust-checks").children.length,4)
   assert(!$("adjust-answer").hidden&&$("adjust-truth").hidden&&!$("adjust-truth").textContent)
   assert($("adjust-source").textContent.includes(i+" passes"))
   assert($("adjust-status").textContent.match(/fit moves|Keep the grid/))
   assert($("adjust-explain").textContent.includes("Phase used"))
   assert($("adjust-chart").getAttribute("aria-label").includes("North up"))
   assert($("grid-start").textContent.includes("16:15:")&&$("fit-start").textContent.includes("16:15:"))
   const proposed=$("fit-start").textContent
   $("adjust-answer").click()
   assert(!$("adjust-truth").hidden&&$("adjust-truth").textContent.includes("Known simulation errors"))
   $("adjust-phase").checked=false;$("adjust-phase").onchange()
   assert($("adjust-explain").textContent.includes("Original pitch only"))
   assert($("adjust-truth").textContent.includes("Local fit"))
   $("adjust-phase").checked=true;$("adjust-phase").onchange()
   assert.equal($("fit-start").textContent,proposed)
   $("adjust-close").click()
   assert(!$("adjust").open)
   assert.deepEqual([$("varea").textContent,$("vtime").textContent,$("area").textContent,$("regions").textContent],initial)
   console.log("PASS ·",i,"pass local fit, raw pitch comparison, sensitivity, optional truth, unchanged decision")
   if(i===2){
     const estimate=[$("varea").textContent,$("vtime").textContent]
     $("nearest").click();$("zoom").click()
     const grid=canvases.get("surface").toBuffer("image/png")
     for(const action of ["nearest","previous","nearest","next"]){
       $(action).click()
       assert.equal(aircraft.length,2,"Show emission and reception markers")
       assert(aircraft.flat().every(([x,y])=>x>=2&&x<=818&&y>=2&&y<=818),"Cropped aircraft symbol near closest approach")
       assert(grid.equals(canvases.get("surface").toBuffer("image/png")),"Map shifted on seek")
     }
     assert.deepEqual([$("varea").textContent,$("vtime").textContent],estimate)
     $("zoom").click()
     console.log("PASS · stationary zoom includes both aircraft at closest approach and five seconds either side")
     $("pair-check").open=true;$("pair-check").ontoggle()
     assert.match($("pair-overview").textContent,/6 of 12.*100\.0%/)
     $("pair-second").value="0";$("pair-second").onchange()
     assert.equal($("pair-title").textContent,"No cell supports this time")
     $("offset").value="-30";$("offset").oninput()
     assert($("pair-check").hidden&&$("pair-mark").hidden&&!$("pair-reading").textContent)
     assert($("refine-open").hidden&&!$("adjust-truth").textContent&&!$("fit-start").textContent)
     $("refine-open").click();assert(!$("adjust").open)
     $("restore").click();assert(!$("pair-check").hidden&&!$("pair-check").open)
   }
   $("views").children[1].click()
   assert($("refine-open").hidden)
   assert.equal($("area").textContent,first)
   $("views").children[0].click()
   $("listen").value="1";$("listen").onchange()
   assert.equal($("time-heading").textContent,"First clip start")
   $("offset").value="-30";$("offset").oninput()
   assert.equal($("area").textContent,"No area shown")
   $("restore").click();assert($("area").textContent.includes("1 region"))
 }
 assert.equal($("influence-rows").children.length,4)
 $("predict").click()
 assert($("lab").open&&!$("lab-panel").hidden)
 $("uncover").click();assert($("test-title").textContent.includes("more"))
 $("lab").dispatchEvent(new win.Event("cancel",{cancelable:true}))
 assert(!$("lab").open&&!$("flight-count").textContent&&!$("multi-score").textContent)
 console.log("PASS · time slice, seek, add second and third passes, inspect separately, return to combined evidence")
 if(process.argv.includes("--scenes")){
   $("mode").value="scene"
   await $("mode").onchange()
   assert(!$("scene").hidden&&!$("scene-go").disabled&&$("results").hidden)
   $("scene-id").value="101";$("scene-kind").value="normal"
   await $("scene").onsubmit({preventDefault(){}})
   assert(!$("results").hidden&&$("no").hidden&&$("answer").hidden,$("state").textContent)
   assert($("varea").textContent.includes("0.29"))
   $("reveal").click()
   assert($("answer").textContent.includes("known pair has joint support"))
   $("scene-kind").value="absent"
   $("scene").oninput()
   assert($("results").hidden&&!$("answer").textContent)
   await $("scene").onsubmit({preventDefault(){}})
   assert(!$("no").hidden&&!$("reveal-miss").hidden&&$("answer-miss").hidden)
   assert($("refine-open").hidden&&!$("adjust-truth").textContent)
   $("reveal-miss").click()
   assert($("answer-miss").textContent.includes("missing its real source"))
   $("views").children[1].click()
   assert($("no").hidden&&$("verdict-title").textContent)
   await $("scene-false").onclick()
   assert.equal($("scene-id").value,"106")
   assert.equal($("scene-kind").value,"swapped")
   assert($("no").hidden&&$("verdict-title").textContent.includes("False match"))
   assert($("takeaway").textContent.includes("case 107"))
   assert(!$("refine-open").hidden)
   $("refine-open").click()
   assert($("adjust-caution").textContent.includes("Swapped audio")&&$("adjust-answer").hidden)
   $("adjust-answer").click();assert(!$("adjust-truth").textContent)
   $("adjust-close").click()
   await $("unheard-open").onclick()
   assert($("unheard-limit").textContent.includes("swapped audio"))
   $("unheard-reveal").click()
   assert($("unheard-limit").textContent.includes("different places"))
   $("unheard-close").click()
   const estimate=$("varea").textContent+" · "+$("vtime").textContent
   assert.equal($("listen").value,"1")
   $("predict").click()
   await wait(()=>!$("lab-panel").hidden||$("lab-phase").textContent.startsWith("No prediction"))
   assert(!$("lab-panel").hidden&&$("test-summary").hidden&&!$("test-title").textContent)
   $("uncover").click()
   assert.equal($("flight-count").textContent,"54 / 54")
   assert.equal($("bend-count").textContent,"26 / 54")
   assert($("test-title").textContent.includes("wrong flight")&&$("test-detail").textContent.includes("another simulation"))
   $("lab-close").click()
   assert(!$("test-title").classList.contains("bad")&&!$("test-detail").textContent)
   assert.equal(estimate,$("varea").textContent+" · "+$("vtime").textContent)
   const maps=["surface","histogram"].map(id=>canvases.get(id).toBuffer("image/png"))
   $("reveal").click()
   assert($("answer").textContent.includes("false match")&&!$("answer").textContent.includes("km"))
   for(const [i,id] of ["surface","histogram"].entries()){
     assert(maps[i].equals(canvases.get(id).toBuffer("image/png")),"An unrelated answer marker was revealed")
   }
   $("views").children[1].click()
   assert(!$("verdict-title").textContent.includes("False match"))
   assert($("answer").textContent.includes("Simulated recorder"))
   $("views").children[2].click()
   assert($("verdict-title").textContent.includes("False match")&&$("answer").textContent.includes("true path is absent"))
   $("views").children[0].click()
   assert($("takeaway").textContent.includes("no shared recorder"))
   console.log("PASS · two different generated sources, exposed false match, no invented shared answer",estimate)
   $("scene-random").click()
   assert($("results").hidden&&$("scene-id").valueAsNumber>=1)
   $("scene-close").click()
   await wait(()=>!$("results").hidden&&$("cancel").hidden)
   assert($("scene").hidden&&$("answer").hidden&&$("answer-miss").hidden)
   $("reveal").click();assert($("answer").textContent.includes("+7 s"))
   $("reveal").click()
   console.log("PASS · deterministic paired simulation, source omission, answer withheld before reveal and disposal")
   $("mode").value="mirror"
   await $("mode").onchange()
   assert.equal($("regions").children.length,4)
   assert.equal($("varea").textContent,"0.98 km²")
   assert.equal($("extend").textContent,"Remove true flight")
   assert(!$("extend").hidden&&$("takeaway").textContent.includes("identical pitch"))
   for(const [j,b] of [...$("regions").children].entries()){
     b.click();$("refine-open").click()
     assert($("adjust-source").textContent.includes("Region "+(j+1)+" of 4"))
     $("adjust-close").click()
   }
   $("regions").children[0].click()
   $("reveal").click()
   assert($("answer").textContent.includes("known pair has joint support"))
   await $("extend").onclick()
   assert.equal($("regions").children.length,2)
   assert.equal($("varea").textContent,"0.49 km²")
   assert.equal($("extend").textContent,"Restore true flight")
   assert($("answer").hidden&&$("verdict-title").textContent.includes("False match"))
   $("reveal").click()
   assert($("answer").textContent.includes("excludes its cell")&&$("answer").textContent.includes("missing its real source"))
   $("views").children[1].click()
   assert($("extend").hidden&&!$("verdict-title").textContent.includes("False match"))
   $("views").children[0].click()
   await $("extend").onclick()
   assert.equal($("regions").children.length,4)
   assert($("answer").hidden&&!$("verdict-title").textContent.includes("False match"))
   console.log("PASS · mirrored alternatives, same audio, smaller wrong map after omission, correct restoration")
 }
 if(process.argv.includes("--smoke")){await win.happyDOM.abort();return}
 $("continuous").click()
 await wait(()=>!$("results").hidden&&!$("play").disabled&&$("cancel").hidden)
 assert.equal($("bands").children.length,3)
 assert($("regions").textContent.includes("cell")&&!$("regions").textContent.includes("100.0%"))
 assert.equal(painted,Math.round(parseFloat($("area").textContent)/(M.step/1000)**2))
 assert($("checks-list").textContent.includes("smooth curve without flights"))
 assert($("state").textContent.includes("16:15")&&$("state").textContent.includes("UTC"))
 assert($("frequency").textContent.includes("First pitch sample"))
 assert($("direction").textContent.includes("Approaching"))
 $("seek").value="34";$("seek").oninput()
 assert($("direction").textContent.includes("Receding"))
 assert($("cursor").classList.contains("flip")&&$("elapsed").textContent==="34.0 s")
 assert($("middle").parentElement.firstElementChild.textContent==="0 s")
 $("seek").value="0";$("seek").oninput()
 assert($("range").textContent.includes("16:15"))
 assert(!$("overview").hidden)
 assert($("travel").textContent.includes("travel"))
 assert.equal($("time-heading").textContent,"Recording start")
 $("zoom").click()
 assert.equal($("zoom").getAttribute("aria-pressed"),"true")
 $("bands").children[1].click()
 assert.equal($("time-heading").textContent,"Recording start")
 assert($("anchor").textContent.includes("16:15:00"))
 assert($("regions").children.length>=2)
 $("regions").children[1].click()
 assert($("detail").textContent.includes("Region 2"))
 $("edit").click()
 assert(!$("editor").hidden&&$("settings").disabled&&$("auth").disabled)
 assert.equal($("sections").children.length,3)
 $("sections").children[0].querySelectorAll("button")[1].click()
 assert.equal($("sections").children.length,2)
 $("revert").click()
 assert.equal($("sections").children.length,3)
 $("clear").click();$("cancel").click()
 console.log("PASS · continuous demo, same file time across passes, model cursor, alternative region, zoom, edit and restore")
 const file=new Blob([data()])
 input("audio",[file]);$("audio").onchange()
 assert(!$("setup").hidden&&$("results").hidden)
 $("airport").value="JFK";$("airport").oninput()
 const item=$("airport-choices").firstElementChild
 assert(item.textContent.includes("Kennedy"))
 item.click()
 assert(Math.abs($("latitude").valueAsNumber-40.64)<.02&&Math.abs($("longitude").valueAsNumber+73.78)<.02)
 input("archive",[new Blob(["bad directory"])])
 await $("archive").onchange()
 assert($("archive-note").className==="bad")
 assert($("steps").children[1].disabled)
 assert(!$("text-summary").textContent&&!$("vtime").textContent&&!$("multi-score").textContent)
 $("setup").onsubmit({preventDefault(){}})
 await new Promise(r=>setTimeout(r,10))
 assert($("state").textContent.includes("authorization"))
 const sky=execFileSync(process.env.PYTHON||"python3",["-S","-c",`
import tempfile,os
from pathlib import Path
from sky import traffic,archive,bundle
from sky.demo import EPOCH
os.umask(0o077)
Path(".local").mkdir(exist_ok=True)
d=Path(tempfile.mkdtemp(dir=".local"))
p=d/"generated.sqlite"
points=[traffic.Point(EPOCH+900+t,0,(t-17)*124/111319.490793,3806,241,90,0,None,False) for t in range(-180,181,4)]
more=[traffic.Point(EPOCH+1380+t,(t-11)*142/110574.275822,-500/111319.490793,4331,276,0,0,None,False) for t in range(-180,181,4)]
archive.write_index(p,[(traffic.Airframe("X12345","DEMO","A320","SIMULATED"),"SIM101",points),(traffic.Airframe("X12346","DEMO2","A320","SIMULATED"),"SIM102",more)],dict(kind="demo",provider="Simulation",release="Generated example",license="Synthetic data",member_limit=None))
bundle.make_bundle(p,p.with_suffix(".sky"))
print(p.with_suffix(".sky"))
`],{encoding:"utf8"}).trim().split("\n").at(-1)
 input("archive",[new Blob([fs.readFileSync(sky)])])
 await $("archive").onchange()
 assert($("archive-note").textContent.includes("Simulation")&&$("archive-note").textContent.includes("UTC"))
 input("receipt",[new Blob(["synthetic test receipt"])])
 $("permit").checked=true
 for(const id of ["latitude","longitude","height"])$(id).value="0"
 $("utc").value="2026-01-01T16:15:00"
 $("setup").onsubmit({preventDefault(){}})
 await wait(()=>!$("results").hidden&&!$("play").disabled&&$("cancel").hidden)
 assert($("source").textContent.includes("Local"))
 assert($("reveal").hidden&&$("answer").hidden&&!$("answer").textContent)
 assert($("regions").textContent.includes("°"))
 assert($("state").textContent.includes("Multiple"))
 const activeEstimate=$("verdict-title").textContent
 $("limit-open").click()
 await wait(()=>!$("limit-ready").hidden||$("limit-status").textContent.includes("finish"))
 assert($("why").open&&!$("limit-ready").hidden,$("limit-status").textContent)
 assert($("why-kind").textContent.includes("Local recording")&&$("limit-group").hidden)
 $("mesh-check").click()
 await wait(()=>!$("limit-ready").hidden||$("limit-status").textContent.includes("finish"))
 assert($("mesh-status").textContent.includes("Nine"),$("limit-status").textContent)
 $("resolve-now").click()
 await wait(()=>$("resolve-meter").hidden)
 assert(["apart","bounded","open","empty"].includes($("resolve-state").dataset.state),$("resolve-state").textContent)
 $("why-close").click()
 assert.equal(activeEstimate,$("verdict-title").textContent)
 assert(!$("limit-table").textContent&&!$("resolve-facts").textContent)
 console.log("PASS · local WAV and .sky through uncached grids, continuous search and disposal")
 // A fixed local WAV must be able to test the outer sections even when
 // changing only the middle makes the ordinary full-clip comparison fail.
 async function predicted(){
   assert(!$("test-invite").hidden)
   $("predict").click()
   await wait(()=>!$("lab-panel").hidden||$("lab-progress").hidden)
   assert($("lab").open&&!$("lab-panel").hidden,$("lab-phase").textContent)
   assert($("test-summary").hidden)
   const before=[$("prediction-text").textContent,$("lab-phase").textContent,
                 canvases.get("test-chart").toBuffer("image/png")]
   $("uncover").click()
   const after=$("flight-count").textContent
   $("lab-close").click()
   assert(!$("lab").open&&$("prediction-text").textContent==="")
   return {before,after}
 }
 const good=await predicted()
 const bad=M.example().y
 bad.subarray(14*M.rate,28*M.rate).reverse()
 async function fixedLocal(samples){
   input("audio",[new Blob([bytes(samples)])]);$("audio").onchange()
   input("archive",[new Blob([fs.readFileSync(sky)])])
   await $("archive").onchange()
   input("receipt",[new Blob(["Generated WAV only"])])
   $("permit").checked=true
   for(const key of ["latitude","longitude","height"])$(key).value="0"
   $("utc").value="2026-01-01T16:15:00"
   $("setup").onsubmit({preventDefault(){}})
   await wait(()=>!$("results").hidden&&!$("play").disabled&&$("cancel").hidden)
 }
 await fixedLocal(bad)
 assert(!$("no").hidden&&$("regions").children.length===0)
 const altered=await predicted()
 assert.deepEqual(altered.before,good.before)
 assert.notEqual(altered.after,good.after)
 assert(!$("no").hidden&&$("regions").children.length===0)
 console.log("PASS · middle-only edit changes the held test, identical outer prediction even after full-pass refusal")
 await fixedLocal(M.example().y)
 $("edit").click()
 assert(!$("setup").hidden&&$("results").hidden&&$("utc").value)
 $("add").click();$("add").click();$("remove").click()
 assert($("row3").hidden&&!$("row2").hidden)
 input("clip2",[require("./channels.cjs").stereo(M.examplePass(1).y)]);$("gap2").value="480"
 $("setup").onsubmit({preventDefault(){}})
 await wait(()=>!$("mix-review").hidden&&$("cancel").hidden)
 assert($("mix-title").textContent.includes("Clip 2"))
 await $("mix-left").onclick()
 await wait(()=>!$("results").hidden&&!$("play").disabled&&$("cancel").hidden)
 assert($("source").textContent.includes("Clip 2 · Left channel"))
 assert($("area").textContent.includes("1 region"))
 assert($("gain").textContent.includes("Combined"))
 assert($("range").textContent.includes("16:15"))
 console.log("PASS · paired WAV files and indexed trajectories through the shipped form")
 // Use a continuous file with the same two independent passes, delayed
 // relative to its sample zero. Confirm the reported clock is file start.
 const long=new Float32Array(M.rate*540)
 long.set(M.examplePass(0).y,12*M.rate)
 long.set(M.examplePass(1).y,492*M.rate)
 const wave=new Blob([bytes(long)])
 input("audio",[wave]);$("audio").onchange()
 await $("scan").onclick()
 assert($("state").textContent.includes("authorization")&&$("editor").hidden)
 input("receipt",[new Blob(["synthetic fixture only"])])
 $("permit").checked=true
 await $("scan").onclick()
 assert(!$("editor").hidden)
 assert.equal($("sections").children.length,2)
 const firstStart=$("sections").children[0].querySelector("input")
 firstStart.value="0:15";firstStart.oninput()
 firstStart.value="0:12";firstStart.oninput()
 input("archive",[new Blob([fs.readFileSync(sky)])])
 for(const id of ["latitude","longitude","height"])$(id).value="0"
 $("utc").value="2026-01-02T16:14:48"
 await $("archive").onchange();assert($("preflight").textContent.includes("misses"))
 $("utc").value="2026-01-01T16:14:48"
 $("setup").oninput({target:$("utc")})
 assert($("preflight").textContent.includes("spans"))
 $("setup").onsubmit({preventDefault(){}})
 await wait(()=>!$("results").hidden&&!$("play").disabled&&$("cancel").hidden)
 assert.equal($("time-heading").textContent,"Recording start")
 assert($("anchor").textContent.includes("16:14:48"))
 assert($("range").textContent.includes("16:14"))
 $("views").children[2].click()
 assert($("anchor").textContent.includes("16:14:48"))
 $("edit").click()
 $("permit").checked=false
 $("setup").oninput({target:$("permit")})
 assert($("editor").hidden&&$("sections").children.length===0)
 assert($("overview").hidden&&$("regions").children.length===0)
 console.log("PASS · 9-minute WAV to detected passes, clips against real file format, time translation, cancellation and permission revocation")
 $("reset").click()
 assert(!$("permit").checked&&!$("regions").textContent&&!$("utc").value)
 assert(!$("read-table").textContent&&!$("text-summary").textContent&&!$("preflight").textContent)
 assert(!$("lab-info").textContent&&!$("prediction-text").textContent&&!$("influence-rows").textContent)
 $("cancel").click()
 assert($("results").hidden)
 console.log("PASS · authorization gate, generated WAV and local .sky file, comparison, reset and cancellation")
 $("mode").value="steady"
 await $("mode").onchange()
 assert(!$("no").hidden&&$("reason").textContent.includes("steady tone"))
 assert(!$("regions").children.length&&!$("state").textContent)
 if(process.env.SKY_DISK)await realDay(process.env.SKY_DISK)
 await win.happyDOM.abort()
})().catch(e=>{console.error(e);process.exitCode=1;win.happyDOM.abort()})
