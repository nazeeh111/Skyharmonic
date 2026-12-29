/* Exact geometry on the 4,096-interval search lattice. Integer
   arithmetic checks both containment and a boundary certificate.
   The classification of acoustic observations remains numerical. */
const SkyDisc=(()=>{
  "use strict"
  const D=4096,unit=20000/D
  const assert=v=>{if(!v)throw Error("Invalid covering disc.")}
  function cross(a,b,c){return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])}
  function cloud(triples,h=0){
    assert(triples.length%3===0&&Number.isInteger(h)&&h>=0)
    const unique=new Map()
    for(let i=0;i<triples.length;i+=3){
      const x=triples[i],y=triples[i+1]
      for(const a of h?[x-h,x+h]:[x])for(const b of h?[y-h,y+h]:[y]){
        assert(Number.isInteger(a)&&Number.isInteger(b)&&a>=0&&b>=0&&a<=D&&b<=D)
        unique.set(a*(D+1)+b,[a,b])
      }
    }
    return [...unique.values()]
  }
  function hull(points){
    if(points.length<=2)return points.slice()
    const sorted=points.slice().sort((a,b)=>a[0]-b[0]||a[1]-b[1])
    function side(rows){
      const out=[]
      for(const a of rows){
        while(out.length>1&&cross(out.at(-2),out.at(-1),a)<=0)out.pop()
        out.push(a)
      }
      return out.slice(0,-1)
    }
    return side(sorted).concat(side(sorted.reverse()))
  }
  const dist=(p,d)=> (BigInt(p[0])*d.den-d.x)**2n+(BigInt(p[1])*d.den-d.y)**2n
  const inside=(p,d)=>dist(p,d)<=d.sq
  function make(points,x,y,den){
    assert(den!==0n)
    if(den<0n){den=-den;x=-x;y=-y}
    const d={x,y,den,points}
    d.sq=dist(points[0],d)
    return d
  }
  function point(a){return make([a],BigInt(a[0]),BigInt(a[1]),1n)}
  function pair(a,b){return make([a,b],BigInt(a[0]+b[0]),BigInt(a[1]+b[1]),2n)}
  function triple(a,b,c){
    const [u,v]=[BigInt(b[0]-a[0]),BigInt(b[1]-a[1])]
    const [s,t]=[BigInt(c[0]-a[0]),BigInt(c[1]-a[1])]
    const den=2n*(u*t-v*s)
    if(!den){
      for(const d of [pair(a,b),pair(a,c),pair(b,c)])if([a,b,c].every(p=>inside(p,d)))return d
      throw Error("No enclosing segment.")
    }
    const p=u*u+v*v,q=s*s+t*t
    return make([a,b,c],BigInt(a[0])*den+t*p-v*q,BigInt(a[1])*den+u*q-s*p,den)
  }
  // Barycentric numerators are signed triangle areas. They use the
  // actual proposed centre, independently of the circle construction.
  function weights(d){
    const [a,b,c]=d.points
    if(!b)return [1n]
    if(!c)return [1n,1n]
    const signed=(p,q)=>(BigInt(p[0])*d.den-d.x)*(BigInt(q[1])*d.den-d.y)-
      (BigInt(p[1])*d.den-d.y)*(BigInt(q[0])*d.den-d.x)
    const v=[signed(b,c),signed(c,a),signed(a,b)]
    return cross(a,b,c)<0?v.map(n=>-n):v
  }
  function verify(all,d){
    assert(all.length>0&&d.den>0n&&d.points.length>=1&&d.points.length<=3)
    for(const a of d.points)assert(all.some(b=>a[0]===b[0]&&a[1]===b[1])&&dist(a,d)===d.sq)
    const w=weights(d),sum=w.reduce((a,b)=>a+b,0n)
    assert(w.every(v=>v>0n))
    for(let i=0;i<=1;i++){
      const value=w.reduce((s,v,k)=>s+v*BigInt(d.points[k][i]),0n)
      assert(d.den*value===sum*(i?d.y:d.x))
    }
    assert(all.every(a=>inside(a,d)))
    return true
  }
  function solve(all){
    if(!all.length)return null
    const points=hull(all)
    let seed=279812
    // A reproducible ordering for the incremental boundary algorithm.
    // Any proposed answer still needs a verified support and full scan.
    for(let i=points.length-1;i>0;i--){
      seed=(1664525*seed+1013904223)>>>0
      const j=seed%(i+1),p=points[i];points[i]=points[j];points[j]=p
    }
    let d=point(points[0])
    for(let i=1;i<points.length;i++){
      const a=points[i]
      if(inside(a,d))continue
      d=point(a)
      for(let j=0;j<i;j++){
        const b=points[j]
        if(inside(b,d))continue
        d=pair(a,b)
        for(let k=0;k<j;k++)if(!inside(points[k],d))d=triple(a,b,points[k])
      }
    }
    if(d.points.length===3){
      // A positive boundary triple need not be minimal. Look for
      // antipodes on the entire boundary, not just on that triple.
      const waiting=new Map()
      for(const p of points){
        if(dist(p,d)!==d.sq)continue
        const x=d.den*BigInt(p[0])-d.x,y=d.den*BigInt(p[1])-d.y
        const other=waiting.get((-x)+"/"+(-y))
        if(other){d=pair(p,other);break}
        waiting.set(x+"/"+y,p)
      }
    }
    verify(all,d)
    return d
  }
  function diameter(all){
    const a=hull(all)
    let best=0
    for(let i=0;i<a.length;i++)for(let j=0;j<i;j++){
      const s=(a[i][0]-a[j][0])**2+(a[i][1]-a[j][1])**2
      best=Math.max(best,s)
    }
    return best
  }
  function extent(t,h){
    let lo=D,hi=0
    for(let j=2;j<t.length;j+=3){
      const v=t[j]
      assert(Number.isInteger(v)&&v>=h&&v<=D-h)
      lo=Math.min(lo,v-h);hi=Math.max(hi,v+h)
    }
    return hi-lo
  }
  const wide=d=>d.sq*20000n**2n>(250n*4096n*d.den)**2n
  const metres=d=>Math.sqrt(Number(d.sq))/Number(d.den)*unit
  function check(data){
    assert(data.depth>=0&&data.depth<=11&&Number.isInteger(data.depth))
    assert(data.points.length===3*data.witnesses&&data.boxes.length===3*data.retained)
    if(!data.retained){
      assert(!data.witnesses&&data.state==="empty")
      return {state:"empty"}
    }
    const h=D/2**(data.depth+1),fits=cloud(data.points),corners=cloud(data.boxes,h)
    const inner=solve(fits),outer=solve(corners)
    const lower=inner?extent(data.points,0):0,upper=extent(data.boxes,h)
    assert(lower<=upper)
    if(inner)assert(inner.sq*outer.den**2n<=outer.sq*inner.den**2n)
    const state=inner&&(wide(inner)||lower*60>4*D)?"apart":
      inner&&!wide(outer)&&upper*60<=4*D?"bounded":"open"
    assert(state===data.state||data.state==="open")
    return {state,inner,outer,lower,upper}
  }
  return {D,unit,cloud,solve,verify,check,metres,diameter,wide}
})()
