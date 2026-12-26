/* Optional listening comparison, never fed back into the measurement.
   The recorded waveform stays immutable. Retiming applies to all sound in
   the clip, including noise and any other aircraft. */
const SkyListening=(()=>{
  "use strict"
  const M=SkyMatch,rate=2*M.rate
  function correction(fit,duration){
    if(!fit)return null
    const track=fit.track,parts=M.prepare(track)
    if(!parts.length||parts.length!==track.length-1||parts.some(a=>a.speed>=fit.c**2))return null
    const start=M.soundAt(track,fit,0),end=M.soundAt(track,fit,duration)
    if(!start||!end||!(end.emission>start.emission))return null
    // Emission is monotonic for subsonic paths. Traversing the trajectory
    // in emission time gives the corresponding sample in the original file.
    let j=0
    function cursor(t){
      const u=t+start.emission
      while(j>0&&u<parts[j].t)j--
      while(j+1<parts.length&&u>parts[j].end)j++
      const a=parts[j],dt=u-a.t
      const dx=a.x+dt*a.u-fit.x,dy=a.y+dt*a.v-fit.y,dz=a.z+dt*a.w
      return Math.max(0,Math.min(duration,u+Math.sqrt(dx*dx+dy*dy+dz*dz)/fit.c-fit.offset))
    }
    const from=t=>M.soundAt(track,fit,t).emission-start.emission
    return {cursor,from,seconds:end.emission-start.emission}
  }
  function render(y,model){
    const seconds=model?model.seconds:y.length/M.rate
    const samples=new Float32Array(Math.round(seconds*rate))
    for(let j=0;j<samples.length;j++){
      const t=model?model.cursor(j/rate)*M.rate:j/2
      const i=Math.floor(t),a=t-i
      samples[j]=.55*((1-a)*(y[i]||0)+a*(y[i+1]||0))
    }
    return samples
  }
  return {correction,render,rate}
})()
