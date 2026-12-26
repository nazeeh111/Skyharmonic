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
win.HTMLCanvasElement.prototype.getContext=function(){
 if(!canvases.has(this.id)){
   const surface=createCanvas(this.width,this.height)
   canvases.set(this.id,surface)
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
const app=new Function("window","document","location","Option","cancelAnimationFrame",code+";return SkyMatch")
const M=app(win,doc,{protocol:"file:"},Option,()=>{})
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
     $("offset").value="4";$("offset").oninput()
     assert($("regions").children.length>0&&$("travel").textContent.includes("travel"))
   }else assert(!$("no").hidden&&!$("regions").children.length)
 }
 console.log("PASS · full-day archive via file controls, virtual flyover supported, unrelated waveform withheld")
}
;(async()=>{
 await wait(()=>!$("results").hidden&&!$("play").disabled&&$("cancel").hidden)
 assert.equal(painted,Math.round(parseFloat($("area").textContent)/(M.step/1000)**2))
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
 for(let i=2;i<=3;i++){
   $("extend").click()
   await wait(()=>!$("results").hidden&&!$("play").disabled&&$("cancel").hidden)
   assert($("gain").textContent.includes("Combined "+$("area").textContent.split(" km²")[0]))
   assert(parseFloat($("area").textContent)<parseFloat(first))
   $("views").children[1].click()
   assert.equal($("area").textContent,first)
   $("views").children[0].click()
   $("listen").value="1";$("listen").onchange()
   assert.equal($("time-heading").textContent,"First clip start")
   $("offset").value="-30";$("offset").oninput()
   assert.equal($("area").textContent,"No area shown")
   $("restore").click();assert($("area").textContent.includes("1 region"))
 }
 console.log("PASS · time slice, seek, add second and third passes, inspect separately, return to combined evidence")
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
 $("edit").click()
 assert(!$("setup").hidden&&$("results").hidden&&$("utc").value)
 $("add").click();$("add").click();$("remove").click()
 assert($("row3").hidden&&!$("row2").hidden)
 input("clip2",[new Blob([data(1)])]);$("gap2").value="480"
 $("setup").onsubmit({preventDefault(){}})
 await wait(()=>!$("results").hidden&&!$("play").disabled&&$("cancel").hidden)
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
 $("utc").value="2026-01-01T16:14:48"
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
