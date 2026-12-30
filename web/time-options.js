/* Project all viable starts, including isolated half seconds. A different
   start may choose a different disk. Within a start the disk cannot move. */
const SkyTimeOptions=(()=>{
  "use strict"
  const N=192,H=61,B=64,check=ok=>{if(!ok)throw Error("Inconsistent start-time support.")}
  const masks=[]
  for(let u=-9;u<=9;u++)for(let v=-9;v<=9;v++){
    if((u||v)&&Math.abs(u*v)!==63)continue
    const cells=[]
    for(let x=-2;x<=2;x++)for(let y=-2;y<=2;y++)
      if((25*x-u)**2+(25*y-v)**2<=3600)cells.push([x,y])
    masks.push(cells)
  }
  check(masks.length===9)
  const layers=()=>Array.from({length:14},()=>new Float64Array(B))
  // Store occupied sites once. Zero padding at either edge handles
  // centres beyond the last fitted second under a clock perturbation.
  function sparse(values){
    check(values instanceof Float32Array&&values.length===N*N*H)
    let total=0
    const sites=[]
    for(let k=0;k<N*N;k++){
      const base=k*H
      let count=0
      for(let i=base;i<base+H;i++)if(values[i]!==0){
        check(Number.isFinite(values[i])&&values[i]>0)
        total+=values[i];count++
      }
      if(!count)continue
      const cell=Math.floor(k/9),p=k%9
      const x=3*(cell%64)+p%3,y=3*Math.floor(cell/64)+Math.floor(p/3)
      const times=new Uint8Array(count)
      for(let t=0,j=0;t<H;t++)if(values[base+t])times[j++]=t
      sites.push({x,y,base,times})
    }
    check(Number.isFinite(total)&&total>0)
    return {sites,values,total}
  }
  function scatter(grid,mask,lookup,hist,first){
    let n=0
    for(let q=0;q<grid.sites.length;q++){
      const {x,y,base,times}=grid.sites[q]
      for(let m=0;m<mask.length;m++){
        const a=x-mask[m][0],b=y-mask[m][1]
        if(a<0||a>=N||b<0||b>=N)continue
        const place=b*N+a
        let id=lookup[place]
        if(!id){
          if(!first)continue
          lookup[place]=id=++n
        }
        const off=(id-1)*B
        for(let j=0;j<times.length;j++){
          const t=times[j]
          hist[off+t]+=grid.values[base+t]
        }
      }
    }
    return n
  }
  function project(best,point,open,base){
    for(let k=0;k<61;k++){
      const h=point[base+k]
      if(h>best[0][k])best[0][k]=h
    }
    for(let start=0;start<B;start++){
      let h=open[base+start]
      const last=Math.min(B-start,13)
      for(let len=1;len<=last&&h;len++){
        h=Math.min(h,open[base+start+len-1])
        if(h>best[len][start])best[len][start]=h
      }
    }
  }
  function expand(best){
    const rows=[]
    for(let level=0;level<=12;level++){
      const scores=new Float64Array(121)
      for(let i=0;i<scores.length;i++){
        const len=level+((i+level)%2)
        const k=!len?i/2:(i-len)/2+2
        if(k>=0&&k+len<=64)scores[i]=Math.min(1,best[len][k])
      }
      rows.push(scores)
    }
    return rows
  }
  async function profile(fields,progress=async()=>{}){
    check(Array.isArray(fields)&&fields.length>=1&&fields.length<=4)
    const grids=fields.map(sparse)
    const full=layers(),joint=grids.length>1?layers():null
    const lookup=new Uint32Array(N*N)
    const capacity=Math.min(N*N,grids[0].sites.length*21)
    const hist=new Float64Array(capacity*B),open=new Float64Array(capacity*B),point=new Float64Array(capacity*B)
    for(const [k,mask] of masks.entries()){
      lookup.fill(0)
      let used=0
      for(let g=0;g<grids.length;g++){
        await progress((k+g/grids.length)/masks.length)
        const grid=grids[g]
        hist.fill(0,0,g?used*B:hist.length)
        const n=scatter(grid,mask,lookup,hist,!g)
        if(!g)used=n
        check(used>0&&used<=capacity)
        for(let site=0;site<used;site++){
          const off=site*B
          let a=0,b=0,c=0,d=0
          for(let j=0;j<B;j++){
            const e=hist[off+j]
            const v=(b+c+d+e)/grid.total
            open[off+j]=g?Math.min(open[off+j],v):v
            if(j>=2&&j<=62){
              const w=(a+b+c+d+e)/grid.total,r=off+j-2
              point[r]=g?Math.min(point[r],w):w
            }
            a=b;b=c;c=d;d=e
          }
          if(!g)project(full,point,open,off)
          else if(g===grids.length-1)project(joint,point,open,off)
        }
      }
    }
    const out={full:expand(full),robust:joint?expand(joint):null}
    await progress(1)
    return out
  }
  // At odd L, breakpoints occur at half-integers. At even L they
  // occur at integers. Qualifying open cells contain both endpoints
  // in their closure because closed tolerances can only add samples.
  function bands(scores,level,minimum){
    check(scores.length===121&&Number.isInteger(level)&&level>=0&&level<=12&&minimum>0&&minimum<=1)
    const result=[]
    for(let j=0;j<=120;j++){
      if(!scores[j]||scores[j]<minimum)continue
      const radius=(level+j)%2
      const lo=Math.max(-30,(j-radius)/2-30),hi=Math.min(30,(j+radius)/2-30)
      if(result.length&&result.at(-1)[1]>=lo)result.at(-1)[1]=Math.max(result.at(-1)[1],hi)
      else result.push([lo,hi])
    }
    return result
  }
  function intervals(scores,level){
    const max=Math.max(...scores)
    return max?bands(scores,level,Math.max(Number.MIN_VALUE,max-1e-9)):[]
  }
  function verify(profiles,curve){
    for(const [i,r] of curve.entries()){
      for(const k of ["full","robust"]){
        if(!r[k]){check(!profiles[k]);continue}
        const scores=profiles[k][i],best=Math.max(...scores)
        check(Math.abs(best-r[k].value)<2e-9)
        if(r[k].value)check(Math.abs(scores[2*(30+r[k].offset)]-best)<2e-9)
      }
    }
  }
  return {profile,bands,intervals,verify}
})()
