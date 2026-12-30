/* One proposed location and time, under both a common timestamp error
   and loss of a complete pass. Only anonymous position-time weights enter.
   See docs/tolerance-math.md for the continuous reduction and its limits. */
const SkyTolerance=(()=>{
  "use strict"
  const N=192,H=61,S=N*N*H,step=20000/N
  const guard=ok=>{if(!ok)throw Error("Invalid joint weights or inconsistent clock check.")}
  const bounded=x=>Math.max(0,Math.min(1,x))
  const agree=(x,y)=>guard(Number.isFinite(x)&&Math.abs(x-y)<2e-9)
  const shapes=[[0,0],[-9,-7],[-7,-9],[-9,7],[-7,9],[9,-7],[7,-9],[9,7],[7,9]]
  // The same nine geometrically maximal footprints, independently tiled
  // with integer squared distances. Units are 1/25 of a grid spacing.
  const masks=shapes.map(([u,v])=>{
    const cells=[]
    for(let dx=-2;dx<=2;dx++)for(let dy=-2;dy<=2;dy++){
      const a=dx*25-u,b=dy*25-v
      if(a*a+b*b<=3600)cells.push([dx,dy])
    }
    return cells
  })
  const coords=(x,y,k)=>[(x+.5+shapes[k][0]/25)*step-10000,(y+.5+shapes[k][1]/25)*step-10000]
  const index=(x,y)=>H*((Math.floor(y/3)*64+Math.floor(x/3))*9+3*(y%3)+x%3)
  function peak(values){
    guard(values instanceof Float32Array&&values.length===S)
    let best=0
    for(let i=0;i<S;i++){
      const w=values[i]
      guard(w>=0&&Number.isFinite(w))
      if(w>best)best=w
    }
    guard(best>0)
    return best
  }
  // Independent reconstruction of the stored Float32 product. This shares
  // the estimator's acceptance rule, not its projection or optimization.
  function combine(passes,maxima,skip){
    const keep=[]
    for(let i=0;i<passes.length;i++)if(i!==skip)keep.push(i)
    if(keep.length===1)return passes[keep[0]]
    const values=new Float32Array(S)
    let high=0
    for(let i=0;i<S;i++){
      let w=1
      for(let j=0;j<keep.length&&w;j++){
        const k=keep[j]
        w=Math.fround(w*(passes[k][i]/maxima[k]))
      }
      values[i]=w
      if(w>high)high=w
    }
    return high<.05?null:values
  }
  function prepare(values){
    const bySite=new Array(N*N).fill(null),sites=[],times=new Float64Array(H)
    let maximum=-1,first=S,total=0
    const ref={x:0,y:0,offset:0}
    for(let y=0;y<N;y++)for(let x=0;x<N;x++){
      const start=index(x,y),site=y*N+x
      for(let t=0;t<H;t++){
        const w=values[start+t]
        if(!w)continue
        if(bySite[site]===null){
          bySite[site]=[]
          sites.push(site)
        }
        bySite[site].push(t,w)
        total+=w
        times[t]+=w
        if(w>maximum||w===maximum&&start+t<first){
          maximum=w;first=start+t
          ref.x=(x+.5)*step-10000;ref.y=(y+.5)*step-10000;ref.offset=t-30
        }
      }
    }
    guard(total>0&&Number.isFinite(total))
    return {values,bySite,sites,times,total,ref}
  }
  function accumulate(hist,grid,cells,x,y){
    hist.fill(0)
    for(let i=0;i<cells.length;i++){
      const a=x+cells[i][0],b=y+cells[i][1]
      if(a<0||a>=N||b<0||b>=N)continue
      const line=grid.bySite[b*N+a]
      if(line)for(let m=0;m<line.length;m+=2)hist[line[m]]+=line[m+1]
    }
  }
  function book(){
    return Array.from({length:13},()=>({value:-1,primary:-1,distance:Infinity}))
  }
  function offer(best,v,primary,x,y,k,offset,ref){
    if(v<best.value||v===best.value&&primary<best.primary)return
    const point=coords(x,y,k)
    const dx=(point[0]-ref.x)/250,dy=(point[1]-ref.y)/250,dt=(offset-ref.offset)/2
    const d=dx*dx+dy*dy+dt*dt
    if(v===best.value&&primary===best.primary&&d>=best.distance)return
    best.value=v;best.primary=primary;best.distance=d
    best.x=x;best.y=y;best.k=k;best.offset=offset
  }
  // For a positive bias bound, a single answer must cover every open
  // clock cell intersected by its interval. Find each level's longest
  // contiguous run with a monotone stack. Score all 12 lengths at once.
  function spans(series,stack,output,x,y,k,ref){
    let count=0
    for(let j=0;j<=64;j++){
      const z=j===64?-1:series[j]
      while(count&&series[stack[count-1]]>=z){
        const height=series[stack[--count]]
        if(height===0||height===z)continue
        const left=count?stack[count-1]+1:0
        for(let L=Math.min(12,j-left);L>=1;L--){
          const top=output[L]
          if(height<top.value)continue
          // Cell 0 is (-32,-31). The answer stays within [-30,30].
          const low=Math.max(left-32,Math.ceil(-30-L/2))
          const high=Math.min(j-L-32,Math.floor(30-L/2))
          if(low>high)continue
          const start=Math.max(low,Math.min(high,Math.floor(ref.offset-L/2+.5)))
          offer(top,height,height,x,y,k,start+L/2,ref)
        }
      }
      stack[count++]=j
    }
  }
  const five=(h,i)=>h[i]+h[i+1]+h[i+2]+h[i+3]+h[i+4]
  // slot i represents (i-32,i-31). It sees bins i-3 through i.
  function four(h,i){
    if(i>=3&&i<61)return h[i-3]+h[i-2]+h[i-1]+h[i]
    let w=0
    for(let t=Math.max(i-3,0);t<=Math.min(60,i);t++)w+=h[t]
    return w
  }
  // Re-read a candidate using the original dense arrays and a direct
  // geometric test. No search histograms, cached masks or stack are used.
  function inspect(best,grids,L,omit){
    if(L>0&&best.value<=0)return {value:0}
    const {x,y,k,offset}=best,point=coords(x,y,k),lines=[]
    const term=shapes[k],inside=new Float64Array(H)
    let least=Infinity,drop=0,bias=0
    for(let g=0;g<grids.length;g++){
      const h=new Float64Array(H),grid=grids[g]
      for(let a=Math.max(0,x-3);a<=Math.min(N-1,x+3);a++)
        for(let b=Math.max(0,y-3);b<=Math.min(N-1,y+3);b++){
          const u=25*(x-a)+term[0],v=25*(y-b)+term[1]
          if(u*u+v*v>3600)continue
          const base=index(a,b)
          for(let t=0;t<H;t++)h[t]+=grid.values[base+t]
        }
      let place=0,time=0,both=0
      for(let t=0;t<H;t++){
        place+=h[t]
        if(g===0)inside[t]=h[t]/grid.total
        if(Math.abs(t-30-offset)<=2){
          both+=h[t];time+=grid.times[t]
        }
      }
      lines.push({place:bounded(place/grid.total),time:bounded(time/grid.total),both:bounded(both/grid.total)})
      if(g&&!omit)continue
      for(let i=0;i<Math.max(1,L);i++){
        const shift=L?L/2-.5-i:0
        let w=0
        for(let t=0;t<H;t++)if(Math.abs(t-30+shift-offset)<=2)w+=h[t]
        const value=bounded(w/grid.total)
        if(value<least){least=value;drop=g;bias=shift}
      }
    }
    agree(best.value,least)
    const result={x:point[0],y:point[1],offset,mask:[x,y,k],value:least,drop,bias}
    if(!L)Object.assign(result,{inside:Array.from(inside),lines,minimum:Math.min(...lines.map(q=>q.both))})
    return result
  }
  async function optimize(fields,progress=async()=>{}){
    guard(Array.isArray(fields)&&fields.length>0&&fields.length<=4)
    for(const f of fields)peak(f)
    const grids=fields.map(prepare),main=grids[0],ref=main.ref
    const curves=grids.map(()=>new Float64Array(H))
    const high=book(),safe=book(),all=new Float64Array(64),low=new Float64Array(64)
    const stack=new Int16Array(65),marked=new Uint8Array(N*N)
    let place=0,time=0,visited=0
    for(let i=0;i<=56;i++)time=Math.max(time,five(main.times,i)/main.total)
    for(let k=0;k<masks.length;k++){
      const cells=masks[k]
      marked.fill(0)
      for(let j=0;j<main.sites.length;j++){
        const z=main.sites[j],x=z%N,y=Math.floor(z/N)
        for(let a=0;a<cells.length;a++){
          const u=x-cells[a][0],v=y-cells[a][1]
          if(u>=0&&u<N&&v>=0&&v<N)marked[v*N+u]=1
        }
      }
      for(let site=0;site<N*N;site++){
        if(!marked[site])continue
        if(!(visited%1024))await progress("Checking locations and shared clock errors",(k+site/(N*N))/9)
        const x=site%N,y=Math.floor(site/N)
        for(let g=0;g<grids.length;g++)accumulate(curves[g],grids[g],cells,x,y)
        visited++
        let spatial=0
        for(let i=0;i<H;i++)spatial+=curves[0][i]
        place=Math.max(place,spatial/main.total)
        for(let i=0;i<=56;i++){
          const w=five(curves[0],i)/main.total
          if(!w)continue
          offer(high[0],w,w,x,y,k,i-28,ref)
          if(grids.length>1&&w>=safe[0].value){
            let smallest=w
            for(let g=1;g<grids.length;g++)smallest=Math.min(smallest,five(curves[g],i)/grids[g].total)
            offer(safe[0],smallest,w,x,y,k,i-28,ref)
          }
        }
        for(let i=0;i<64;i++){
          let w=all[i]=four(curves[0],i)/main.total
          for(let g=1;g<grids.length&&w;g++)w=Math.min(w,four(curves[g],i)/grids[g].total)
          low[i]=w
        }
        spans(all,stack,high,x,y,k,ref)
        if(grids.length>1)spans(low,stack,safe,x,y,k,ref)
      }
    }
    guard(high[0].value>0)
    const full=inspect(high[0],grids,0,false)
    const robust=grids.length>1?inspect(safe[0],grids,0,true):null
    if(robust)guard(robust.minimum+2e-9>=full.minimum)
    const brief=({x,y,offset,mask,value,drop,bias})=>({x,y,offset,mask,value,drop,bias})
    const curve=[{full:brief(full),robust:robust?brief(robust):null}]
    for(let L=1;L<=12;L++){
      const regular=inspect(high[L],grids,L,false)
      const adverse=robust?inspect(safe[L],grids,L,true):null
      guard(regular.value<=curve[L-1].full.value+2e-9&&regular.value<=1/Math.ceil(L/4)+2e-9)
      if(adverse)guard(adverse.value<=regular.value+2e-9&&adverse.value<=curve[L-1].robust.value+2e-9)
      curve.push({full:regular,robust:adverse})
    }
    return {place:bounded(place),time:bounded(time),full,robust,curve,
      times:Array.from(main.times,w=>w/main.total),visited,samples:main.sites.length}
  }
  async function run(task,progress=async()=>{}){
    guard(task?.type==="reach"&&Object.keys(task).sort().join()==="passes,type")
    const p=task.passes
    guard(Array.isArray(p)&&p.length>=1&&p.length<=3)
    if(p.some(q=>!q))return {reason:"One pass has no fit. No joint answer is available."}
    const maxima=p.map(peak)
    const joint=combine(p,maxima,-1)
    if(!joint)return {reason:"These passes have no shared result. No joint answer is available."}
    const fields=[joint],missing=[]
    if(p.length>1)for(let i=0;i<p.length;i++){
      const f=combine(p,maxima,i)
      if(f)fields.push(f)
      else missing.push(i)
    }
    const q=await optimize(missing.length?[joint]:fields,progress)
    await progress("Precision check ready",1)
    return {...q,missing}
  }
  function worker(scope){
    scope.onmessage=async({data})=>{
      try{scope.postMessage({result:await run(data,(message,fraction)=>scope.postMessage({message,fraction}))})}
      catch(e){scope.postMessage({error:e.message})}
    }
  }
  return {run,worker,optimize}
})()
