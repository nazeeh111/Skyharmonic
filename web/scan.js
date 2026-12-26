/* Proposal generation uses only the mono recording. Receiver coordinates,
   clocks, recorded metadata and flight data do not participate. */
const SkyScan=(()=>{
  "use strict"
  const M=SkyMatch,rate=M.rate
  const length=36,hop=12
  const guard=(ok,why)=>{if(!ok)throw Error(why)}
  const clamp=(x,a,b)=>Math.max(a,Math.min(x,b))
  function overview(y){
    const size=Math.min(2400,Math.ceil(y.length/256)),env=new Float32Array(size)
    let max=0
    for(let i=0;i<size;i++){
      const a=Math.floor(i*y.length/size),b=Math.floor((i+1)*y.length/size)
      let sq=0
      for(let j=a;j<b;j++)sq+=y[j]*y[j]
      env[i]=Math.sqrt(sq/(b-a));max=Math.max(max,env[i])
    }
    // Linear RMS relative to the loudest display bin, compressed for drawing.
    if(max>0)for(let i=0;i<size;i++)env[i]=Math.sqrt(env[i]/max)
    return env
  }
  function possible(frames){
    // At least as many frames as trace() needs must have a supported peak.
    let n=0
    for(const row of frames){
      for(let j=55;j<=row.length-50;j++){
        if(row[j]>=12&&row[j]-(row[j-9]+row[j+9])/2>8){n++;break}
      }
    }
    return n>=Math.max(24,.22*frames.length)
  }
  function candidate(frames,start,end){
    if(!possible(frames))return null
    const feature=M.trace(frames)
    if(feature.reason)return null
    const path=feature.path,low=path[0].t,high=path.at(-1).t,span=high-low
    const drift=M.drift(path)
    if(span<Math.min(12,(end-start)*.82)||drift<.003)return null
    const context=Math.min(1,span/(end-start))
    const support=path.length/frames.length
    // Looking in many windows increases false alarms. Require agreement
    // in a third of the frames before volunteering a segment to a listener.
    if(support<1/3)return null
    const strength=path.reduce((a,p)=>a+clamp(frames[p.i][Math.round(p.hz)]/32,0,1),0)/path.length
    // Prefer a long, well supported contour. Do not rank by relative volume.
    const score=context*support*(.4+.6*strength)*feature.falling
    return {start,end,score,support}
  }
  async function suggest(y,progress=()=>{}){
    const seconds=Math.floor(y.length/rate)
    guard(seconds>=12&&seconds<=2700,"Choose a recording between 12 seconds and 45 minutes.")
    const width=Math.min(length,seconds),last=seconds-width
    const picks=[],positions=[]
    for(let i=0;i<last;i+=hop)positions.push(i)
    positions.push(last)
    // Keep at most one window of unnormalized spectra. Frame centers are
    // exactly aligned across overlapping windows, including the final one.
    let remaining=[],at=0
    for(const [j,start] of positions.entries()){
      await progress(j/positions.length)
      const end=start+width
      remaining=remaining.slice((start-at)*4)
      const first=start*rate+remaining.length*1024
      const tail=y.subarray(first,end*rate)
      const rows=remaining.concat(M.powers(tail))
      remaining=rows;at=start
      const frames=M.whiten(rows.map(r=>r.slice()))
      const proposal=candidate(frames,start,end)
      if(proposal)picks.push(proposal)
    }
    const out=[]
    for(const p of picks.sort((a,b)=>b.score-a.score||a.start-b.start)){
      // Keep adjacent views of one long approach out of the same session.
      if(out.every(a=>Math.abs(a.start-p.start)>=90))out.push(p)
      if(out.length===3)break
    }
    await progress(1)
    return out
  }
  // Editing only changes windows in memory. Source samples stay unmodified.
  function check(windows,seconds){
    guard(windows.length>=1&&windows.length<=3,"Select one to three passes.")
    let previous=0
    for(const {start,end} of windows){
      guard(Number.isInteger(start)&&Number.isInteger(end)&&start>=0&&end<=seconds&&end<=2700,
        "Keep each pass inside the recording.")
      guard(end-start>=12&&end-start<=120,"Each pass must last 12–120 seconds.")
      guard(start>=previous,"Keep the passes in order, without overlap.")
      previous=end
    }
    return windows
  }
  function cut(y,windows,utc){
    check(windows,y.length/rate)
    return windows.map(({start,end})=>({y:y.slice(start*rate,end*rate),utc:utc+start,elapsed:start}))
  }
  function manual(windows,seconds){
    const last=windows.at(-1)?.end||0
    guard(windows.length<3,"The recording already has three passes.")
    guard(seconds-last>=12,"Leave at least 12 seconds after the last pass.")
    return {start:last,end:Math.min(last+length,Math.floor(seconds))}
  }
  // A reproducible continuous soundscape. The scanner receives only y, never
  // the event timing or the reference flight. Offset is from file sample 0.
  function demo(){
    const seconds=264,y=new Float32Array(rate*seconds)
    let seed=40963
    for(let i=0;i<y.length;i++){
      seed=(Math.imul(seed,1664525)+1013904223)>>>0
      y[i]=.016*(seed/4294967296-.5)
    }
    const t=[12,108,204],tracks=[]
    const utc=Date.UTC(2026,0,1,16,15)/1000
    for(const [i,start] of t.entries()){
      const pass=M.examplePass(i)
      for(let j=0;j<pass.y.length;j++){
        const gain=Math.min(1,j/rate,(pass.y.length-1-j)/rate)
        y[start*rate+j]+=pass.y[j]*gain
      }
      for(const track of pass.tracks)tracks.push(track.map(([s,...p])=>[s+start,...p]))
    }
    return {y,utc,tracks}
  }
  function demoTracks(tracks,start,seconds){
    return tracks.map(t=>t.map(([s,...p])=>[s-start,...p]))
      .filter(t=>t[0][0]<=seconds+30&&t.at(-1)[0]>=-30)
  }
  return {overview,suggest,check,cut,manual,demo,demoTracks}
})()
