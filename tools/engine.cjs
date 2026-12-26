// Shared Node test and simulation runtime. Only the same pure numerical
// modules that are packed in the HTML worker enter this scope.
"use strict"
const fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto")
const modules=["map","library","inference","scan","compute"]
function engine(extra=[]){
  const names=modules.concat(extra)
  const keys=names.map(n=>({inference:"SkyMatch",map:"SkyMap",library:"SkyLibrary",scan:"SkyScan",compute:"SkyCompute",forecast:"SkyForecast",transport:"SkyTransport",evidence:"SkyEvidence"})[n])
  if(keys.some(k=>!k))throw Error("Unknown numerical module")
  const hashes={}
  const source=names.map(n=>{
    const file="web/"+n+".js",text=fs.readFileSync(path.resolve(__dirname,"..",file),"utf8")
    hashes[file]=crypto.createHash("sha256").update(text).digest("hex")
    return text
  }).join("\n;\n")
  return {...new Function(source+"\n;return {"+keys.join(",")+"}")(),hashes}
}
module.exports=engine
