/* Local single-pass investigation for enrolled sites. No file metadata,
   DOM state, network or system clock enters the likelihood. The field study
   remains a separate, preregistration-only workflow. */
const SkyMatch=(()=>{
  "use strict"
  const rate=4096,N=4096,F=1000,G=64,H=61,step=20000/G, speeds=[333,340,347]
  const sq=x=>x*x, sum=a=>a.reduce((x,y)=>x+y,0), max=a=>a.reduce((x,y)=>Math.max(x,y),-Infinity)
  const center=i=>(i+.5)*step-10000
  const guard=(ok,text)=>{if(!ok)throw Error(text)}
  const duration=t=>guard(t>=12&&t<=120.001,"Choose 12–120 seconds around one audible pass, including the approach and departure.")
  function pcm(buffer){
    const v=new DataView(buffer),s=i=>String.fromCharCode(...new Uint8Array(buffer,i,4))
    const u=i=>v.getUint32(i,true),w=i=>v.getUint16(i,true)
    const valid=ok=>guard(ok,"Choose a complete, uncompressed PCM WAV file.")
    valid(buffer.byteLength>=44&&s(0)==="RIFF"&&s(8)==="WAVE"&&u(4)+8===v.byteLength)
    let start=0,size,channels,hz,width,align
    for(let i=12;i+8<=v.byteLength;){
      const tag=s(i),n=u(i+4),j=i+8
      valid(j+n<=v.byteLength)
      if(tag==="fmt "){
        valid(!hz&&n>=16&&w(j)===1)
        channels=w(j+2);hz=u(j+4);width=w(j+14)/8;align=w(j+12)
        valid(channels>0&&channels<=8&&hz>=4000&&hz<=192000&&[1,2,3,4].includes(width)&&align===channels*width)
      }
      if(tag==="data"){valid(!start);start=j;size=n}
      i=j+n+n%2
    }
    valid(start&&hz&&size%align===0)
    const count=size/align
    duration(count/hz)
    const y=new Float32Array(count)
    for(let i=0,p=start;i<count;i++){
      let x=0
      for(let j=0;j<channels;j++,p+=width){
        x+=width===1?(v.getUint8(p)-128)/128:width===2?v.getInt16(p,true)/32768:
          width===3?((w(p)|(v.getUint8(p+2)<<16))<<8)/2147483648:v.getInt32(p,true)/2147483648
      }
      y[i]=x/channels
    }
    return resample(y,hz)
  }
  function resample(y,hz){
    duration(y.length/hz)
    if(hz===rate)return y
    // Windowed sinc, cut off well above the tracked band and below Nyquist.
    const ratio=hz/rate,m=Math.ceil(ratio*6),cut=3000/hz
    const kernels=new Map(),out=new Float32Array(Math.round(y.length/ratio))
    for(let i=0;i<out.length;i++){
      const t=i*ratio,p=Math.floor(t),key=Math.round((t-p)*128)
      let k=kernels.get(key)
      if(!k){
        k=new Float32Array(2*m+1)
        for(let j=-m;j<=m;j++){
          const z=j-key/128,a=Math.PI*z*cut
          k[j+m]=(a?Math.sin(a)/a:1)*cut*(.5+.5*Math.cos(Math.PI*z/(m+1)))
        }
        kernels.set(key,k)
      }
      let s=0
      for(let j=Math.max(-p,-m);j<=Math.min(y.length-1-p,m);j++)s+=k[j+m]*y[p+j]
      out[i]=s
    }
    return out
  }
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

  // Local metric tangent plane, including wrap across the antimeridian.
  function scale(lat){
    const phi=lat*Math.PI/180,w=1-.00669437999014*sq(Math.sin(phi))
    return [111319.490793*Math.cos(phi)/Math.sqrt(w),110574.275822/Math.pow(w,1.5)]
  }
  function coordinates(area,x,y){
    const [dx,dy]=scale(area.lat)
    return {lat:area.lat+y/dy,lon:SkyMap.wrap(area.lon+x/dx)}
  }
  async function nearby(index,area,seconds,progress=()=>{}){
    const {lat,lon,utc,height}=area
    guard([lat,lon,height,utc].every(Number.isFinite)&&Math.abs(lat)<=80&&Math.abs(lon)<=180&&
      height>=-500&&height<=5000,"Check the region centre, UTC and elevation.")
    const [dx,dy]=scale(lat)
    const left=utc-110,right=utc+seconds+30
    guard(index.summary.t0<=left&&index.summary.t1>=right,"Use an archive covering the entire clip, starting at least 110 seconds earlier and ending 30 seconds later.")
    const box=[SkyMap.wrap(lon-30000/dx),lat-30000/dy,SkyMap.wrap(lon+30000/dx),lat+30000/dy].join(',')
    const flights=new Map()
    for(let t=left;t<=right+59;t+=60){
      progress("Reading nearby traffic…")
      const frame=await index.windowAt(t,box)
      guard(!frame.capped,"The traffic index reached its safety limit. Choose a shorter, uncapped excerpt.")
      for(const f of frame.flights){
        if(!flights.has(f.id))flights.set(f.id,new Map())
        for(const p of f.points)if(p[0]>=left&&p[0]<=right)flights.get(f.id).set(p[0],p)
      }
    }
    const tracks=[]
    for(const values of flights.values()){
      const pts=[...values.values()].sort((p,q)=>p[0]-q[0])
      let piece=[],prior=null
      function end(){
        if(piece.length>=3&&piece.at(-1)[0]-piece[0][0]>=seconds*.6&&
           piece.some(p=>Math.hypot(p[1],p[2])<=27000))tracks.push(piece)
        piece=[]
      }
      for(const p of pts){
        const h=p[7]??p[3]
        if(p[8]||h==null||h*.3048<=height||h*.3048-height>16000){end();prior=null;continue}
        const q=[p[0]-utc,SkyMap.wrap(p[2]-lon)*dx,(p[1]-lat)*dy,h*.3048-height]
        if(prior){
          const a=piece.at(-1),dt=q[0]-a[0],v=Math.hypot(q[1]-a[1],q[2]-a[2],q[3]-a[3])/dt
          if(!SkyMap.canJoin(prior,p)||v<20||v>313||dt>40)end()
        }
        piece.push(q);prior=p
      }
      end()
    }
    guard(tracks.length<=120,"Too many track fragments for an exhaustive comparison. Use a shorter excerpt.")
    return tracks
  }
  function prepare(track){
    return track.map(([t,x,y,z])=>({t,x,y,z}))
  }
  // Precompute the predicted log-frequency ratio on a half-second arrival
  // grid. Solve for emission inside each supported segment, never extrapolate.
  function prediction(track,x,y,c,curve){
    curve.fill(NaN)
    let n=0
    for(let i=1;i<track.length;i++){
      const a=track[i-1],b=track[i],dt=b.t-a.t
      if(dt>40||dt<=0)continue
      const X=a.x-x,Y=a.y-y,U=b.x-a.x,V=b.y-a.y,W=b.z-a.z
      const first=a.t+Math.sqrt(X*X+Y*Y+a.z*a.z)/c
      const last=b.t+Math.sqrt(sq(b.x-x)+sq(b.y-y)+b.z*b.z)/c
      // For this straight segment solve c²d²=|R(t)−v d|² for the
      // positive delay d at arrival t. Bound the solve by the two arrivals.
      const ux=U/dt,uy=V/dt,uz=W/dt,den=c*c-ux*ux-uy*uy-uz*uz
      if(den<=0)continue
      for(let j=Math.max(0,Math.ceil((first+30)*2));j<curve.length&&j<=(last+30)*2;j++){
        const t=j*.5-30-a.t,rx=X+t*ux,ry=Y+t*uy,rz=a.z+t*uz
        const dot=rx*ux+ry*uy+rz*uz
        const delay=(Math.sqrt(dot*dot+den*(rx*rx+ry*ry+rz*rz))-dot)/den
        const f=(t-delay)/dt
        if(f< -1e-7||f>1.0000001)continue
        const p=X+f*U,q=Y+f*V,h=a.z+f*W
        const radial=(p*ux+q*uy+h*uz)/Math.sqrt(p*p+q*q+h*h)
        if(Math.abs(radial)<.93*c){curve[j]=-Math.log(1+radial/c);n++}
      }
    }
    return n
  }
  function quantile(clock,q){
    const target=q*sum(clock)
    let subtotal=0
    for(let j=0;j<H;j++){subtotal+=clock[j];if(subtotal>=target)return j-30}
    return 30
  }
  function summarize(mass,time,joint){
    const total=sum(mass)
    if(total<=0)return null
    const order=Array.from(mass.keys()).sort((a,b)=>mass[b]-mass[a])
    let weight=0,limit=Infinity
    for(const k of order){weight+=mass[k];limit=mass[k];if(weight>=.9*total)break}
    const region=mass.map(v=>+(v>=limit*(1-1e-9)))
    const seen=new Set(),parts=[]
    for(const k of order){
      if(!region[k]||seen.has(k))continue
      let m=0
      const queue=[k]
      seen.add(k)
      for(const p of queue){
        m+=mass[p]
        for(let j=-1;j<=1;j++)for(let i=-1;i<=1;i++){
          const h=p+j*G+i
          if(p%G+i>=0&&p%G+i<G&&region[h]&&!seen.has(h)){queue.push(h);seen.add(h)}
        }
      }
      const local=new Float64Array(H)
      for(const cell of queue)for(let b=0;b<H;b++)local[b]+=joint[cell*H+b]
      parts.push({x:center(k%G),y:center(Math.floor(k/G)),weight:m/total,
        lo:quantile(local,.05),hi:quantile(local,.95)})
    }
    parts.sort((a,b)=>b.weight-a.weight)
    return {mass,region,parts,area:sum(region)*sq(step/1000),time,lo:quantile(time,.05),hi:quantile(time,.95),total}
  }
  function drift(path){
    // Negative controls can carry a strong falling tone. Check the full
    // path against both constant-Hz-per-second and exponential sweeps.
    const mid=sum(path.map(p=>p.t))/path.length
    const denominator=sum(path.map(p=>sq(p.t-mid)))
    function error(log){
      const f=path.map(p=>log?Math.log(p.hz):p.hz)
      const a=sum(f)/path.length
      const b=sum(path.map((p,i)=>(p.t-mid)*(f[i]-a)))/denominator
      const residual=path.map((p,i)=>{
        const model=a+b*(p.t-mid)
        return sq(log?model-f[i]:Math.log(Math.max(1,model)/f[i]))
      })
      return Math.sqrt(sum(residual)/path.length)
    }
    return Math.min(error(true),error(false))
  }
  async function rank(trace,tracks,progress=async()=>{}){
    const {path,reason}=trace
    if(reason)return {reason}
    if(!tracks.length)return {reason:"No continuous airborne tracks cover the window. Check the archive date and coverage."}
    const simple=drift(path)
    const driftMessage="A simple pitch sweep fits this sound. There is too little evidence of aircraft motion."
    if(simple<.003)return {reason:driftMessage}
    let lostToDrift=false
    const m=Math.min(path.length,23),obs=Array.from({length:m},(_,i)=>path[Math.round(i*(path.length-1)/(m-1))])
    const logf=obs.map(p=>Math.log(p.hz)),ix=obs.map(p=>Math.round(p.t*2))
    const curve=new Float64Array(ix.at(-1)+H*2)
    const space=new Float64Array(G*G),time=new Float64Array(H),matches=[]
    const joint=new Float64Array(G*G*H),cells=new Float64Array(G*G*H)
    const variance=sum(logf.map(f=>sq(f-sum(logf)/m)))/m
    const sigma=.022, effective=8
    for(const [id,raw] of tracks.entries()){
      const track=prepare(raw),mass=new Float64Array(G*G),clock=new Float64Array(H)
      cells.fill(0)
      let best={rms:Infinity}
      for(let row=0;row<G;row++){
        if(row%16===0)await progress(id,tracks.length,row/G)
        const y=center(row)
        for(let col=0;col<G;col++){
          const x=center(col),k=row*G+col
          for(const c of speeds){
            if(!prediction(track,x,y,c,curve))continue
            for(let b=0;b<H;b++){
              const shift=2*b
              if(!Number.isFinite(curve[ix[0]+shift]+curve[ix[m-1]+shift]))continue
              let first=0,second=0
              for(let j=0;j<m;j++){
                const d=logf[j]-curve[ix[j]+shift]
                first+=d;second+=d*d
              }
              const err=Math.max(0,second/m-sq(first/m))
              if(!Number.isFinite(err)||err>.012)continue
              const w=Math.exp(-.5*effective*err/sq(sigma))
              mass[k]+=w;clock[b]+=w;cells[k*H+b]+=w
              if(err<best.rms*best.rms)best={rms:Math.sqrt(err),x,y,c,offset:b-30,hz:Math.exp(first/m)}
            }
          }
        }
      }
      if(!Number.isFinite(best.rms))continue
      prediction(track,best.x,best.y,best.c,curve)
      const fit=path.map(p=>best.hz*Math.exp(curve[Math.round(p.t*2)+2*(best.offset+30)]))
      // Recheck the selected hypothesis against all traced frames. A track
      // can win by default if the true aircraft is missing from the archive.
      best.check=Math.sqrt(sum(path.map((p,j)=>sq(Math.log(p.hz/fit[j]))))/path.length)
      if(!(best.check<=.015)||sq(best.check)>.35*variance)continue
      if(!(best.check<.75*simple)){lostToDrift=true;continue}
      const stats=summarize(mass,clock,cells)
      if(!stats)continue
      for(let k=0;k<joint.length;k++)joint[k]+=cells[k]
      for(let k=0;k<space.length;k++)space[k]+=mass[k]
      for(let k=0;k<H;k++)time[k]+=clock[k]
      matches.push({id,best,fit,...stats})
    }
    matches.sort((a,b)=>b.total-a.total)
    const lead=matches[0]
    if(!lead)return {reason:lostToDrift?driftMessage:"No track follows the measured pitch closely enough. The flight may be absent, outside the time window or changing engine speed."}
    const all=summarize(space,time,joint)
    for(const a of matches)a.weight=a.total/all.total
    return {matches,all,joint,simple,flat:Math.sqrt(variance)}
  }
  function project(joint){
    const space=new Float64Array(G*G),time=new Float64Array(H)
    for(let k=0;k<space.length;k++)for(let b=0;b<H;b++){
      const w=joint[k*H+b]
      space[k]+=w;time[b]+=w
    }
    return summarize(space,time,joint)
  }
  // Condition on the same receiver cell AND the same recorder offset.
  // Each pass already marginalized its own path, tone and propagation
  // alternatives. Multiplying separate spatial marginals loses the clock.
  function combine(passes){
    guard(passes.length>=2&&passes.length<=3,"Choose two or three different passes.")
    const missing=passes.findIndex(p=>!p?.joint)
    if(missing!==-1)return {reason:"Pass "+(missing+1)+" did not qualify. Inspect individual passes below."}
    const joint=new Float64Array(G*G*H).fill(1)
    for(const pass of passes){
      const m=max(pass.joint)
      guard(m>0&&Number.isFinite(m)&&pass.joint.length===joint.length,"No usable comparison grid.")
      for(let i=0;i<joint.length;i++)joint[i]*=pass.joint[i]/m
    }
    // Reject conflicting peaks before normalization. Otherwise even tiny
    // tails could appear to agree with near certainty.
    if(max(joint)<.05)return {reason:"The passes disagree on position or clock. Check their order, time gaps and archive coverage. You can inspect each pass separately."}
    return {all:project(joint),joint}
  }
  function atOffset(result,offset){
    guard(Number.isInteger(offset)&&Math.abs(offset)<=30,"Choose an offset within 30 seconds.")
    const joint=new Float64Array(G*G*H)
    const b=offset+30
    if(result.all.time[b]<.001*max(result.all.time))return null
    for(let k=b;k<joint.length;k+=H)joint[k]=result.joint[k]
    return project(joint)
  }
  function repeated(a,b){
    // Look for the same PCM up to a short trim, gain or polarity change.
    // This is a guard against mistakes, not authentication of a recording.
    for(let lag=-256;lag<=256;lag++){
      const start=Math.max(0,-lag),end=Math.min(a.length,b.length-lag)
      let aa=0,bb=0,ab=0
      for(let k=start;k<end;k+=41){aa+=a[k]*a[k];bb+=b[k+lag]*b[k+lag];ab+=a[k]*b[k+lag]}
      if(aa&&bb&&ab*ab>=.998*aa*bb)return true
    }
    return false
  }
  function validateSession(clips){
    guard(clips.length>=1&&clips.length<=3,"Choose up to three clips.")
    for(const [i,c] of clips.entries()){
      duration(c.y.length/rate)
      const dt=c.utc-clips[0].utc
      guard(Number.isFinite(c.utc)&&Number.isInteger(dt)&&dt+c.y.length/rate<=2700&&
        (!i||c.utc>=clips[i-1].utc+clips[i-1].y.length/rate),
        "Keep clips in time order, without overlap, within 45 minutes of the first start.")
      for(let j=0;j<i;j++){
        guard(!repeated(clips[j].y,c.y),"The same audio appears twice. Use different passes from one stationary recorder.")
      }
    }
  }
  function examplePass(index){
    if(index===0)return example()
    guard(index===1||index===2,"Unknown example pass.")
    const [angle,offset,v,h,tc,tone]=index===1?[Math.PI/2,500,142,1320,11,184]:[-.85,150,112,1580,19,228]
    const ux=Math.cos(angle),uy=Math.sin(angle)
    const along=1240*ux+1550*uy,across=-1240*uy+1550*ux-offset
    const distance=Math.hypot(across,h)
    const track=Array.from({length:48},(_,i)=>{
      const t=i*4-76,d=v*(t-tc)
      return [t,d*ux-offset*uy,d*uy+offset*ux,h]
    })
    const y=new Float32Array(rate*42)
    let phase=0,state=51932+index
    for(let i=0;i<y.length;i++){
      const t=i/rate+7-tc-along/v,c=340,b=v/c
      const u=(t-Math.hypot(t*b,distance*Math.sqrt(1-b*b)/c))/(1-b*b)
      const r=Math.hypot(u*v,distance)
      phase+=2*Math.PI*tone/(1+v*v*u/(r*c))/rate
      state=(Math.imul(state,1664525)+1013904223)>>>0
      y[i]=.19*distance/r*(Math.sin(phase)+.19*Math.sin(phase*2))+.064*(state/4294967296-.5)
    }
    return {y,tracks:[track],utc:Date.UTC(2026,0,1,16,15)/1000+index*480}
  }
  // Simulated audio is independently synthesized at the sample rate, before
  // any spectral analysis. No emitter identity, event time or location is
  // passed to trace() or rank().
  function example(mode="crossing"){
    const track=(angle,offset,v,h,tc)=>Array.from({length:45},(_,i)=>{
      const t=i*4-76,d=(t-tc)*v
      return [t,d*Math.cos(angle)-offset*Math.sin(angle),d*Math.sin(angle)+offset*Math.cos(angle),h]
    })
    const tracks=[track(0,0,124,1160,17),track(1.04,1600,76,2600,18),track(-.8,-600,195,3900,33)]
    const y=new Float32Array(rate*42)
    let phase=0,state=71413
    for(let i=0;i<y.length;i++){
      const t=i/rate+7-17-1240/124,c=340,h=Math.hypot(1160,1550),b=124/c
      const u=(t-Math.hypot(t*b,h*Math.sqrt(1-b*b)/c))/(1-b*b)
      const r=Math.hypot(u*124,h)
      const f=mode==="steady"?237:237/(1+124*124*u/(r*c))
      phase+=2*Math.PI*f/rate
      state=(Math.imul(state,1664525)+1013904223)>>>0
      y[i]=.19*h/r*(Math.sin(phase)+.19*Math.sin(phase*2))+.064*(state/4294967296-.5)
    }
    if(mode==="missing")tracks.shift()
    return {y,tracks,utc:Date.UTC(2026,0,1,16,15)/1000}
  }
  return {pcm,resample,spectrum,trace,nearby,coordinates,rank,combine,atOffset,validateSession,example,examplePass,prepare,prediction,G,step,rate}
})()
