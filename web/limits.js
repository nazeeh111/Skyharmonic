/* An independent sensitivity calculation. This never edits the match,
   admits a path to the original fit, or accepts any recording metadata. */
const SkyLimits=(()=>{
  "use strict"
  const M=SkyMatch,G=M.G,N=G*G,H=61,INF=65535,MAX=500
  const lower=Math.log(.5),upper=Math.log(1.55)
  const width=b=>Math.log1p(2*b/(10000-b))
  // A subtraction of logarithms can move a mathematical equality
  // to the wrong side of a display tick. Near a boundary, compare
  // the two represented source frequencies as exact binary fractions.
  const bits=new DataView(new ArrayBuffer(8))
  function dyadic(v,factor){
    check(v>0&&Number.isFinite(v),"Invalid corrected pitch.")
    bits.setFloat64(0,v)
    const word=bits.getBigUint64(0),exp=word>>52n
    const part=(word&((1n<<52n)-1n))+(exp?1n<<52n:0n)
    return {mantissa:part*BigInt(factor),power:exp||1n}
  }
  function ticks(w,q,shift){
    const raw=10000*Math.tanh(.5*w),b=Math.round(raw)
    if(Math.abs(raw-b)>1e-7)return Math.ceil(raw)
    let lo=Infinity,hi=0
    for(let j=0;j<q.ix.length;j++){
      const value=q.hz[j]/Math.exp(q.curve[shift+q.ix[j]])
      lo=Math.min(lo,value);hi=Math.max(hi,value)
    }
    const x=dyadic(hi,10000-b),y=dyadic(lo,10000+b)
    const shiftBy=x.power-y.power
    return (x.mantissa<<shiftBy)<=y.mantissa?b:b+1
  }
  const pos=k=>M.point(k,4)
  function check(ok,msg){if(!ok)throw Error(msg)}
  function prepare(pass){
    const path=pass.points
    check(Array.isArray(path)&&path.length>=24&&path.length<=480,"This pass needs more reliable pitch samples.")
    check(Array.isArray(pass.tracks)&&pass.tracks.length,"There are no paths to test.")
    const ids=[],logs=[]
    for(const p of path){
      check(Number.isInteger(p.i)&&p.i>=0&&p.i<480&&(!ids.length||ids.at(-1)<p.i)&&
        Number.isFinite(p.hz)&&p.hz>0,"Invalid pitch trace.")
      ids.push(p.i);logs.push(Math.log(p.hz))
    }
    const order=new Set([0,ids.length-1])
    for(let parts=2;parts<ids.length*2;parts*=2){
      for(let j=1;j<parts;j+=2)order.add(Math.round((ids.length-1)*j/parts))
    }
    check(order.size===ids.length,"Incomplete pitch trace.")
    return {ix:Int16Array.from(order,i=>ids[i]),hz:Float64Array.from(order,i=>path[i].hz),ly:Float64Array.from(order,i=>logs[i]),
      tracks:pass.tracks.map(t=>M.prepare(t)),curve:new Float64Array(ids.at(-1)+241)}
  }
  function span(q,shift,stop){
    let low=Infinity,high=-Infinity
    for(let n=0;n<q.ix.length;n++){
      const d=q.curve[shift+q.ix[n]]
      if(!(d>lower&&d<upper))return Infinity
      const source=q.ly[n]-d
      if(source>high)high=source
      if(source<low)low=source
      if(high-low>stop)return Infinity
    }
    return high-low
  }
  // For each point and whole-second offset minimize over trajectories
  // and sound speeds separately within each pass, then intersect passes
  // before projecting over either axis. INF includes costs over 5%.
  async function run(task,progress=async()=>{}){
    const passes=task.passes
    check(task.type==="limits"&&Array.isArray(passes)&&passes.length>=1&&passes.length<=3,"Choose one to three passes.")
    check(passes.every(p=>p&&Array.isArray(p.tracks)&&p.tracks.length<=120),"Invalid flight list.")
    const total=passes.reduce((s,p)=>s+p.tracks.length,0)
    let done=0
    const grid=new Uint16Array(N*H),trial=new Uint16Array(N*H)
    const bounds=Float64Array.from({length:MAX+1},(_,b)=>width(b)+1e-13)
    for(const [index,pass] of passes.entries()){
      const q=prepare(pass)
      trial.fill(INF)
      for(const segments of q.tracks){
        for(let k=0;k<N;k++){
          if(k%128===0)await progress("Checking pass "+(index+1)+" of "+passes.length,(done+k/N)/total)
          const start=k*H
          let j=start
          while(j<start+H&&grid[j]>MAX)j++
          if(j===start+H)continue
          const {x,y}=pos(k)
          for(const c of M.speeds){
            if(!M.prediction(segments,x,y,c,q.curve,4,.375))continue
            for(let b=0;b<H;b++){
              const i=start+b
              if(grid[i]>MAX||trial[i]===0)continue
              const w=span(q,b*4,bounds[Math.min(MAX,trial[i])])
              if(!Number.isFinite(w))continue
              const cost=ticks(w,q,b*4)
              if(cost<=MAX&&cost<trial[i])trial[i]=cost
            }
          }
        }
        done++
      }
      for(let i=0;i<grid.length;i++)if(trial[i]>grid[i])grid[i]=trial[i]
    }
    await progress("Comparing alternatives",1)
    return {grid}
  }
  // Each grid indexes the same location and second. Do not multiply
  // separate time and place summaries, or combine nearest cells.
  function intersect(grids){
    check(grids.length>=1&&grids.length<=3&&grids.every(g=>g instanceof Uint16Array&&g.length===N*H),
      "Incomplete set of pitch limits.")
    const out=grids[0].slice()
    for(let k=1;k<grids.length;k++)for(let i=0;i<out.length;i++)if(grids[k][i]>out[i])out[i]=grids[k][i]
    return out
  }
  function extract(item){
    const {tracks,trace}=item
    if(!trace||trace.reason||trace.path.length<24||!tracks?.length)return null
    return {tracks,points:trace.path.map(({i,hz})=>({i,hz}))}
  }
  // Extreme points of the finite set. Interior points cannot realize
  // a longer chord. Keep exact integer lattice distances until display.
  function diameter(cells){
    if(cells.length<=1)return {a:cells[0],b:cells[0],distance:0}
    const xy=k=>[k%G,Math.floor(k/G)]
    const points=cells.map(k=>[...xy(k),k]).sort((a,b)=>a[0]-b[0]||a[1]-b[1])
    function side(list){
      const stack=[]
      for(const p of list){
        while(stack.length>=2){
          const [x,y]=stack.at(-2),[u,v]=stack.at(-1)
          if((u-x)*(p[1]-y)-(v-y)*(p[0]-x)>0)break
          stack.pop()
        }
        stack.push(p)
      }
      return stack.slice(0,-1)
    }
    const hull=side(points).concat(side(points.reverse()))
    let a,b,dist=-1
    for(const p of hull)for(const q of hull){
      const d=(p[0]-q[0])**2+(p[1]-q[1])**2
      if(d>dist){dist=d;a=p[2];b=q[2]}
    }
    return {a,b,distance:Math.sqrt(dist)*M.step}
  }
  function profile(grid){
    check(grid instanceof Uint16Array&&grid.length===N*H,"Incomplete sensitivity grid.")
    const location=new Uint16Array(N).fill(INF),clock=new Uint16Array(H).fill(INF)
    const count=new Uint32Array(MAX+1)
    let minimum=INF
    for(let k=0;k<N;k++)for(let j=0;j<H;j++){
      const v=grid[k*H+j]
      if(v>MAX)continue
      if(v<minimum)minimum=v
      if(v<clock[j])clock[j]=v
      if(v<location[k])location[k]=v
      count[v]++
    }
    for(let t=1;t<=MAX;t++)count[t]+=count[t-1]
    return {grid,minimum,location,clock,count}
  }
  function summary(data,tolerance){
    check(Number.isInteger(tolerance)&&tolerance>=0&&tolerance<=MAX,"Choose a pitch allowance from zero to 5%.")
    const cells=[],seconds=[]
    for(let k=0;k<N;k++)if(data.location[k]<=tolerance)cells.push(k)
    for(let j=0;j<H;j++)if(data.clock[j]<=tolerance)seconds.push(j-30)
    const span=seconds.length?seconds.at(-1)-seconds[0]:0
    const pair=diameter(cells)
    const endpoint=(k)=>{
      const base=k*H
      for(let j=0;j<H;j++)if(data.grid[base+j]===data.location[k])
        return {cell:k,offset:j-30,...pos(k)}
    }
    return {cells,seconds,span,tolerance,count:data.count[tolerance],distance:pair.distance,
      ends:!cells.length?[]:cells.length===1?[endpoint(pair.a)]:[endpoint(pair.a),endpoint(pair.b)]}
  }
  function critical(data,kind){
    check(kind==="clock"||kind==="place","Unknown comparison.")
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
  function clockEnds(data,state){
    if(!state.seconds.length)return []
    const pick=off=>{
      const j=off+30
      for(let k=0;k<N;k++)if(data.grid[k*H+j]===data.clock[j])return {cell:k,offset:off,...pos(k)}
    }
    return state.seconds.length===1?[pick(state.seconds[0])]:[pick(state.seconds[0]),pick(state.seconds.at(-1))]
  }
  // Reconstruct a concrete carrier and source sequence for a chosen
  // location / clock pair. These controls do not use the answer key.
  function witness(pass,point){
    const q=prepare(pass),{x,y,offset}=point,shift=(offset+30)*4
    let best=null
    for(const [id,segments] of q.tracks.entries())for(const c of M.speeds){
      M.prediction(segments,x,y,c,q.curve,4,.375)
      const diff=span(q,shift,Infinity)
      if(!Number.isFinite(diff))continue
      const cost=ticks(diff,q,shift)
      if(best&&(best.cost<cost||best.cost===cost&&best.diff<=diff))continue
      const samples=pass.points.map(p=>{
        const ratio=Math.exp(q.curve[shift+p.i])
        return {i:p.i,t:.375+p.i/4,hz:p.hz/ratio,ratio}
      })
      const values=samples.map(p=>p.hz),low=Math.min(...values),high=Math.max(...values)
      best={id,c,diff,cost,samples,low,high,carrier:(low+high)/2}
    }
    return best
  }
  function runs(seconds){
    const groups=[]
    for(const t of seconds){
      if(!groups.length||groups.at(-1)[1]+1!==t)groups.push([t,t])
      else groups.at(-1)[1]=t
    }
    return groups
  }
  function worker(scope){
    scope.onmessage=async ({data})=>{
      try{
        const result=await run(data,(message,fraction)=>scope.postMessage({message,fraction}))
        scope.postMessage({result},[result.grid.buffer])
      }catch(e){scope.postMessage({error:e.message||"Unable to finish the pitch check."})}
    }
  }
  return {run,worker,ticks,intersect,extract,profile,summary,critical,clockEnds,witness,diameter,runs,INF,MAX}
})()
