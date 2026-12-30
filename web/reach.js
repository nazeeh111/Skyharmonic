/* A single report must cover place AND time on the same weighted samples.
   The nine footprints are checked with exact integer arithmetic in
   tools/check_reach.py. No waveform, metadata or geographic input here. */
const SkyReach=(()=>{
  "use strict"
  const M=SkyMatch,N=192,H=61,area=N*N,step=20000/N
  const guard=ok=>{if(!ok)throw Error("Invalid joint weights for the precision check.")}
  // Radius = 12/5 lattice spacings. The centres are in units of 1/25.
  const shapes=[[0,0]]
  for(const a of [-1,1])for(const b of [-1,1])shapes.push([9*a,7*b],[7*a,9*b])
  const masks=shapes.map(([u,v])=>{
    const points=[]
    for(let dy=-2;dy<=2;dy++)for(let dx=-2;dx<=2;dx++)
      if((25*dx-u)**2+(25*dy-v)**2<=60**2)points.push([dx,dy])
    return {u,v,points}
  })
  const limit=x=>Math.max(0,Math.min(1,x))
  const add5=(a,t)=>a[t]+a[t+1]+a[t+2]+a[t+3]+a[t+4]
  function load(joint){
    guard(joint instanceof Float32Array&&joint.length===area*H)
    const bins=new Array(area),time=new Float64Array(H),occupied=[]
    let total=0
    for(let k=0;k<area;k++){
      const cell=Math.floor(k/9),probe=k%9
      const x=cell%64*3+probe%3,y=Math.floor(cell/64)*3+Math.floor(probe/3),z=y*N+x
      const base=k*H
      let row
      for(let t=0;t<H;t++){
        const w=joint[base+t]
        if(w===0)continue
        guard(Number.isFinite(w)&&w>0)
        if(!row){
          row=bins[z]=[]
          occupied.push(z)
        }
        row.push(t,w)
        time[t]+=w
        total+=w
      }
    }
    guard(total>0)
    return {bins,time,total,occupied}
  }
  function add(a,line){
    if(line)for(let i=0;i<line.length;i+=2)a[line[i]]+=line[i+1]
  }
  function gather(grid,mask,x,y,out){
    out.fill(0)
    for(const [dx,dy] of mask.points){
      const a=x+dx,b=y+dy
      if(a>=0&&a<N&&b>=0&&b<N)add(out,grid.bins[b*N+a])
    }
    return out
  }
  function sum(a){
    let s=0
    for(let j=0;j<a.length;j++)s+=a[j]
    return s
  }
  const top=()=>({value:-1,primary:-1,distance:Infinity})
  function take(best,value,primary,x,y,k,t,ref){
    if(value<best.value||value===best.value&&primary<best.primary)return
    const mask=masks[k],east=(x+.5+mask.u/25)*step-10000,north=(y+.5+mask.v/25)*step-10000
    // Only a tie breaker. Prefer a window near the largest single sample.
    const d=((east-ref.x)**2+(north-ref.y)**2)/250**2+((t-28-ref.offset)/2)**2
    if(value===best.value&&primary===best.primary&&d>=best.distance)return
    Object.assign(best,{value,primary,distance:d,x,y,k,t,east,north})
  }
  function describe(best,grids){
    const {x,y,t,k,east,north}=best
    const lines=grids.map(grid=>{
      const a=gather(grid,masks[k],x,y,new Float64Array(H))
      const w=limit(add5(a,t)/grid.total)
      return {both:w,place:limit(sum(a)/grid.total),time:limit(add5(grid.time,t)/grid.total)}
    })
    const row=grids[0],inside=gather(row,masks[k],x,y,new Float64Array(H))
    return {x:east,y:north,offset:t-28,mask:[x,y,k],lines,minimum:Math.min(...lines.map(q=>q.both)),
      inside:Array.from(inside,v=>v/row.total)}
  }
  async function optimize(fields,ref,progress=async()=>{}){
    guard(Array.isArray(fields)&&fields.length>=1&&fields.length<=4&&ref&&
      [ref.x,ref.y,ref.offset].every(Number.isFinite)&&Math.abs(ref.offset)<=30)
    const grids=fields.map(load),main=grids[0]
    const all=top(),steady=top(),curves=grids.map(()=>new Float64Array(H))
    let time=0,place=0
    for(let i=0;i<=56;i++)time=Math.max(time,add5(main.time,i)/main.total)
    let visited=0
    const picked=new Uint8Array(area)
    for(const [k,mask] of masks.entries()){
      const cells=[]
      picked.fill(0)
      for(const z of main.occupied){
        const i=z%N,j=(z-i)/N
        for(const [dx,dy] of mask.points){
          const x=i-dx,y=j-dy,p=N*y+x
          if(x>=0&&x<N&&y>=0&&y<N&&!picked[p]){
            cells.push(p)
            picked[p]=1
          }
        }
      }
      // Any positive minimum must contain a positive full-grid sample.
      // A zero minimum is also considered on every such footprint.
      for(let j=0;j<cells.length;j++){
        if(!(j%2048))await progress("Checking possible regions",(k+j/cells.length)/masks.length)
        const z=cells[j],x=z%N,y=(z-x)/N
        const a=gather(main,mask,x,y,curves[0])
        const marginal=sum(a)/main.total
        place=Math.max(place,marginal)
        for(let q=1;q<grids.length;q++)gather(grids[q],mask,x,y,curves[q])
        for(let t=0;t<=56;t++){
          const w=add5(a,t)/main.total
          if(w===0)continue
          take(all,w,w,x,y,k,t,ref)
          if(grids.length>1&&w>=steady.value){
            let worst=w
            for(let q=1;q<grids.length;q++)worst=Math.min(worst,add5(curves[q],t)/grids[q].total)
            take(steady,worst,w,x,y,k,t,ref)
          }
        }
      }
      visited+=cells.length
    }
    guard(all.value>0)
    return {place:limit(place),time:limit(time),full:describe(all,grids),
      robust:grids.length===1?null:describe(steady,grids),
      times:Array.from(main.time,v=>v/main.total),visited,samples:main.occupied.length}
  }
  async function run(task,progress=async()=>{}){
    guard(task?.type==="reach"&&Object.keys(task).sort().join()==="passes,type")
    const p=task.passes
    guard(Array.isArray(p)&&p.length>=1&&p.length<=3)
    if(p.some(q=>!q))return {reason:"One pass has no fit. No joint answer is available."}
    const passes=p.map(joint=>({joint}))
    const joint=passes.length===1?p[0]:M.combine(passes).joint
    if(!joint)return {reason:"These passes have no shared result. No joint answer is available."}
    const ref=primary(joint)
    const fields=[joint],missing=[]
    if(p.length>1)for(let i=0;i<p.length;i++){
      const rest=passes.filter((_,j)=>i!==j)
      const field=rest.length===1?rest[0].joint:M.combine(rest).joint
      if(!field)missing.push(i)
      else fields.push(field)
    }
    const answer=await optimize(missing.length?[joint]:fields,ref,progress)
    await progress("Precision check ready",1)
    return {...answer,missing}
  }
  function primary(joint){
    guard(joint instanceof Float32Array&&joint.length===area*H)
    let index=0
    for(let j=1;j<joint.length;j++)if(joint[j]>joint[index])index=j
    const probe=Math.floor(index/H)
    return {...M.point(Math.floor(probe/9),probe%9),offset:index%H-30}
  }
  function worker(scope){
    scope.onmessage=async({data})=>{
      try{scope.postMessage({result:await run(data,(message,fraction)=>scope.postMessage({message,fraction}))})}
      catch(e){scope.postMessage({error:e.message})}
    }
  }
  return {run,worker,optimize,masks}
})()
