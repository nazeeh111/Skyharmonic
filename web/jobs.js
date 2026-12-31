/* One local job at a time. Both paths run exactly the same computation.
   A worker may be unavailable on a file URL or in an embedded web view. */
const SkyJobs=(()=>{
  "use strict"
  let cancelJob=null
  function cancel(){
    if(cancelJob)cancelJob()
  }
  async function start(task,report){
    cancel()
    let stale=false,worker=null,url=null,abort=null
    const cancelThis=()=>{
      stale=true
      if(worker)worker.terminate()
      if(abort)abort(new Error("Cancelled"))
    }
    cancelJob=cancelThis
    try{
      if(typeof Worker!=="undefined"&&typeof URL.createObjectURL==="function"){
        const entry=task.type==="channels"?"SkyChannels":task.type==="reach"?"SkyFixedAnswer":task.type==="transfer"?"SkySignature":task.type==="continuous"?"SkyCover":task.type==="limits"?"SkyLimits":task.type==="envelope"?"SkyEnvelope":"SkyCompute"
        const source=document.getElementById("compute").textContent+"\n"+entry+".worker(self)"
        try{
          url=URL.createObjectURL(new Blob([source],{type:"text/javascript"}))
          worker=new Worker(url)
        }catch{ /* fall back to the in-page implementation */ }
      }
      if(worker){
        const result=await new Promise((resolve,reject)=>{
          abort=reject
          worker.onmessage=({data})=>{
            if(stale)return
            if(data.error)reject(Error(data.error))
            else if(data.result)resolve(data.result)
            else report(data.message,data.fraction)
          }
          worker.onerror=e=>{e.preventDefault();resolve(null)}
          worker.onmessageerror=()=>reject(Error("The browser could not read this result. Try a shorter recording."))
          try{worker.postMessage(task)}catch{resolve(null)}
        })
        if(result)return result
        worker.terminate();worker=null
      }
      let latest=-Infinity
      const engine=task.type==="channels"?SkyChannels:task.type==="reach"?SkyFixedAnswer:task.type==="transfer"?SkySignature:task.type==="continuous"?SkyCover:task.type==="limits"?SkyLimits:task.type==="envelope"?SkyEnvelope:SkyCompute
      return await engine.run(task,async(message,fraction)=>{
        if(stale)throw Error("Cancelled")
        const now=performance.now()
        if(now-latest<20&&fraction<1)return
        latest=now;report(message,fraction)
        await new Promise(resolve=>setTimeout(resolve,0))
        if(stale)throw Error("Cancelled")
      })
    }finally{
      if(cancelJob===cancelThis)cancelJob=null
      if(worker)worker.terminate()
      if(url)URL.revokeObjectURL(url)
    }
  }
  return {start,cancel}
})()
