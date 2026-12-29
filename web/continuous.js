/* Branch on the receiver and clock together. A surviving box is
   never treated as evidence of a fit. See docs/continuous-design.md. */
const SkyContinuous=(()=>{
  "use strict"
  const M=SkyMatch,L=SkyLimits
  const LIMIT=48000,DEPTH=11,STEPS=96,SCALE=4
  const check=ok=>{if(!ok)throw Error("Invalid continuous comparison.")}
  const root={x:0,y:0,t:0,h:10000,r:30}
  const micro=1e-6,guard=1e-7,endpoint=1e-5
  const sq=x=>x*x

  function session(pass){
    const p=pass.points,n=p?.length
    check(Array.isArray(p)&&n>=24&&n<=480&&pass.tracks?.length>=1&&pass.tracks.length<=120)
    for(const [k,a] of p.entries())check(Number.isInteger(a.i)&&a.i>=0&&a.i<480&&
      (!k||a.i>p[k-1].i)&&Number.isFinite(a.hz)&&a.hz>0)
    const ix=Int16Array.from(p,a=>a.i),hz=Float64Array.from(p,a=>a.hz)
    const count=ix[n-1]+1
    const tracks=pass.tracks.map(source=>{
      check(source.length>=2&&source.every((a,j)=>a.length===4&&a.every(Number.isFinite)&&
        (!j||a[0]>source[j-1][0])))
      const path=M.prepare(source)
      return path.map(v=>{
        const speed=Math.sqrt(v.speed)
        const u=speed?v.u/speed:0,w=speed?v.v/speed:0,z=speed?v.w/speed:0
        return {...v,V:speed,dx:u,dy:w,dz:z,sum:Math.abs(u)+Math.abs(w)}
      })
    })
    return {ix,hz,n,count,tracks,lo:new Float64Array(n),hi:new Float64Array(n),
      curve:new Float64Array(count)}
  }

  function firstIndex(a,x){
    let l=0,r=a.length
    while(l<r){const k=(l+r)>>>1;if(a[k]<x)l=k+1;else r=k}
    return l
  }

  // Bound every arrival at t + offset across one horizontal square
  // and its clock interval. A different location may be used per frame
  // in this relaxation, but paths and sound speed stay fixed per pass.
  function permits(q,path,c,box,budget){
    const {x,y,t,h,r}=box,{ix,hz,n,lo,hi}=q
    const radius=Math.SQRT2*h,pad=radius/c+r+endpoint,start=t+.375
    lo.fill(Infinity);hi.fill(-Infinity)
    let count=0
    for(const a of path){
      if(a.speed>=c*c)continue
      const X=a.x-x,Y=a.y-y,Z=a.z
      const left=(a.t+Math.sqrt(X*X+Y*Y+Z*Z)/c-start-pad)*SCALE
      if(left>ix[n-1])continue
      const right=(a.end+Math.sqrt(sq(a.e-x)+sq(a.n-y)+sq(a.h))/c-start+pad)*SCALE
      if(right<ix[0])continue
      const i=firstIndex(ix,left)
      if(i>=n||ix[i]>right)continue
      const V=a.V,beta=V/c,k=(c*c-a.speed)/(c*c)
      const along=X*a.dx+Y*a.dy+Z*a.dz+V*(start-a.t)
      const reach=h*a.sum+V*r+micro
      const norm=Math.sqrt(sq(Y*a.dz-Z*a.dy)+sq(Z*a.dx-X*a.dz)+sq(X*a.dy-Y*a.dx))
      const small=k*sq(Math.max(0,norm-radius-micro)),large=k*sq(norm+radius+micro)
      for(let j=i;j<n&&ix[j]<=right;j++){
        const z=along+V*ix[j]/SCALE,l=z-reach,u=z+reach
        const d1=Math.sqrt(u*u+(u>=0?small:large)),d2=Math.sqrt(l*l+(l<=0?small:large))
        const min=k<.01 ? .50:Math.max(.50,(1-beta*(d1?u/d1:1))/k-guard)
        const max=k<.01?1.55:Math.min(1.55,(1-beta*(d2?l/d2:-1))/k+guard)
        if(min>max)continue
        if(lo[j]===Infinity)count++
        if(min<lo[j])lo[j]=min
        if(max>hi[j])hi[j]=max
      }
    }
    if(count!==n)return false
    let lower=0,upper=Infinity
    const ratio=(10000+budget)/(10000-budget)+1e-9
    for(let j=0;j<n;j++){
      lower=Math.max(lower,hz[j]/hi[j])
      upper=Math.min(upper,hz[j]/lo[j])
      if(lower>upper*ratio)return false
    }
    return true
  }

  // Shift the exact arrival grid by the fractional offset. The use
  // of prediction preserves precedence at shared segment endpoints.
  function fits(q,path,c,point,budget){
    if(!M.prediction(path,point.x,point.y,c,q.curve,SCALE,30.375+point.t))return false
    let min=Infinity,max=-Infinity
    const cut=Math.log((10000+budget)/(10000-budget))+1e-9
    for(let k=0;k<q.n;k++){
      const d=q.curve[q.ix[k]]
      if(!(d>Math.log(.5)&&d<Math.log(1.55)))return false
      const z=Math.log(q.hz[k])-d
      if(z<min)min=z
      if(z>max)max=z
      if(max-min>cut)return false
    }
    return L.ticks(max-min,q,0)<=budget
  }
  function any(q,b,budget,test){
    for(const path of q.tracks)for(const c of M.speeds)if(test(q,path,c,b,budget))return true
    return false
  }

  // At each step the weighted variance is a lower bound for the
  // best enclosing disc, and the farthest vertex an upper bound.
  // The two populations are treated separately by inspect().
  function radius(points,squares=false){
    check(points.length)
    let x=points[0].x,y=points[0].y
    let lower=0,upper=Infinity,cx=x,cy=y
    for(let k=0;k<STEPS;k++){
      let far=-1,dx=0,dy=0
      for(const p of points){
        const a=p.x-x,b=p.y-y
        const u=squares?a+(a<0?-p.h:p.h):a
        const v=squares?b+(b<0?-p.h:p.h):b
        const s=u*u+v*v
        if(s>far){far=s;dx=u;dy=v}
      }
      if(far<upper){upper=far;cx=x;cy=y}
      if(far<=1e-12||upper-lower<1e-6)break
      const step=Math.max(0,Math.min(1,(far-lower)/(2*far)))
      lower=(1-step)*(lower+step*far)
      x+=dx*step;y+=dy*step
    }
    check(lower<upper+.0001)
    return {inner:Math.max(0,Math.sqrt(lower)-1e-4),outer:Math.sqrt(upper)+1e-4,x:cx,y:cy}
  }
  function span(points,boxes){
    let first=Infinity,last=-Infinity
    for(const b of points){
      const t=b.t,r=boxes?b.r:0
      first=Math.min(first,t-r);last=Math.max(last,t+r)
    }
    const value=(last-first)/2
    return boxes?value+1e-8:Math.max(0,value-1e-8)
  }
  function inspect(active,witnesses){
    if(!active.length){
      check(!witnesses.length)
      return {state:"empty",space:null,time:null}
    }
    const space=[witnesses.length?radius(witnesses).inner:0,radius(active,true).outer]
    const time=[witnesses.length?span(witnesses,false):0,span(active,true)]
    check(space[0]<=space[1]&&time[0]<=time[1])
    const state=space[0]>250||time[0]>2?"apart":
      witnesses.length&&space[1]<=250&&time[1]<=2?"bounded":"open"
    return {state,space,time}
  }
  function child(b,j){
    const h=b.h*.5,r=b.r*.5
    return {x:b.x+(j&1?h:-h),y:b.y+(j&2?h:-h),t:b.t+(j&4?r:-r),h,r}
  }
  async function run(task,progress=async()=>{},audit=null){
    check(task.type==="continuous"&&task.passes?.length>=1&&task.passes.length<=3)
    const budget=task.budget
    check(Number.isInteger(budget)&&budget>=0&&budget<=500)
    const passages=task.passes.map(session)
    const expense=passages.reduce((s,p)=>s+p.tracks.reduce((w,t)=>w+t.length+p.count,0),0)
    const limit=Math.min(LIMIT,Math.max(1,Math.floor(48000000/Math.max(1,expense))))
    const batch=Math.max(1,Math.min(96,Math.floor(95000/Math.max(1,expense))))
    let active=[],seen=0,out
    const witnesses=[]
    for(let depth=0;depth<=DEPTH;depth++){
      const total=depth?active.length*8:1
      if(seen+total>limit){out.stopped="budget";break}
      const next=[]
      for(let j=0;j<total;j++){
        if(j%batch===0)await progress("Checking continuous time · level "+(depth+1),
          (depth+j/total)/(DEPTH+1))
        const b=depth?child(active[j>>>3],j&7):root
        if(!passages.every(q=>any(q,b,budget,permits)))continue
        next.push(b)
        if(passages.every(q=>any(q,b,budget,fits)))witnesses.push({x:b.x,y:b.y,t:b.t})
      }
      seen+=total
      active=next
      const decision=inspect(active,witnesses)
      out={...decision,depth,seen,retained:active.length,witnesses:witnesses.length,
        stopped:decision.state==="open"?"depth":"decided"}
      if(audit)audit(active,witnesses,out)
      if(decision.state!=="open")break
    }
    await progress("Checked continuous bounds",1)
    return out
  }
  function worker(scope){
    scope.onmessage=async ({data})=>{
      try{
        const result=await run(data,(message,fraction)=>scope.postMessage({message,fraction}))
        scope.postMessage({result})
      }catch{scope.postMessage({error:"The continuous comparison could not finish."})}
    }
  }
  return {run,worker,radius,span,session,permits,fits,inspect,child}
})()
