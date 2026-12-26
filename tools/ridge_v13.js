// Pinned comparison from v1.3.0, f942ae35619da24cc816264e488ed4b9096e0bd9.
/* Local single-pass investigation for enrolled sites. No file metadata,
   DOM state, network or system clock enters the likelihood. The field study
   remains a separate, preregistration-only workflow. */
const SkyLegacy=(()=>{
  "use strict"
  const rate=4096,N=4096,F=1000,G=64,H=61,step=20000/G, speeds=[333,340,347]
  const sq=x=>x*x, sum=a=>a.reduce((x,y)=>x+y,0), max=a=>a.reduce((x,y)=>Math.max(x,y),-Infinity)
  const center=i=>(i+.5)*step-10000
  const guard=(ok,text)=>{if(!ok)throw Error(text)}
  const duration=t=>guard(t>=12&&t<=120.001,"Choose 12–120 seconds around one audible pass, including the approach and departure.")

  function spectrum(y){
    duration(y.length/rate)
    const bit=new Uint16Array(N),re=new Float64Array(N),im=new Float64Array(N)
    const cos=new Float64Array(N/2),sin=new Float64Array(N/2),win=new Float64Array(3072)
    for(let i=1;i<N;i++)bit[i]=(bit[i>>1]>>1)|((i&1)<<11)
    for(let i=0;i<N/2;i++){cos[i]=Math.cos(i*Math.PI*2/N);sin[i]=-Math.sin(i*Math.PI*2/N)}
    for(let i=0;i<win.length;i++)win[i]=.5-.5*Math.cos(i*Math.PI*2/win.length)
    const frames=[]
    for(let p=0;p+win.length<=y.length;p+=1024){
      re.fill(0);im.fill(0)
      for(let k=0;k<win.length;k++)re[bit[k]]=win[k]*y[p+k]
      for(let h=1;h<N;h*=2)for(let i=0;i<N;i+=h*2)for(let j=0;j<h;j++){
        const a=i+j,b=a+h,k=j*N/(2*h),x=re[b]*cos[k]-im[b]*sin[k],z=im[b]*cos[k]+re[b]*sin[k]
        re[b]=re[a]-x;im[b]=im[a]-z;re[a]+=x;im[a]+=z
      }
      const row=new Float32Array(F)
      for(let k=0;k<F;k++)row[k]=10*Math.log10(1e-12+sq(re[k])+sq(im[k]))
      frames.push(row)
    }
    const temp=new Float32Array(frames.length)
    for(let k=0;k<F;k++){
      for(let i=0;i<frames.length;i++)temp[i]=frames[i][k]
      const base=temp.sort()[frames.length>>1]
      for(const row of frames)row[k]-=base
    }
    for(const row of frames){
      const base=row.slice().sort()[F>>1]
      for(let k=0;k<F;k++)row[k]=Math.min(48,Math.max(-24,row[k]-base))
    }
    return frames
  }
  function trace(frames){
    // Port of the signal-only ridge search in sky.study.audio. Use high
    // contrast local maxima so a path through broadband noise is not a tone.
    const parents=[],path=[]
    let prev=new Float32Array(F)
    for(const row of frames){
      const next=new Float32Array(F),parent=new Int16Array(F)
      for(let k=55;k<=950;k++){
        let best=-Infinity
        for(let j=Math.max(55,k-2);j<=Math.min(950,k+11);j++){
          const score=prev[j]-.14*Math.abs(k-j)-(j<k ? .09 : 0)
          if(score>best){best=score;parent[k]=j}
        }
        next[k]=best+Math.max(-1,row[k]/6-.6)
      }
      prev=next;parents.push(parent)
    }
    let k=55
    for(let j=56;j<=950;j++)if(prev[j]>prev[k])k=j
    for(let i=frames.length-1;i>=0;i--){
      const z=frames[i]
      if(z[k]>=15&&z[k]>(z[k-9]+z[k+9])/2+9)path.unshift({i,t:i/4+.375,hz:k})
      k=parents[i][k]
    }
    const n=path.length,edge=Math.max(3,Math.floor(n/6))
    const mean=a=>sum(a.map(p=>p.hz))/a.length
    const change=n?Math.log(mean(path.slice(0,edge))/mean(path.slice(-edge))):0
    const reason=n<Math.max(24,.43*frames.length)||path.at(-1).t-path[0].t<9?
      "Too little sustained tonal sound. Include a clear approach and departure.":
      change<.075?"No clear downward pitch shift. A steady or rising tone cannot support a pass.":""
    return {path,change,reason}
  }

  return {spectrum,trace}
})()
