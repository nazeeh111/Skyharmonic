/* Retarded-time motion bounds over a whole square. Work only on a
   reviewed trace and its authorized paths. All positions are relative.
   See docs/enclosure-design.md for the relaxation and its limits. */
const SkyEnvelope=(()=>{
  "use strict"
  const M=SkyMatch,L=SkyLimits,G=M.G,N=G*G,H=61,P=M.probes
  const {INF,MAX}=L
  const edge=M.step/2,radius=Math.SQRT2*edge
  const low=Math.log(.5),high=Math.log(1.55)
  const stopAt=Math.log(1.051/.949)
  const empty=n=>new Uint16Array(n).fill(INF)
  function ensure(ok){if(!ok)throw Error("Incomplete search data.")}
  function prepare(p){
    ensure(p&&Array.isArray(p.tracks)&&p.tracks.length>0&&p.tracks.length<=120)
    ensure(Array.isArray(p.points)&&p.points.length>=24&&p.points.length<=480)
    for(const [j,r] of p.points.entries()){
      ensure(Number.isInteger(r.i)&&r.i>=0&&r.i<480&&(!j||r.i>p.points[j-1].i)&&r.hz>0&&Number.isFinite(r.hz))
    }
    const n=p.points.length,len=p.points.at(-1).i+241
    const order=new Set([0,n-1])
    for(let d=2;d<n*2;d*=2)for(let j=1;j<d;j+=2)order.add(Math.round((n-1)*j/d))
    ensure(order.size===n)
    return {ix:Int16Array.from(order,i=>p.points[i].i),hz:Float64Array.from(order,i=>p.points[i].hz),ly:Float64Array.from(order,i=>Math.log(p.points[i].hz)),
      tracks:p.tracks.map(M.prepare),curve:new Float64Array(len),bottom:new Float64Array(len),top:new Float64Array(len)}
  }
  // The projection onto the flight line changes linearly with time.
  // The distance perpendicular to that line stays constant. Take extreme
  // quotients on a rectangle containing the entire set of projections.
  function enclose(segments,x,y,c,bottom,top,half=edge){
    bottom.fill(Infinity);top.fill(-Infinity)
    const rho=half===edge?radius:Math.SQRT2*half
    let valid=false
    for(const a of segments){
      const X=a.x-x,Y=a.y-y,Z=a.z,V=Math.sqrt(a.speed),beta=V/c,k=(c*c-a.speed)/(c*c)
      if(!(k>0))continue
      const q=a.t+(Math.hypot(X,Y,Z)-rho)/c
      const r=a.end+(Math.hypot(a.e-x,a.n-y,a.h)+rho)/c
      const i0=Math.max(0,Math.ceil((q+30-.375-1e-5)*4))
      const i1=Math.min(top.length-1,Math.floor((r+30-.375+1e-5)*4))
      if(i1<i0)continue
      const u=V?a.u/V:0,v=V?a.v/V:0,w=V?a.w/V:0
      const start=X*u+Y*v+Z*w
      const pad=half*(Math.abs(u)+Math.abs(v))+1e-6
      const perp=Math.hypot(Y*w-Z*v,Z*u-X*w,X*v-Y*u)
      const h0=Math.max(0,perp-rho-1e-6),h1=perp+rho+1e-6
      const small=k*h0*h0,big=k*h1*h1
      for(let j=i0;j<=i1;j++){
        const z=start+V*(j/4-30+.375-a.t)
        const l=z-pad,h=z+pad
        const amax=h>=0?small:big,amin=l<=0?small:big
        const s=Math.sqrt(l*l+amin),t=Math.sqrt(h*h+amax)
        const smin=s?l/s:-1,smax=t?h/t:1
        // Guard near the sonic limit. Widening only creates unresolved
        // pairs. A witness always needs the actual propagation equation.
        const lo=k<.01 ? .5:Math.max(.5,(1-beta*smax)/k-1e-7)
        const hi=k<.01 ? 1.55:Math.min(1.55,(1-beta*smin)/k+1e-7)
        if(lo>hi)continue
        valid=true
        if(lo<bottom[j])bottom[j]=lo
        if(hi>top[j])top[j]=hi
      }
    }
    if(valid)for(let i=0;i<top.length;i++){
      if(top[i]<bottom[i])continue
      bottom[i]=Math.log(bottom[i])
      top[i]=Math.log(top[i])
    }
    return valid
  }
  function lowerBound(q,delta){
    let a=-Infinity,b=Infinity
    for(let i=0;i<q.ix.length;i++){
      const at=q.ix[i]+delta
      if(q.bottom[at]>q.top[at])return INF
      const lo=q.ly[i]-q.top[at],hi=q.ly[i]-q.bottom[at]
      if(lo>a)a=lo
      if(hi<b)b=hi
      if(a-b>stopAt)return INF
    }
    const cost=Math.max(0,Math.floor(1e4*Math.tanh(.5*(a-b))-1e-8))
    return cost>MAX?INF:cost
  }
  function sampleCost(q,delta){
    let a=-Infinity,b=Infinity
    for(let i=0;i<q.ix.length;i++){
      const d=q.curve[q.ix[i]+delta]
      if(!(d>low&&d<high))return INF
      const f=q.ly[i]-d
      if(f>a)a=f
      if(f<b)b=f
      if(a-b>stopAt)return INF
    }
    const cost=L.ticks(a-b,q,delta)
    return cost>MAX?INF:cost
  }
  function relax(q,x,y,previous,best){
    const options=[]
    best.fill(INF)
    for(const track of q.tracks)for(const c of M.speeds){
      if(!enclose(track,x,y,c,q.bottom,q.top))continue
      const times=[]
      for(let j=0;j<H;j++){
        if(previous[j]>MAX)continue
        const cost=lowerBound(q,j*4)
        if(cost>MAX)continue
        times.push(j)
        if(cost<best[j])best[j]=cost
      }
      if(times.length)options.push({track,c,times})
    }
    return options
  }
  async function run(task,progress=async()=>{}){
    ensure(task.type==="envelope"&&Array.isArray(task.passes)&&task.passes.length>0&&task.passes.length<=3)
    const passes=task.passes.map(prepare)
    const outer=empty(N*H),samples=empty(N*H*P),best=empty(H)
    const prior=empty(H),bounds=empty(H)
    let visits=0
    for(let cell=0;cell<N;cell++){
      if(cell%24===0)await progress("Checking between cell centres",cell/N)
      const {x,y}=M.point(cell,4)
      const options=[]
      bounds.fill(0)
      for(const q of passes){
        const candidates=relax(q,x,y,bounds,best)
        if(!candidates.length)break
        for(let j=0;j<H;j++)bounds[j]=Math.max(bounds[j],best[j])
        options.push(candidates)
      }
      if(options.length!==passes.length)continue
      outer.set(bounds,cell*H)
      for(let a=0;a<P;a++){
        const point=M.point(cell,a)
        for(let j=0;j<H;j++)prior[j]=bounds[j]<=MAX?0:INF
        for(let i=0;i<passes.length;i++){
          const q=passes[i]
          best.fill(INF)
          for(const {track,c,times} of options[i]){
            if(!times.some(j=>prior[j]<=MAX))continue
            if(++visits%1000===0)await progress("Testing nine points per cell",cell/N)
            if(!M.prediction(track,point.x,point.y,c,q.curve,4,.375))continue
            for(const j of times)if(prior[j]<=MAX){
              const cost=sampleCost(q,j*4)
              if(cost<best[j])best[j]=cost
            }
          }
          let any=false
          for(let j=0;j<H;j++){
            if(best[j]>prior[j])prior[j]=best[j]
            if(prior[j]<=MAX)any=true
          }
          if(!any)break
        }
        const base=(cell*P+a)*H
        for(let j=0;j<H;j++)ensure(bounds[j]<=prior[j])
        samples.set(prior,base)
      }
    }
    await progress("Counting witnessed alternatives",1)
    return {outer,samples}
  }
  function worker(scope){
    scope.onmessage=async ({data})=>{
      try{
        const result=await run(data,(message,fraction)=>scope.postMessage({message,fraction}))
        scope.postMessage({result},[result.outer.buffer,result.samples.buffer])
      }catch(e){scope.postMessage({error:"Unable to complete the finer search."})}
    }
  }
  function checkShape(data){
    ensure(data.samples instanceof Uint16Array&&data.samples.length===N*H*P&&
      data.outer instanceof Uint16Array&&data.outer.length===N*H)
  }
  function combine(parts){
    ensure(parts.length>=1&&parts.length<=3)
    parts.forEach(checkShape)
    const samples=parts[0].samples.slice()
    for(let j=1;j<parts.length;j++)for(let i=0;i<samples.length;i++){
      if(samples[i]<parts[j].samples[i])samples[i]=parts[j].samples[i]
    }
    return {samples,outer:L.intersect(parts.map(p=>p.outer))}
  }
  function profile(data){
    checkShape(data)
    const {outer,samples}=data
    const chosen=empty(N*H),centre=empty(N*H)
    const locations=empty(N*P),times=empty(H),count=new Uint32Array(501)
    const atLocation=new Uint8Array(N*P),atTime=new Uint32Array(H)
    for(let k=0;k<N*P;k++){
      const cell=Math.floor(k/P),base=cell*H
      for(let j=0;j<H;j++){
        const v=samples[k*H+j]
        if(v>MAX)continue
        ensure(outer[base+j]<=v)
        if(k%P===4)centre[base+j]=v
        if(v<chosen[base+j])chosen[base+j]=v
        if(v<locations[k]){locations[k]=v;atLocation[k]=j}
        if(v<times[j]){times[j]=v;atTime[j]=k}
        count[v]++
      }
    }
    for(let j=1;j<=MAX;j++)count[j]+=count[j-1]
    const best=L.profile(chosen)
    return {minimum:best.minimum,chosen:best,centre:L.profile(centre),outer:L.profile(outer),count,
      locations,times,atLocation,atTime}
  }
  const col=i=>3*(Math.floor(i/P)%G)+i%3
  const row=i=>3*Math.floor(i/(P*G))+Math.floor(i%P/3)
  function endpoint(k,j){
    const cell=Math.floor(k/P),probe=k%P
    return {cell,probe,...M.point(cell,probe),offset:j-30}
  }
  // The farthest pair must use the leftmost or rightmost point on
  // each of its rows. Compare those points in exact lattice units.
  function diameter(points){
    let a=points[0],b=a,best=0
    const min=new Int32Array(192).fill(-1),max=min.slice()
    for(const i of points){
      const k=row(i)
      if(min[k]<0||col(i)<col(min[k]))min[k]=i
      if(max[k]<0||col(i)>col(max[k]))max[k]=i
    }
    const ends=[]
    for(let k=0;k<192;k++)if(min[k]>=0){
      ends.push(min[k]);if(max[k]!==min[k])ends.push(max[k])
    }
    for(let i=0;i<ends.length;i++)for(let j=0;j<i;j++){
      const p=ends[i],q=ends[j],d=(col(p)-col(q))**2+(row(p)-row(q))**2
      if(d>best){a=p;b=q;best=d}
    }
    return {a,b,distance:Math.sqrt(best)*M.step/3}
  }
  function summary(data,tolerance){
    ensure(Number.isInteger(tolerance)&&tolerance>=0&&tolerance<=MAX)
    const cells=[],seconds=[],unresolved=[]
    for(let i=0;i<N*P;i++)if(data.locations[i]<=tolerance)cells.push(i)
    for(let j=0;j<H;j++)if(data.times[j]<=tolerance)seconds.push(j-30)
    for(let k=0;k<N;k++)if(data.outer.location[k]<=tolerance&&data.chosen.location[k]>tolerance)unresolved.push(k)
    const span=seconds.length?seconds.at(-1)-seconds[0]:0
    const {a,b,distance}=diameter(cells)
    const pick=k=>endpoint(k,data.atLocation[k])
    const witnessed=data.chosen.count[tolerance],original=data.centre.count[tolerance],possible=data.outer.count[tolerance]
    return {cells,seconds,span,distance,tolerance,count:data.count[tolerance],witnessed,original,possible,
      unresolved,extra:witnessed-original,uncertain:possible-witnessed,fine:true,
      ends:!cells.length?[]:a===b?[pick(a)]:[pick(a),pick(b)]}
  }
  function clockEnds(data,state){
    const seconds=state.seconds
    const pick=t=>endpoint(data.atTime[t+30],t+30)
    return seconds.length<2?seconds.map(pick):[pick(seconds[0]),pick(seconds.at(-1))]
  }
  function critical(data,kind){
    ensure(["place","clock"].includes(kind))
    const violates=v=>{
      const s=summary(data,v)
      return kind==="clock"?s.span>4:s.distance>500
    }
    if(!violates(MAX))return null
    let lo=data.minimum,hi=MAX
    while(lo<hi){
      const mid=(lo+hi)>>1
      if(violates(mid))hi=mid
      else lo=mid+1
    }
    return lo
  }
  return {run,worker,combine,profile,summary,clockEnds,critical,diameter,col,row,enclose}
})()
