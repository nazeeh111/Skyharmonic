// Recreate the misleading pair demonstration from the pinned generator.
// Cross-check measured witnesses by a second, bisection-based motion model.
"use strict"
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path")
const root=path.resolve(__dirname,"..")
const read=p=>fs.readFileSync(path.join(root,p))
const {C,simulate}=require("./continuous.cjs")
const S=new Function("SkyContinuous",read("web/cover.js")+";return SkyCover")(C)
const ledger=JSON.parse(read("results/continuous.json")).rows
const files=["inference","limits","continuous","cover","simulation"]
const inputs=Object.fromEntries(files.map(k=>[k,require("node:crypto").createHash("sha256").update(read("web/"+k+".js")).digest("hex")]))
function allowed(points,path,c,receiver){
  let low=Infinity,high=-Infinity
  const [start,x,y,z]=path[0]
  const [end,e,n,h]=path.at(-1)
  const u=(e-x)/(end-start),v=(n-y)/(end-start)
  assert.equal(h,z)
  for(const [time,a,b,r] of path){
    assert(Math.hypot(a-x-(time-start)*u,b-y-(time-start)*v,r-z)<1e-6)
  }
  const range=t=>Math.hypot(x-receiver.x+t*u,y-receiver.y+t*v,z)
  const passes=t=>start+t+range(t)/c
  for(const p of points){
    const t=receiver.t+.375+p.i/4
    let a=0,b=end-start
    if(t<passes(a)||t>passes(b))return false
    for(let j=0;j<52;j++){
      const mid=(a+b)/2
      if(passes(mid)>t)b=mid;else a=mid
    }
    const dot=(x-receiver.x+a*u)*u+(y-receiver.y+a*v)*v
    const ratio=c/(c+dot/range(a))
    if(!(ratio>1/1.93&&ratio<1.55))return false
    low=Math.min(low,p.hz/ratio)
    high=Math.max(high,p.hz/ratio)
    if(high*.98>low*1.02+1e-7)return false
  }
  return true
}
async function main(){
  const save=process.argv[2]==="--write"
  assert(process.argv.length===2||save&&process.argv.length===3)
  const data={inputs}
  let total=0
  for(const seed of [111,104,705]){
    const {arms}=simulate(seed,seed+1)
    for(const key of seed===111?["both","swapped"]:["swapped"]){
      const passes=arms[key]
      const result=await S.run({type:"continuous",passes,budget:200})
      const known=ledger.find(q=>q.seed===seed&&q.budget===200&&q.key===key)
      for(const k of ["state","depth","seen","retained","witnesses","stopped"])assert.equal(result[k],known[k])
      for(const k of ["space","time"])assert(known[k][0]<=result[k][0]&&known[k][1]>=result[k][1])
      assert.equal(result.points.length,result.witnesses*3)
      assert.equal(result.boxes.length,result.retained*3)
      const count=Math.min(51,result.witnesses)
      for(let i=0;i<count;i++){
        const j=Math.round(i*(result.witnesses-1)/(count-1))
        const p=S.unpack(result.points,j)
        for(const pass of passes)assert(pass.tracks.some(path=>[333,340,347].some(c=>allowed(pass.points,path,c,p))))
        total++
      }
      if(seed===111)data[key]={...result,points:Array.from(result.points),boxes:Array.from(result.boxes)}
      console.log("Confirmed",seed,key,count,"two-pass witnesses",result.state)
    }
  }
  const target="web/assets/precision.json",text=JSON.stringify(data)+"\n"
  if(save)fs.writeFileSync(path.join(root,target),text,{flag:"wx"})
  else assert.equal(read(target).toString(),text)
  console.log("PASS ·",total,"position-time pairs independently verified by bisection.")
}
main().catch(e=>{console.error(e);process.exitCode=1})
