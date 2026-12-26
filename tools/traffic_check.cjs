// Virtual receivers only. No recording input, returned locations or real
// identifiers. The production reader is run on a specific archived UTC day.
const fs=require("node:fs"),vm=require("node:vm"),assert=require("node:assert/strict")
const load=(file,name)=>vm.runInThisContext(fs.readFileSync("web/"+file+".js","utf8")+";"+name)
load("map","SkyMap")
const L=load("library","SkyLibrary"),M=load("inference","SkyMatch")
load("scan","SkyScan")
const spec=require("../results/traffic.json"),airports=require("../web/assets/airports.json")
const stations=["SFO","JFK","LHR","HND"],hours=[1,7,13,19]
const zero=Date.UTC(2026,11,15)/1000,seconds=36
const round=x=>Math.round(1e4*x)/1e4
function generated(track,truth,lead=0,seedOffset=0){
  const {x,y,c,offset,tone,index}=truth
  let seed=276041+index
  const out=new Float32Array((seconds+2*lead)*M.rate)
  const dist=p=>Math.hypot(p[1]-x,p[2]-y,p[3])
  const heard=p=>p[0]+dist(p)/c
  const start=track?heard(track[0]):Infinity,end=track?heard(track.at(-1)):-Infinity
  let i=1
  for(let j=0;j<out.length;j++){
    const t=j/M.rate-lead
    if(!t)seed=176041+index+seedOffset
    seed=(Math.imul(seed,1664525)+1013904223)>>>0
    out[j]=.08*(seed/4294967296-.5)+.04*Math.sin(2*Math.PI*127*t)
    const receive=t+offset
    if(receive<start||receive>end)continue
    while(i+1<track.length&&heard(track[i])<receive)i++
    const a=track[i-1],b=track[i]
    let l=0,r=1
    // Invert travel time independently by bisection instead of using the
    // analytic ratio in the production engine.
    for(let k=0;k<25;k++){
      const m=(l+r)/2
      const delay=Math.hypot(a[1]+(b[1]-a[1])*m-x,a[2]+(b[2]-a[2])*m-y,a[3]+(b[3]-a[3])*m)/c
      if(a[0]+(b[0]-a[0])*m+delay<receive)l=m
      else r=m
    }
    const emit=a[0]+(b[0]-a[0])*(l+r)/2
    const phase=2*Math.PI*tone*(emit+.004*Math.sin(.78*emit))
    out[j]+=Math.min(.19,360/Math.max(1,(receive-emit)*c))*
      (Math.sin(phase)+.2*Math.sin(2*phase))
  }
  return out
}
function scene(tracks,index){
  const truth={
    x:5000*Math.sin(index*2.27+.4),y:4800*Math.cos(index*3.48+.5),
    offset:[-13,9,18,-6][index%4],c:[337,343,341,339][(index+Math.floor(index/4))%4],
    tone:170+(index*47)%180,index
  }
  const {x,y,c,offset}=truth
  const range=p=>Math.hypot(p[1]-x,p[2]-y,p[3])
  const arrival=p=>p[0]+range(p)/c
  let best=-1,nearest=8000
  for(const [i,track] of tracks.entries()){
    if(arrival(track[0])>offset||arrival(track.at(-1))<offset+seconds)continue
    // A report near mid-clip generates the tone, even if its motion is
    // unfavorable. Never select using the extracted pitch or fit.
    for(const p of track){
      if(Math.abs(arrival(p)-offset-seconds/2)>8||p[3]<150)continue
      const r=range(p)
      if(r<nearest){nearest=r;best=i}
    }
  }
  const audio=generated(tracks[best],truth)
  return {truth,target:best,trace:M.trace(M.spectrum(audio)),tracks}
}
function score({truth,target,trace,tracks},res){
  const cell=Math.floor((truth.x+10000)/M.step)+M.G*Math.floor((truth.y+10000)/M.step)
  const stat=res.all
  return {
    id:"V"+String(truth.index+1).padStart(2,"0"),fragments:tracks.length,
    generated:target!==-1,proposed:!trace.reason,answered:!!stat,
    retained:!!res.matches?.some(m=>m.id===target),top:res.matches?.[0]?.id===target,
    spatial:!!stat?.region[cell],temporal:!!stat&&truth.offset>=stat.lo&&truth.offset<=stat.hi,
    joint:M.supports(res,cell,truth.offset),
    outcome:stat?"answer":trace.reason?"pitch":!tracks.length?"no paths":!res.reject?"sweep":
      res.reject.shape?"fit":"coverage",
    area:stat?round(stat.area):null,timeWidth:stat?stat.hi-stat.lo:null
  }
}
// Keep the same virtual receiver, target and signal model. Move just
// the cut, using the target geometry (an oracle sensitivity analysis).
async function recut(db,origin,data){
  const {truth,target,tracks}=data
  if(target<0)return data
  const {x,y,c,offset}=truth,source=tracks[target]
  const range=p=>Math.hypot(p[1]-x,p[2]-y,p[3])
  const heard=p=>p[0]+range(p)/c-offset
  const nearest=source.filter(p=>p[3]>=150).reduce((a,b)=>range(a)<range(b)?a:b)
  const lo=Math.ceil(heard(source[0])),hi=Math.floor(heard(source.at(-1))-seconds)
  assert(lo<=0&&hi>=0)
  const shift=Math.max(lo,Math.min(hi,Math.round(heard(nearest)-seconds/2)))
  const adjusted=source.map(([t,...p])=>[t-shift,...p])
  const audio=generated(adjusted,truth)
  const utc=origin.utc+shift
  const candidates=await M.nearby(db,{...origin,utc},seconds)
  const wrong=await M.nearby(db,{...origin,utc:utc+7200},seconds)
  const match=candidates.findIndex(t=>t.some(([s,e,n,h])=>
    Math.abs(s+shift-nearest[0])<1e-6&&e===nearest[1]&&n===nearest[2]&&h===nearest[3]))
  assert(match>=0,"Source fragment unavailable at shifted time")
  return {truth,target:match,trace:M.trace(M.spectrum(audio)),tracks:candidates,wrong}
}
// Fixed and automatic comparisons must hear identical central samples.
// A virtual file always starts 72 s before the original fixed window.
async function automatic(db,origin,data,other){
  const lead=72,{truth,target,tracks}=data
  const source=tracks[target],y=generated(source,truth,lead)
  const original=generated(source,truth)
  assert.deepEqual(y.subarray(lead*M.rate,(lead+seconds)*M.rate),original)
  const [best]=await SkyScan.suggest(y)
  if(!best)return {...data,trace:{reason:"No suggestion."},tracks:[],wrong:[],swap:[]}
  const [clip]=SkyScan.cut(y,[best],origin.utc-lead)
  const shift=clip.utc-origin.utc
  const candidates=await M.nearby(db,{...origin,utc:clip.utc},seconds)
  const wrong=await M.nearby(db,{...origin,utc:clip.utc+7200},seconds)
  const swap=await M.nearby(db,{...other,utc:other.utc+shift},seconds)
  // Match on a shared report. Never output an identifier or observation.
  const match=source?candidates.findIndex(t=>t.some(([s,x,y,z])=>source.some(p=>
    Math.abs(p[0]-s-shift)<1e-6&&x===p[1]&&y===p[2]&&z===p[3]))):-1
  const trace=M.trace(M.spectrum(clip.y))
  assert(!trace.reason)
  return {truth,target:source&&match<0?-2:match,trace,tracks:candidates,wrong,swap}
}
// Fresh software checks on other airports and UTC hours. Give each
// opportunity a nearby virtual receiver. No sound or fitted result may
// guide which aircraft generates the test.
function transfer(tracks,index){
  const offset=[-17,14,-9,7,21,-8,12,-23][index]
  const c=[336,343,339,346][index%4],tone=180+11*index
  const truth={x:0,y:0,offset,c,tone,index}
  let target=-1,least=6
  for(const [id,track] of tracks.entries()){
    for(const p of track){
      const [,e,n,h]=p
      if(Math.max(Math.abs(e),Math.abs(n))>9000||h<1000||h>5000)continue
      const x=e+500*Math.sin(index+.4),y=n+500*Math.cos(index+.4)
      const hear=r=>r[0]+Math.hypot(r[1]-x,r[2]-y,r[3])/c-offset
      const d=Math.abs(hear(p)-seconds/2)
      if(d>=least||hear(track[0])>0||hear(track.at(-1))<seconds)continue
      least=d;target=id;truth.x=x;truth.y=y
    }
  }
  const audio=generated(tracks[target],truth,0,800000)
  return {truth,target,trace:M.trace(M.spectrum(audio)),tracks}
}
async function run(path,mode){
  const scan=mode==="--scan",check=mode==="--transfer"
  const fd=fs.openSync(path,"r")
  const file={size:fs.fstatSync(fd).size,slice(a,b){
    return {arrayBuffer:async()=>{
      const v=new Uint8Array(b-a)
      assert.equal(fs.readSync(fd,v,0,v.length,a),v.length)
      return v.buffer
    }}
  }}
  const db=await L.open(file)
  assert.equal(db.summary.source.release,spec.archive_release)
  assert.equal(db.summary.positions,spec.aggregate.positions)
  assert.deepEqual(db.summary.source.sha256,spec.parts_sha256)
  const groups=check?{transfer:[]}:scan?{automatic:[]}:{fixed:[],centred:[]}
  const origins=(check?["ORD","ATL","AMS","DXB"]:stations).flatMap(station=>{
    const hub=airports.find(a=>a[0]===station)
    return (check?[4,16]:hours).map(hour=>({lat:hub[6],lon:hub[5],height:0,utc:zero+3600*hour}))
  })
  for(const [index,origin] of origins.entries()){
    const tracks=await M.nearby(db,origin,seconds)
    const data=check?transfer(tracks,index):scene(tracks,index)
    if(check){
      data.wrong=await M.nearby(db,{...origin,utc:origin.utc+7200},seconds)
      groups.transfer.push(data)
    }else if(scan){
      const other=origins[(index+1)%origins.length]
      groups.automatic.push(await automatic(db,origin,data,other))
    }else{
      data.wrong=await M.nearby(db,{...origin,utc:origin.utc+7200},seconds)
      groups.fixed.push(data)
      groups.centred.push(await recut(db,origin,data))
    }
    console.error("Prepared window",index+1,"of",origins.length)
  }
  fs.closeSync(fd)
  return groups
}
async function scoreAll(scenes,label){
  const rows=[]
  for(const s of scenes){
    const {truth,trace,tracks,wrong,target}=s
    const r=await M.rank(trace,tracks)
    const row=score(s,r)
    if(label==="transfer")row.id="T"+row.id.slice(1)
    const other=scenes[(truth.index+1)%scenes.length]
    row.missing=target===-1?null:!!(await M.rank(trace,tracks.filter((_,i)=>i!==target))).all
    assert.equal(row.missing===true,target!==-1&&!!r.matches?.some(m=>m.id!==target))
    row.wrong=!!(await M.rank(trace,wrong)).all
    row.swap=!!(await M.rank(trace,s.swap||other.tracks)).all
    rows.push(row)
    console.error(label,row.id,row.outcome,"of",scenes.length)
  }
  return rows
}
// Replay the exact control inputs and distinguish an early return from
// reaching the first grid evaluation. The progress callback stops this
// separate audit. The score runs above always finish all comparisons.
async function stage(trace,tracks){
  const started=Symbol()
  try{
    await M.rank(trace,tracks,()=>{throw started})
  }catch(error){
    if(error===started)return "compared"
    throw error
  }
  if(trace.reason)return "signal"
  if(!tracks.length)return "empty"
  assert(M.drift(trace.path)<.003)
  return "sweep"
}
async function auditAll(scenes,label){
  const rows=[]
  for(const [i,s] of scenes.entries()){
    const {truth,trace,tracks,wrong,target}=s
    assert.equal(i,truth.index)
    const other=scenes[(i+1)%scenes.length]
    rows.push({
      id:(label==="transfer"?"T":"V")+String(i+1).padStart(2,"0"),
      primary:await stage(trace,tracks),
      missing:target===-1?"inapplicable":await stage(trace,tracks.filter((_,i)=>i!==target)),
      wrong:await stage(trace,wrong),
      swap:await stage(trace,s.swap||other.tracks)
    })
  }
  return rows
}
async function main(path,mode){
  const audit=mode==="--audit"
  const result={source:spec.archive_release}
  for(const which of audit?[undefined,"--scan","--transfer"]:[mode]){
    const groups=await run(path,which)
    for(const [key,scenes] of Object.entries(groups)){
      result[key]=audit?await auditAll(scenes,key):await scoreAll(scenes,key)
    }
  }
  process.stdout.write(JSON.stringify(result,null,2)+"\n")
}
assert(process.argv.length===3||process.argv.length===4&&["--scan","--transfer","--audit"].includes(process.argv[3]),
  "Expected an archive path and optionally --scan, --transfer or --audit")
main(process.argv[2],process.argv[3]).catch(e=>{console.error(e.message);process.exitCode=1})
