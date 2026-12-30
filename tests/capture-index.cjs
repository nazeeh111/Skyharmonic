// Independent check of the bytes in a saved .sky index. No sidecar JSON,
// map coordinates, or original provider response is needed for this test.
"use strict"
const assert=require("node:assert/strict"),fs=require("node:fs")
const {inflateSync}=require("node:zlib"),{createHash}=require("node:crypto")
const verify=(ok)=>assert.ok(ok,"Saved index and replay disagree")
async function inspect(file){
  const bytes=async(start,n)=>Buffer.from(await file.slice(start,start+n).arrayBuffer())
  verify(file.size>52)
  const tail=await bytes(file.size-44,44),length=tail.readUInt32LE(32)
  verify(tail.toString("ascii",36)==="SKYTRK01"&&length>0&&length<=file.size-52&&length<=128*2**20)
  const packed=await bytes(file.size-44-length,length)
  verify(createHash("sha256").update(packed).digest().equals(tail.subarray(0,32)))
  const data=JSON.parse(inflateSync(packed,{maxOutputLength:128*2**20}))
  const frames=data.summary.source.frames
  assert(data.summary.source.kind==="snapshot"&&frames?.length,"SKY_SNAPSHOTS needs a .sky archive of saved replies")
  verify(data.point_bytes===30)
  const directory=new Map(data.flights.map(row=>[row[0],row]))
  const cache=new Map()
  async function positions(id){
    if(cache.has(id))return cache.get(id)
    const row=directory.get(id)
    verify(!!row)
    const start=row[12],size=row[13]
    verify(start>=8&&size>=4&&size<=24000000&&start+size<=file.size-44-length)
    const raw=await bytes(start,size),track=new Map()
    for(let p=0;p<size;){
      const n=raw.readUInt32LE(p)
      p+=4
      verify(n>0&&p+n<=size)
      const part=inflateSync(raw.subarray(p,p+n),{maxOutputLength:30*15000})
      verify(part.length%30===0)
      for(let j=0;j<part.length;j+=30){
        const t=part.readDoubleLE(j)
        verify(!track.has(t))
        track.set(t,[part.readInt32LE(j+8),part.readInt32LE(j+12)])
      }
      p+=n
    }
    verify(track.size===row[8])
    if(cache.size>=256)cache.delete(cache.keys().next().value)
    cache.set(id,track)
    return track
  }
  return {frames,positions}
}
module.exports=async function checkSaved(path,s,$,originals=null){
  const file=typeof path==="string"?await fs.openAsBlob(path):path,expected=await inspect(file)
  const frames=expected.frames
  await s.addLocal(file)
  const picker=$("capture-picker")
  assert(!picker.hidden&&$("day").value.startsWith("disk-"))
  const choices=[...picker.querySelectorAll("option")].slice(1)
  verify(choices.length===frames.length&&Number(choices.at(-1).value)===s.clock())
  // Every timestamp in both directions, including empty responses.
  const forward=Array.from(frames.keys()),order=[...forward.slice().reverse(),...forward.slice(1)]
  const paired=originals&&originals.length===frames.length&&originals.every((r,i)=>r.stats.utc===frames[i][0])
  let positions=0
  for(const i of order){
    const [t,points]=frames[i],available=new Map(points)
    verify(Number(choices[i].value)===t)
    picker.value=choices[i].value
    await picker.onchange({target:picker})
    verify(s.clock()===t)
    const shown=s.onscreen(),unique=new Set()
    verify(available.size?shown.length>0:shown.length===0)
    if(paired)verify(available.size===originals[i].stats.eligible)
    for(const {f,match} of shown){
      verify(available.has(f.id)&&!unique.has(f.id))
      unique.add(f.id)
      const at=available.get(f.id),p=(await expected.positions(f.id)).get(at)
      verify(!!p&&match.exact&&match.p[0]===at&&match.reportAge>=0&&match.reportAge<=90.001)
      verify(Math.abs(match.reportAge-(t-at))<1e-7)
      verify(Math.round(match.p[1]*1e6)===p[0]&&Math.round(match.p[2]*1e6)===p[1])
      if(paired){
        const source=originals[i].flights.find(v=>v.hex===f.hex&&v.call===f.call)
        verify(source&&source.points[0][0]===at)
        verify(Math.abs(source.points[0][1]-match.p[1])<1e-6&&Math.abs(source.points[0][2]-match.p[2])<1e-6)
      }
      positions++
    }
    if(shown.length)verify(!!s.focus())
    if(s.focus()){
      const present=available.has(s.focus().id)
      assert.equal($("support").textContent,present?"Reported":"No position")
      if(present)assert($("timing").textContent.includes("Age in snapshot"))
    }
    assert(!$("reply-info").disabled)
    assert.equal($("reply-back").disabled,i===0)
    assert.equal($("reply-next").disabled,i===frames.length-1)
    $("reply-info").click()
    assert($("reply-current").textContent.includes("Saved reply "+(i+1)+" of "+frames.length))
    const values=Object.fromEntries(Array.from($("dialog-body").querySelectorAll(".reply-summary div"),
      node=>[node.querySelector("dt").textContent,node.querySelector("dd").textContent]))
    verify(Number(values["Present now"].replace(/[^0-9]/g,""))===available.size)
    $("dismiss").click()
  }
  verify(positions>0)
  console.log("PASS ·",frames.length,"saved responses ·",positions,"mapped observations checked against index bytes"+(paired?" and paired originals":" without sidecar files"))
}

// Use the same CLI that people run from the downloaded package. The
// reply clocks straddle midnight and the two tracks never overlap.
module.exports.fixture=()=>{
  const {execFileSync}=require("node:child_process")
  const bytes=execFileSync(process.env.PYTHON||"python3",["-B","-S","-c",`
import json, subprocess, sys, tempfile
from pathlib import Path
root=Path(".local")
root.mkdir(exist_ok=True,mode=0o700)
with tempfile.TemporaryDirectory(dir=root,ignore_cleanup_errors=True) as d:
    t=1767225600.375
    folder=Path(d)
    a=dict(hex='a12345',type='adsb_icao',flight='UAL42',t='B738',
           lat=20.1,lon=179.95,alt_baro=32000,seen_pos=.25,gs=400,track=359)
    b=dict(a,hex='a12346',flight='DAL43',lon=-179.95,seen_pos=87)
    files=[]
    for i,ac in enumerate([[],[a],[],[b],[]]):
        name=folder/(str(i)+'.json')
        name.write_text(json.dumps(dict(now=t+30*(i-2),ac=ac)))
        files.append(name)
    out=folder/'replies.sky'
    subprocess.run([sys.executable,'-B','-S','-m','sky.live',*reversed(files),'--output',out],
                   stdout=subprocess.DEVNULL,check=True)
    sys.stdout.buffer.write(out.read_bytes())
`])
  return new Blob([bytes])
}
