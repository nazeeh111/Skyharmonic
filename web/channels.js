/* Check two-channel audio before the pitch detector. The normal mix and
   original sample clock remain unchanged. A single side is used only after
   the listener explicitly selects it. No names or descriptive chunks. */
const SkyChannels=(()=>{
  "use strict"
  function check(ok){
    if(!ok)throw Error("Check the stereo recording and channel selection.")
  }
  // Compare AC energy in the arithmetic mean with the mean AC energy
  // of the individual channels. Remove DC in native one-second blocks
  // so a pair of constant offsets alone cannot trigger the warning.
  function meter(hz){
    let firstL=0,firstR=0,n=0,l=0,r=0,l2=0,r2=0,m2=0,energy=0,mix=0
    function finish(){
      if(n>1){
        energy+=Math.max(0,l2-l*l/n)+Math.max(0,r2-r*r/n)
        mix+=Math.max(0,m2-(l+r)*(l+r)/n)
      }
      n=l=r=l2=r2=m2=0
    }
    function add(a,b){
      if(!n){firstL=a;firstR=b}
      a-=firstL;b-=firstR
      l+=a;r+=b;l2+=a*a;r2+=b*b;m2+=(a+b)*(a+b)
      if(++n===hz)finish()
    }
    function cancelled(){
      finish()
      // At least 20 dB down. Ignore roundoff on constant float signals.
      return energy>1e-9&&mix<=.02*energy
    }
    return {add,cancelled}
  }
  function sample(view,p,w,floating){
    if(floating)return view.getFloat32(p,true)
    if(w===1)return (view.getUint8(p)-128)/128
    if(w===2)return view.getInt16(p,true)/32768
    if(w===3)return ((view.getUint16(p,true)|(view.getUint8(p+2)<<16))<<8)/2147483648
    return view.getInt32(p,true)/2147483648
  }
  // Intercept only aligned sample ranges requested by the original WAV
  // reader. It overlaps neighbouring chunks for resampling. Count every
  // input frame once but apply an explicit channel choice to both margins.
  function stereo(file,f,side){
    const meter0=meter(f.hz)
    const end=f.start+f.count*f.align,w=f.width
    let seen=f.start
    return {
      size:file.size,
      slice(a,b){
        const buf=file.slice(a,b)
        if(a<f.start||b>end)return buf
        check((a-f.start)%f.align===0&&(b-a)%f.align===0)
        return {async arrayBuffer(){
          const bytes=await buf.arrayBuffer()
          check(bytes.byteLength===b-a)
          const view=new DataView(bytes)
          if(side==="auto"){
            check(a<=seen)
            for(let j=Math.max(0,seen-a);j<view.byteLength;j+=f.align)
              meter0.add(sample(view,j,w,f.floating),sample(view,j+w,w,f.floating))
            seen=Math.max(seen,b)
          }else{
            // Blob.arrayBuffer returns a new buffer. Copy the selected side
            // there before the normal decoder, without modifying the source.
            const data=new Uint8Array(bytes),offset=side==="left"?0:w
            for(let j=0;j<data.length;j+=f.align)
              for(let i=0;i<w;i++)data[j+w-offset+i]=data[j+offset+i]
          }
          return bytes
        }}
      },
      cancelled(){
        check(side!=="auto"||seen===end)
        return side==="auto"&&meter0.cancelled()
      }
    }
  }
  function decoded(buffer,side){
    const n=buffer.numberOfChannels
    check(n>0&&["auto","mix","left","right"].includes(side))
    if(n===2){
      const left=buffer.getChannelData(0),right=buffer.getChannelData(1)
      if(side==="left"||side==="right")return side==="left"?left:right
      if(side==="auto"){
        const m=meter(buffer.sampleRate)
        for(let j=0;j<left.length;j++)m.add(left[j],right[j])
        if(m.cancelled())return null
      }
    }else check(side==="auto"||side==="mix")
    const mono=new Float32Array(buffer.length)
    for(let k=0;k<n;k++){
      const channel=buffer.getChannelData(k)
      for(let j=0;j<mono.length;j++)mono[j]+=channel[j]/n
    }
    return mono
  }
  async function run(task,progress=async()=>{}){
    check(task.type==="channels"&&Object.keys(task).sort().join()==="scan,side,type,wave"&&
      typeof task.scan==="boolean"&&["auto","mix","left","right"].includes(task.side))
    const file=task.wave,side=task.side
    const f=await SkyMatch.inspectWave(file)
    if(!task.scan&&f.seconds>120)throw Error("Choose Find flyovers to review this long recording first.")
    check(f.channels===2||side==="auto"||side==="mix")
    const adapter=f.channels===2&&side!=="mix"?stereo(file,f,side):null
    const y=await SkyMatch.readWave(adapter||file,fraction=>progress("Reading WAV",fraction*(task.scan ? .25 : 1)))
    if(adapter?.cancelled()){
      await progress("Review stereo channels",1)
      return {cancellation:true}
    }
    if(!task.scan)return {y}
    return SkyCompute.run({type:"scan",y},progress)
  }
  function worker(scope){
    scope.onmessage=async({data})=>{
      try{
        const result=await run(data,(message,fraction)=>scope.postMessage({message,fraction}))
        scope.postMessage({result},result.y?[result.y.buffer]:[])
      }catch(e){scope.postMessage({error:e instanceof Error&&e.name==="Error"?e.message:"Check the recording format."})}
    }
  }
  return {run,worker,decoded}
})()
