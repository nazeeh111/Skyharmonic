/* Auditory display of pitch ratios. The starting frequency and duration
   are fixed so only the change differs between the two illustrations. */
const SkyInterval=(()=>{
  "use strict"
  const rate=SkyMatch.rate,base=240,length=rate,gap=rate/4
  const usable=v=>Number.isFinite(v)&&base*(1+v/100)>=55&&base*(1+v/100)<=1200
  function available(predicted,observed=null){
    return usable(predicted)&&(observed===null||usable(observed))
  }
  function render(predicted,observed=null){
    if(!available(predicted,observed))return null
    const changes=observed===null?[predicted]:[predicted,observed]
    const samples=new Float32Array(length*changes.length+gap*(changes.length-1))
    for(const [index,change] of changes.entries()){
      const u=Math.log1p(change/100),begin=index*(length+gap)
      for(let i=0;i<length;i++){
        const t=i/rate
        const cycles=base*(u===0?t:Math.expm1(u*t)/u)
        const fade=Math.sin(Math.PI/2*Math.min(1,i/130,(length-1-i)/130))**2
        samples[begin+i]=.22*fade*Math.sin(2*Math.PI*cycles)
      }
    }
    return samples
  }
  return {available,render,rate,length,base,gap}
})()
