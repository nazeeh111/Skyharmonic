/* An exact, synthetic position and clock ambiguity. No inputs from user
   media, the flight library, the system clock or any real location. */
const SkyTwins=(()=>{
  "use strict"
  const step=78.125,c=340,side=18*step,duration=56,crossing=24
  const positions=[-1,1].map(k=>({x:k*side,y:k*side,offset:k*18}))
  const separation=2*side*Math.SQRT2
  function flights(turn){
    if(!Number.isInteger(turn)||turn<0||turn>180)throw Error("Choose a turn from 0 to 180 degrees.")
    const angle=turn*Math.PI/180
    const cos=Math.cos(angle),sin=Math.sin(angle)
    return [{u:step,v:0,h:1040,hz:237},{u:0,v:step,h:1220,hz:184},
      {u:step*(cos-sin),v:step*(cos+sin),h:1450,hz:219}]
  }
  // Solve the arrival equation at each listener independently. No
  // approximate fit or equality assertion is used in synthesis.
  function motion(f,p){
    const speed=Math.hypot(f.u,f.v),b=speed/c
    const near=crossing+(p.x*f.u+p.y*f.v)/(speed*speed)
    const slant=Math.hypot(f.h,(p.x*f.v-p.y*f.u)/speed)
    const base=1-b*b,term=base*(slant/c)**2
    return t=>{
      const x=t+p.offset-near
      const u=(x-Math.sqrt((b*x)**2+term))/base
      const range=Math.sqrt(slant*slant+(speed*u)**2)
      const ratio=1/(1+speed*speed*u/(c*range))
      return {range,emission:near+u,hz:f.hz*ratio}
    }
  }
  function compare(f){
    const [a,b]=positions.map(p=>motion(f,p))
    const points=[]
    let low=Infinity,high=-Infinity,gap=0
    for(let t=.375;t<=duration-.375;t+=.25){
      const x=a(t).hz,y=b(t).hz
      points.push({t,a:x,b:y})
      gap=Math.max(gap,Math.abs(x-y))
      low=Math.min(low,x/y);high=Math.max(high,x/y)
    }
    // 'required' holds the actually generated A curve fixed. 'common'
    // instead permits a new received curve in both models.
    return {points,gap,required:(high-low)/(high+low),common:Math.tanh(.25*Math.log(high/low))}
  }
  function signal(f,p){
    const rate=SkyMatch.rate,values=new Float32Array(duration*rate),proc=motion(f,p)
    for(let i=0;i<values.length;i++){
      const {range,emission}=proc(i/rate)
      values[i]=.18*f.h/range*Math.sin(2*Math.PI*f.hz*emission)
    }
    return values
  }
  function items(turn){
    return flights(turn).map((f,i)=>{
      const track=Array.from({length:63},(_,j)=>{
        const t=4*j-96
        return [t,(t-crossing)*f.u,(t-crossing)*f.v,f.h]
      })
      return {tracks:[track],utc:Date.UTC(2026,0,1,16,15)/1000+i*480,y:signal(f,positions[0])}
    })
  }
  return {positions,duration,separation,flights,motion,compare,signal,items}
})()
