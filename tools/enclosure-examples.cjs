// Generate and independently decode position bounds for teaching sounds.
"use strict"
const fs=require("node:fs"),path=require("node:path"),assert=require("node:assert/strict")
const root=path.resolve(__dirname,"..")
const read=p=>fs.readFileSync(path.join(root,p))
const {M,L,B,observe}=require("./enclosure.cjs")
const T=new Function("SkyMatch",read("web/twins.js")+";return SkyTwins")(M)
const P=new Function("SkyMatch",read("web/phase.js")+";return SkyPhase")(M)
const cache=new Function(read("web/mesh-cache.js")+";return SkyMeshCache")()
const data={files:{},examples:{}}
const sparse=(array)=>{
  const bytes=[]
  let last=-1
  for(let i=0;i<array.length;i++)if(array[i]<=500){
    let word=(i-last-1)*512+array[i]
    while(word>=128){bytes.push((word&127)|128);word>>>=7}
    bytes.push(word);last=i
  }
  const text=Buffer.from(bytes).toString("base64")
  assert.deepEqual(cache.unpack(text,array.length),array)
  return text
}
async function generate(key,passes,earlier){
  const mesh=await B.run({type:"envelope",passes})
  const dataFor=B.profile(mesh),v=dataFor.centre.grid,previous=new Uint16Array(v.length).fill(L.INF)
  for(let i=0;i<earlier.length;i+=2)previous[earlier[i]]=earlier[i+1]
  assert.deepEqual(v,previous)
  data.examples[key]=[sparse(mesh.outer),sparse(mesh.samples)]
  const s=B.summary(dataFor,200)
  console.log(key,"at 2%",s.original,s.witnessed,s.possible,"min",dataFor.minimum)
}
async function main(){
  const write=process.argv[2]==="--write"
  assert(process.argv.length===2||write&&process.argv.length===3)
  for(const n of ["inference","limits","envelope","mesh-cache","phase","twins"]){
    data.files[n]=require("node:crypto").createHash("sha256").update(read("web/"+n+".js")).digest("hex")
  }
  const examples=JSON.parse(read("web/assets/limits.json")).examples
  const twins=JSON.parse(read("web/assets/twins.json")).grids
  for(let i=0;i<3;i++)await generate("sample"+i,[observe(M.examplePass(i))],examples[i])
  for(const angle of [0,90]){
    const items=T.items(angle),passes=items.map(observe)
    const better=passes.map((p,i)=>({...p,points:P.refine(items[i].y,p.points).points}))
    await generate("ridge"+angle,passes,twins["ridge"+angle])
    await generate("phase"+angle,better,twins["phase"+angle])
  }
  const output=JSON.stringify(data)+"\n",dest="web/assets/enclosures.json"
  if(write)fs.writeFileSync(path.join(root,dest),output,{flag:"wx"})
  else assert.equal(read(dest).toString(),output,"The synthetic enclosures changed")
  console.log("Seven generated search tables",output.length,"bytes")
}
main().catch(e=>{console.error(e);process.exitCode=1})
