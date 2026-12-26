/* This file and the local readers are the complete background job. The
   worker never receives names, receipts or raw clock/location file tags
   as solver inputs. Only explicit, reviewed capture settings are used. */
const SkyCompute=(()=>{
  "use strict"
  const M=SkyMatch
  async function run(task,progress){
    if(task.type==="predict"){
      if(Object.keys(task).some(k=>!["type","outside","tracks"].includes(k)))
        throw Error("The prediction must use isolated flanks only.")
      const result=await SkyForecast.fit(task.outside,task.tracks,(i,n,f)=>
        progress("Predicting from the outer sections",(i+f)/n))
      await progress("Prediction fixed",1)
      return result
    }
    if(task.type==="scan"){
      const y=task.y||await M.readWave(task.wave,f=>progress("Reading WAV",.25*f))
      const windows=await SkyScan.suggest(y,f=>progress("Finding falling tones",.25+.75*f))
      return {y,windows:windows.sort((a,b)=>a.start-b.start),overview:SkyScan.overview(y)}
    }
    if(task.type!=="match")throw Error("Unknown operation.")
    const items=task.items
    M.validateSession(items)
    const n=items.length
    let db=null
    for(const [i,data] of items.entries()){
      const label=n===1?"":"Pass "+(i+1)+" of "+n+" · "
      const report=(text,f)=>progress(label+text,(i+f)/n)
      await report("Measuring pitch",0)
      data.frames=M.spectrum(data.y)
      data.trace=M.trace(data.frames)
      // A manually fixed eligible cut can be tested even when the
      // middle spoils the full-pass trace. Do not screen its candidate
      // list using the audio we are about to hold out.
      if(!data.tracks&&(!data.trace.reason||data.y.length>=18*M.rate)){
        if(!db){
          await report("Opening traffic index",.04)
          db=await SkyLibrary.open(task.index)
        }
        await report("Checking nearby track coverage",.08)
        data.tracks=await M.nearby(db,data.area,data.y.length/M.rate)
      }
      data.result=await M.rank(data.trace,data.tracks,(j,total,f)=>
        report("Comparing path "+(j+1)+" of "+total,.12+.88*(j+f)/total))
    }
    await progress("Summarizing alternatives",1)
    return items
  }
  function worker(scope){
    scope.onmessage=async e=>{
      try{
        const result=await run(e.data,(message,fraction)=>scope.postMessage({message,fraction}))
        // Transfer the session waveform rather than make a second 45-minute copy.
        scope.postMessage({result},result.y?[result.y.buffer]:[])
      }catch(error){
        scope.postMessage({error:error instanceof Error&&error.name==="Error"?error.message:"Check the recording format and the archive file."})
      }
    }
  }
  return {run,worker}
})()
