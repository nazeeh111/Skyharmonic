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
win.HTMLCanvasElement.prototype.getContext=function(){
 if(!canvases.has(this.id))canvases.set(this.id,createCanvas(this.width,this.height))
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
function data(index=0){
 const y=M.examplePass(index).y,b=Buffer.alloc(44+y.length*2)
 b.write("RIFF");b.writeUInt32LE(b.length-8,4);b.write("WAVEfmt ",8);b.writeUInt32LE(16,16)
 b.writeUInt16LE(1,20);b.writeUInt16LE(1,22);b.writeUInt32LE(4096,24);b.writeUInt32LE(8192,28)
 b.writeUInt16LE(2,32);b.writeUInt16LE(16,34);b.write("data",36);b.writeUInt32LE(y.length*2,40)
 y.forEach((v,i)=>b.writeInt16LE(Math.round(v*32767),44+2*i))
 return b
}
async function wait(test){
 const start=Date.now()
 while(!test()){
   if(Date.now()-start>240000||$("state").className==="bad")throw Error($("state").textContent)
   await new Promise(r=>setTimeout(r,65))
 }
}
;(async()=>{
 await wait(()=>!$("results").hidden&&!$("play").disabled&&$("cancel").hidden)
 assert($("area").textContent.includes("2 regions"))
 assert($("range").textContent.includes("16:15"))
 assert($("regions").textContent.includes("UTC"))
 $("candidate").value="0";$("candidate").onchange()
 assert($("detail").textContent.includes("only this path"))
 console.log("PASS · self-contained demonstration renders both candidate regions and times")
 $("candidate").value="-1";$("candidate").onchange()
 const first=$("area").textContent
 $("offset").value="-12";$("offset").oninput()
 assert($("area").textContent!==first&&$("conditional").textContent.includes("16:14:48"))
 $("restore").click()
 assert.equal($("area").textContent,first)
 $("seek").value="18";$("seek").oninput()
 assert($("elapsed").textContent.includes("18.0"))
 for(let i=2;i<=3;i++){
   $("extend").click()
   await wait(()=>!$("results").hidden&&!$("play").disabled&&$("cancel").hidden)
   assert($("gain").textContent.includes("Combined 0.39"))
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
 const file=new Blob([data()])
 input("audio",[file]);$("audio").onchange()
 assert(!$("setup").hidden&&$("results").hidden)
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
 input("receipt",[new Blob(["synthetic test receipt"])])
 $("permit").checked=true
 for(const id of ["latitude","longitude","height"])$(id).value="0"
 $("utc").value="2026-01-01T16:15:00"
 $("setup").onsubmit({preventDefault(){}})
 await wait(()=>!$("results").hidden&&!$("play").disabled&&$("cancel").hidden)
 assert($("source").textContent.includes("Local"))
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
 $("reset").click()
 assert(!$("permit").checked&&!$("regions").textContent&&!$("utc").value)
 $("cancel").click()
 assert($("results").hidden)
 console.log("PASS · authorization gate, generated WAV and local .sky file, comparison, reset and cancellation")
 await win.happyDOM.abort()
})().catch(e=>{console.error(e);process.exitCode=1;win.happyDOM.abort()})
