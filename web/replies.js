/* Only compare what the two responses actually contained. The map and its
   interpolated timeline are never inputs to a response comparison. */
const SkyReplies=(()=>{
  "use strict"
  function locate(times,at){
    let a=0,b=times.length
    while(a<b){
      const m=Math.floor((a+b)/2)
      if(times[m]<at)a=m+1
      else b=m
    }
    const exact=a<times.length&&at===times[a],after=a+Number(exact)
    return {current:exact?a:-1,before:a?times[a-1]:null,after:after<times.length?times[after]:null}
  }
  function compare(earlier,current,now){
    const q={newer:0,repeated:0,older:0,added:0,missing:0,count:current.size,median:null}
    const ages=[]
    for(const [id,t] of current){
      if(!Number.isFinite(t)||t>now)throw Error("Invalid response clock")
      ages.push(now-t)
      if(!earlier)continue
      if(!earlier.has(id))q.added++
      else if(t>earlier.get(id))q.newer++
      else if(t===earlier.get(id))q.repeated++
      else q.older++
    }
    if(earlier)for(const id of earlier.keys())if(!current.has(id))q.missing++
    ages.sort((a,b)=>a-b)
    const m=(ages.length-1)/2
    if(ages.length)q.median=(ages[Math.floor(m)]+ages[Math.ceil(m)])/2
    return q
  }
  function change(earlier,current,id){
    if(!earlier)return null
    if(!current.has(id))return earlier.has(id)?"Missing now":"Absent in both"
    if(!earlier.has(id))return "New to this reply"
    const d=current.get(id)-earlier.get(id)
    return !d?"Repeated time":(Math.abs(d)<.001?"<0.001":Number(Math.abs(d).toFixed(3)))+" s "+(d<0?"older":"newer")
  }
  function largestReversal(earlier,current){
    let worst=null,delta=0
    if(earlier)for(const [id,t] of current){
      if(earlier.has(id)&&earlier.get(id)-t>delta){
        worst=id;delta=earlier.get(id)-t
      }
    }
    return worst
  }
  // No upload, public response or microphone is needed for the demonstration.
  function example(){
    const t=Date.UTC(2026,0,1,16,15)/1000
    const paths=[
      [40.78,-74.36,.0003,.0021,82],[40.60,-73.71,.0014,-.0012,327],
      [40.95,-73.99,-.0014,-.0011,211],[40.53,-74.18,.0008,.0018,60],
      [40.82,-73.58,-.0003,-.0022,260]]
    const obs=(id,step)=>{
      const [lat,lon,north,east,bearing]=paths[id],at=t+step
      return {id:id+1,hex:"X"+String(id+1).padStart(5,"0"),call:"SIM"+(301+id),
        name:"Illustrative civil aircraft",model:"DEMO",reg:"DEMO-"+(id+1),n:1,gaps:0,covered:0,max_gap:0,t0:at,t1:at,
        points:[[at,lat+north*step,lon+east*step,4400+id*1900,346,bearing,0,null,false]]}
    }
    return [
      [0,[[0,-.5],[1,-2]]],
      [20,[[0,19],[1,8],[2,17],[3,15]]],
      [40,[]],
      [60,[[0,59],[1,58],[2,54],[3,56]]],
      [80,[[0,78],[1,58],[2,41],[4,79]]]
    ].map(([d,records])=>({stats:{utc:t+d},flights:records.map(r=>obs(...r))}))
  }
  return {locate,compare,change,largestReversal,example}
})()
