/* Optional local check on an existing combined peak. No file, identity,
   absolute time or location metadata are required or accepted as priors.
   Relative coordinates and time are never returned to the grid solver. */
const SkyRefine=(()=>{
  "use strict"
  const M=SkyMatch,max=Math.max,min=Math.min
  const clamp=(v,a,b)=>min(b,max(a,v))
  const sq=x=>x*x
  const enough=x=>Number.isFinite(x)&&x>0
  function prepare(items,fits,start,phase){
    if(items.length<2||items.length>3||items.length!==fits.length||
       ![start.x,start.y,start.offset].every(Number.isFinite)||
       Math.abs(start.x)>10000||Math.abs(start.y)>10000||Math.abs(start.offset)>30)return null
    const passes=[]
    for(const [id,item] of items.entries()){
      const fit=fits[id]
      if(!fit||!item.result?.joint||!item.result.matches?.some(q=>q.id===fit.id)||!M.speeds.includes(fit.c)||
        !enough(item.result.limit)||item.trace?.reason||!item.tracks?.[fit.id])return null
      const original=item.trace.path
      if(original.length<24||original.length>480||!original.every((p,i)=>
        enough(p.hz)&&Number.isInteger(p.i)&&p.i>=0&&p.i<480&&(!i||p.i>original[i-1].i)))return null
      const path=M.prepare(item.tracks[fit.id])
      const n=original.length
      const data=phase?SkyPhase.refine(item.y,original):null
      const observations=data?.usable?data.points:original
      passes.push({path,track:item.tracks[fit.id],n,index:Int32Array.from(original,p=>p.i),limit:item.result.limit,used:!!data?.usable,
        measured:Float64Array.from(observations,p=>Math.log(p.hz)),
        original:Float64Array.from(original,p=>Math.log(p.hz)),
        curve:new Float64Array(original.at(-1).i+1)})
    }
    return passes
  }

  // Solve small dense systems by Gaussian elimination with partial pivoting.
  function solve(a,b){
    const n=b.length
    for(let i=0;i<n;i++){
      let p=i
      for(let k=i+1;k<n;k++)if(Math.abs(a[k][i])>Math.abs(a[p][i]))p=k
      if(!(Math.abs(a[p][i])>1e-20))return null
      if(i!==p){
        const row=a[i],v=b[i];a[i]=a[p];a[p]=row;b[i]=b[p];b[p]=v
      }
      for(let j=i+1;j<n;j++){
        const r=a[j][i]/a[i][i]
        b[j]-=r*b[i]
        for(let k=i;k<n;k++)a[j][k]-=r*a[i][k]
      }
    }
    for(let i=n-1;i>=0;i--){
      for(let k=i+1;k<n;k++)b[i]-=a[i][k]*b[k]
      b[i]/=a[i][i]
    }
    return b.every(Number.isFinite)?b:null
  }

  function objective(passes,v,raw=false){
    const [x,y,b]=v
    const errors=[],carriers=[]
    let cost=0
    for(const [j,p] of passes.entries()){
      const {path,curve,n,index}=p,c=v[3+j]
      const sample=raw?p.original:p.measured
      // Shift the time origin, so every sample index stays integral.
      if(!M.prediction(path,x,y,c,curve,4,30.375+b))return null
      let mean=0
      const begin=errors.length
      for(let i=0;i<n;i++){
        const e=sample[i]-curve[index[i]]
        if(!Number.isFinite(e))return null
        mean+=e/n
        errors.push(e)
      }
      carriers.push(Math.exp(mean))
      const scale=1/Math.sqrt(n*passes.length)
      let loss=0
      for(let k=begin;k<errors.length;k++){
        errors[k]=(errors[k]-mean)*scale
        loss+=sq(errors[k])
      }
      cost+=loss
      if(raw&&loss*passes.length>sq(p.limit+1e-10))return null
    }
    return {cost,errors,carriers}
  }
  // Check the separate display predictor as well. Its segment-end
  // tolerance differs slightly from that of the batch arrival grid.
  function displayed(passes,v){
    for(const [j,p] of passes.entries()){
      const fit={x:v[0],y:v[1],offset:v[2],c:v[j+3]}
      const residual=[]
      for(let i=0;i<p.n;i++){
        const r=M.soundAt(p.track,fit,.375+p.index[i]/4)?.ratio
        if(!(r>1/1.93&&r<1/.07)||Math.abs(Math.log(r)-p.curve[p.index[i]])>1e-7)return false
        residual.push(p.original[i]-Math.log(r))
      }
      const mean=residual.reduce((a,b)=>a+b,0)/p.n
      if(residual.reduce((a,b)=>a+sq(b-mean),0)/p.n>sq(p.limit+1e-10))return false
    }
    return true
  }
  // How much of the derivative w.r.t. the start cannot be explained by
  // the other variables locally? Neither a confidence nor a global bound.
  function clockResidual(jac){
    const columns=[]
    const norm=q=>Math.sqrt(q.reduce((a,b)=>a+b*b,0))
    function remove(q){
      const v=q.slice()
      for(let j=0;j<2;j++)for(const a of columns){
        let dot=0
        for(let k=0;k<v.length;k++)dot+=v[k]*a[k]
        for(let k=0;k<v.length;k++)v[k]-=dot*a[k]
      }
      return v
    }
    for(const [j,col] of jac.entries())if(j!==2){
      const u=remove(col),m=norm(u)
      if(m>1e-10)columns.push(u.map(x=>x/m))
    }
    const z=norm(jac[2])
    return z>1e-10?Math.min(1,norm(remove(jac[2]))/z):0
  }

  function polish(items,fits,start,usePhase=true){
    const passes=prepare(items,fits,start,usePhase)
    if(!passes)return null
    const base=[start.x,start.y,start.offset,...fits.map(f=>f.c)]
    const width=[M.step,M.step,2,...fits.map(()=>7)]
    const clip=[10000,10000,30,...fits.map(()=>347)]
    const lower=base.map((x,i)=>i>=3?333:max(-clip[i],x-width[i]))
    const upper=base.map((x,i)=>i>=3?347:min(clip[i],x+width[i]))
    const bound=(val,j)=>clamp(val,lower[j],upper[j])
    const initial=objective(passes,base)
    const raw=objective(passes,base,true)
    if(!initial||!raw||!displayed(passes,base))return null
    const n=base.length
    let best=initial,v=base.slice(),damp=.001,steps=0
    function column(i){
      const change=1e-4*width[i]
      const up=v.slice(),down=v.slice()
      up[i]=bound(up[i]+change,i);down[i]=bound(down[i]-change,i)
      let a=objective(passes,up),b=objective(passes,down)
      if(!a){a=best;up[i]=v[i]}
      if(!b){b=best;down[i]=v[i]}
      const scale=up[i]>down[i]?width[i]/(up[i]-down[i]):0
      return a.errors.map((x,j)=>(x-b.errors[j])*scale)
    }
    function dot(a,b){
      let value=0
      for(let i=0;i<a.length;i++)value+=a[i]*b[i]
      return value
    }
    for(let j=0;j<24;j++){
      const jac=v.map((_,i)=>column(i))
      const h=jac.map(a=>jac.map(b=>dot(a,b)))
      const g=jac.map(a=>-dot(a,best.errors))
      let moved=false
      for(let k=0;k<8;k++){
        const a=h.map((row,i)=>row.map((val,t)=>i===t?val+damp*max(val,1e-12):val))
        const delta=solve(a,g.slice())
        if(!delta)break
        const next=v.map((z,i)=>bound(z+delta[i]*width[i],i))
        const q=objective(passes,next)
        if(q&&q.cost+1e-16<best.cost){
          steps++;v=next;best=q
          damp=max(1e-9,damp/3);moved=true
          break
        }
        damp*=10
      }
      if(!moved)break
    }
    const checked=objective(passes,v,true)
    const used=passes.filter(p=>p.used).length
    const accepted=!!checked&&best.cost+1e-16<initial.cost&&displayed(passes,v)
    if(!accepted){best=initial;v=base}
    const pose=v=>({x:v[0],y:v[1],offset:v[2]})
    const agrees=(clock,speed)=>{
      const at=v.map((x,i)=>i===2?x+clock:i>=3?x+speed:x)
      if(Math.abs(at[2])>30||at.slice(3).some(x=>x>347||x<333))return null
      return !!objective(passes,at,true)&&displayed(passes,at)
    }
    const remaining=clockResidual(v.map((_,i)=>column(i)))
    return {used,accepted,steps,point:pose(v),speeds:v.slice(3),start:pose(base),clockResidual:remaining,
      before:Math.sqrt(initial.cost),after:Math.sqrt(best.cost),
      measuredBefore:Math.sqrt(raw.cost),measuredAfter:Math.sqrt(accepted?checked.cost:raw.cost),
      checks:[agrees(-.25,0),agrees(.25,0),agrees(0,-1),agrees(0,1)],
      edge:v.some((x,j)=>Math.abs(x-lower[j])<1e-5||Math.abs(x-upper[j])<1e-5),
      distance:Math.hypot(v[0]-base[0],v[1]-base[1]),shift:v[2]-base[2]}
  }

  // Rebuild the precise path choices used by the map when testing a case
  // in Node. All speeds and paths are chosen before continuous adjustment.
  function assignment(item,p){
    if(!item.result?.matches)return null
    let best=null
    for(const {id} of item.result.matches)for(const c of M.speeds){
      const track=item.tracks[id]
      const path=item.trace.path
      const d=path.map(q=>M.soundAt(track,{c,offset:p.offset,x:p.x,y:p.y},q.t)?.ratio)
      if(!d.every(q=>q>1/1.93&&q<1/.07))continue
      const e=path.map((q,j)=>Math.log(q.hz/d[j]))
      const m=e.reduce((a,b)=>a+b,0)/e.length
      const rms=Math.sqrt(e.reduce((a,b)=>a+sq(b-m),0)/e.length)
      if(rms<=item.result.limit+1e-9&&(!best||rms<best.rms))best={id,c,rms}
    }
    return best
  }
  return {polish,assignment,solve,objective,displayed,clockResidual}
})()
