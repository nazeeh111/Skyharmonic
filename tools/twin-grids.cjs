// Fast, verified examples come only from the generated three-flight lesson.
// Includes raw and phase-refined fits. Neither answer label goes into a grid.
"use strict"
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path")
const root=path.resolve(__dirname,"..")
const read=p=>fs.readFileSync(path.join(root,p))
const {M,L,observe}=require("./limits.cjs")
const T=new Function("SkyMatch",read("web/twins.js")+";return SkyTwins")(M)
const P=new Function("SkyMatch",read("web/phase.js")+";return SkyPhase")(M)
async function main(){
  const save=process.argv[2]==="--write"
  assert(process.argv.length===2||save&&process.argv.length===3)
  const data={files:{},grids:{}}
  for(const file of ["inference","limits","phase","twins"])data.files[file]=
    require("node:crypto").createHash("sha256").update(read("web/"+file+".js")).digest("hex")
  for(const turn of [0,90]){
    const items=T.items(turn)
    M.validateSession(items)
    const original=items.map(observe)
    for(const mode of ["ridge","phase"]){
      const passes=mode==="ridge"?original:original.map((p,i)=>{
        const refine=P.refine(items[i].y,p.points)
        assert(refine.usable)
        return {...p,points:refine.points}
      })
      const {grid}=await L.run({type:"limits",passes}),list=[]
      for(let i=0;i<grid.length;i++)if(grid[i]<=L.MAX)list.push(i,grid[i])
      assert(list.length&&list.length<grid.length)
      const key=mode+turn
      data.grids[key]=list
      console.log(key,"minimum",L.profile(grid).minimum,"compatible at 5%",list.length/2)
    }
  }
  const raw=JSON.stringify(data)+"\n",name="web/assets/twins.json"
  if(save)fs.writeFileSync(path.join(root,name),raw,{flag:"wx"})
  else assert.equal(read(name).toString(),raw,"Unexpected twin grid")
  console.log("Verified four synthetic grids",raw.length,"bytes")
}
main().catch(e=>{console.error(e);process.exitCode=1})
