/* Local exploration of one to three passages for enrolled sites. No file metadata,
   DOM state, network or system clock enters the likelihood. The field study
   remains a separate, preregistration-only workflow. */
const SkyMatch=(()=>{
  "use strict"
  const rate=4096,N=4096,F=1350,G=64,H=61,step=20000/G, speeds=[333,340,347]
  const sq=x=>x*x, sum=a=>a.reduce((x,y)=>x+y,0), max=a=>a.reduce((x,y)=>Math.max(x,y),-Infinity)
  // Keep all nine samples of a display cell separate until after fusion.
  // Each row in a joint grid stores 61 clock values for one sample.
  const sub=3,side=G*sub,probes=sub*sub,size=side*side*H
  const center=i=>(i+.5)*step/sub-10000
  function point(cell,sample){
    return {x:center(cell%G*sub+sample%sub),
      y:center(Math.floor(cell/G)*sub+Math.floor(sample/sub))}
  }
  function supports(result,cell,offset){
    if(!result.joint)return false
    const start=cell*probes*H+offset+30
    for(let a=0;a<probes;a++)if(result.joint[start+a*H]>0)return true
    return false
  }
  const guard=(ok,text)=>{if(!ok)throw Error(text)}
  const duration=t=>guard(t>=12&&t<=120.001,"Choose 12–120 seconds around one audible pass, including the approach and departure.")
  const valid=ok=>guard(ok,"Choose a complete PCM or 32-bit float WAV recording.")
  // Ask only for the RIFF headers and sample ranges. In particular, a
  // location-bearing LIST/BEXT chunk is never copied into an analysis buffer.
  function* waveHeader(size){
    valid(Number.isSafeInteger(size)&&size>=44&&size<=2**31)
    const head=yield [0,12]
    valid(head.getUint32(0)===0x52494646&&head.getUint32(8)===0x57415645&&head.getUint32(4,true)+8===size)
    let start=0,bytes=0,hz,width,channels,align,floating
    for(let i=12,count=0;i<size;){
      valid(++count<=512&&i+8<=size)
      const entry=yield [i,8],tag=entry.getUint32(0),length=entry.getUint32(4,true)
      i+=8
      valid(i+length<=size)
      if(tag===0x666d7420){
        valid(!hz&&length>=16)
        const f=yield [i,Math.min(length,40)]
        let codec=f.getUint16(0,true)
        if(codec===65534){
          valid(length>=40&&f.getUint16(16,true)>=22&&f.getUint16(18,true)===f.getUint16(14,true)&&
            f.getUint32(28)===0x00001000&&f.getUint32(32)===0x800000aa&&f.getUint32(36)===0x00389b71)
          codec=f.getUint32(24,true)
        }
        channels=f.getUint16(2,true);hz=f.getUint32(4,true)
        align=f.getUint16(12,true);width=f.getUint16(14,true)/8
        floating=codec===3
        valid((codec===1||floating&&width===4)&&channels>=1&&channels<=8&&
          hz>=4000&&hz<=192000&&[1,2,3,4].includes(width)&&align===channels*width&&f.getUint32(8,true)===align*hz)
      }
      if(tag===0x64617461){valid(!start);start=i;bytes=length}
      i+=length+(length&1)
    }
    valid(start&&hz&&bytes%align===0)
    const count=bytes/align,seconds=count/hz
    guard(seconds>=12&&seconds<=2700,"Choose a recording between 12 seconds and 45 minutes.")
    return {start,count,hz,width,channels,align,floating,seconds}
  }
  function readMono(v,format){
    const {channels,width,align,floating}=format
    const y=new Float32Array(v.byteLength/align)
    for(let i=0,p=0;i<y.length;i++){
      let x=0
      for(let j=0;j<channels;j++,p+=width){
        x+=floating?v.getFloat32(p,true):width===1?(v.getUint8(p)-128)/128:
          width===2?v.getInt16(p,true)/32768:width===3?
          ((v.getUint16(p,true)|(v.getUint8(p+2)<<16))<<8)/2147483648:v.getInt32(p,true)/2147483648
      }
      valid(Number.isFinite(x))
      y[i]=Math.max(-1,Math.min(1,x/channels))
    }
    return y
  }
  // Same windowed-sinc filter for synchronous clips and streamed sessions.
  // Compute indices in the original sample clock so chunks introduce no drift.
  function converter(hz){
    const ratio=hz/rate,m=Math.ceil(ratio*6),cut=3000/hz,kernels=[]
    function convert(y,origin,out,start,end){
      if(hz===rate){out.set(y.subarray(start-origin,end-origin),start);return}
      for(let i=start;i<end;i++){
        const t=i*ratio,p=Math.floor(t)-origin,key=Math.round((t-Math.floor(t))*128)
        let k=kernels[key]
        if(!k){
          k=new Float32Array(2*m+1)
          for(let j=-m;j<=m;j++){
            const z=j-key/128,a=Math.PI*z*cut
            k[j+m]=(a?Math.sin(a)/a:1)*cut*(.5+.5*Math.cos(Math.PI*z/(m+1)))
          }
          kernels[key]=k
        }
        let s=0
        for(let j=Math.max(-p,-m);j<=Math.min(y.length-1-p,m);j++)s+=k[j+m]*y[p+j]
        out[i]=s
      }
    }
    return {convert,m,ratio}
  }
  function resample(y,hz){
    duration(y.length/hz)
    if(hz===rate)return y
    const out=new Float32Array(Math.round(y.length*rate/hz))
    converter(hz).convert(y,0,out,0,out.length)
    return out
  }
  function pcm(buffer){
    const gen=waveHeader(buffer.byteLength)
    let step=gen.next()
    while(!step.done)step=gen.next(new DataView(buffer,...step.value))
    const f=step.value
    duration(f.seconds)
    return resample(readMono(new DataView(buffer,f.start,f.count*f.align),f),f.hz)
  }
  async function bytes(file,at,size){
    const buf=await file.slice(at,at+size).arrayBuffer()
    valid(buf.byteLength===size)
    return new DataView(buf)
  }
  async function inspectWave(file){
    const gen=waveHeader(file.size)
    let step=gen.next()
    while(!step.done)step=gen.next(await bytes(file,...step.value))
    return step.value
  }
  async function readWave(file,progress=()=>{}){
    const f=await inspectWave(file)
    const out=new Float32Array(Math.round(f.seconds*rate))
    const {m,ratio,convert}=converter(f.hz)
    const chunk=rate*Math.max(1,Math.min(12,Math.floor(8*1024**2/(f.hz*f.align))))
    for(let i=0;i<out.length;i+=chunk){
      const start=Math.max(0,Math.floor(i*ratio)-m)
      const end=Math.min(out.length,i+chunk),stop=Math.min(f.count,Math.ceil(end*ratio)+m+1)
      await progress(i/out.length)
      const v=await bytes(file,f.start+start*f.align,(stop-start)*f.align)
      convert(readMono(v,f),start,out,i,end)
    }
    await progress(1)
    return out
  }
  function powers(y){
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
    return frames
  }
  function whiten(frames){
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
  function spectrum(y){
    duration(y.length/rate)
    return whiten(powers(y))
  }
  function trace(frames){
    // Contrast above adjacent bins supports a moving line. Limit rapid
    // jumps in fractional pitch so a switch of harmonics is expensive.
    const parents=[],path=[],lo=55,hi=F-50
    const delta=Float64Array.from({length:F},(_,k)=>.018+26/Math.max(k,130))
    let prev=new Float32Array(F)
    for(const row of frames){
      const next=new Float32Array(F),parent=new Int16Array(F)
      for(let k=lo;k<=hi;k++){
        let best=-Infinity
        const end=Math.min(hi,k+Math.min(19,2+Math.ceil(.022*k)))
        for(let j=Math.max(lo,k-2);j<=end;j++){
          const d=Math.abs(k-j)
          const score=prev[j]-d*(delta[k]+.017*d)-(j<k ? .15 : 0)
          if(score>best){best=score;parent[k]=j}
        }
        next[k]=best+Math.max(-1,row[k]/6-.6)
      }
      prev=next;parents.push(parent)
    }
    let k=lo
    for(let j=lo+1;j<=hi;j++)if(prev[j]>prev[k])k=j
    for(let i=frames.length-1;i>=0;i--){
      const z=frames[i],contrast=z[k]-(z[k-9]+z[k+9])/2
      if(z[k]>=12&&contrast>8){
        const d=z[k-1]+z[k+1]-2*z[k]
        const fine=d<0 ? .5*(z[k-1]-z[k+1])/d:0
        path.push({i,t:i/4+.375,hz:k+Math.max(-.5,Math.min(.5,fine))})
      }
      k=parents[i][k]
    }
    path.reverse()
    const n=path.length,edge=Math.max(3,Math.floor(n/6))
    const mean=a=>sum(a.map(p=>p.hz))/a.length
    const change=n?Math.log(mean(path.slice(0,edge))/mean(path.slice(-edge))):0
    let down=0,up=0,j=0,leaps=0
    for(let i=0;i<n;i++){
      const a=path[i],b=path[i+1]
      if(b&&Math.abs(Math.log(a.hz/b.hz))>Math.max(.085,.065*(b.t-a.t)))leaps++
      while(j<n&&path[j].t<a.t+2)j++
      if(j<n&&path[j].t<=a.t+4){
        const d=Math.log(a.hz/path[j].hz)
        if(d>.002)down++
        if(d<-.002)up++
      }
    }
    const falling=down/Math.max(1,down+up)
    const reason=n<Math.max(24,.22*frames.length)||path.at(-1).t-path[0].t<9?
      "Too little sustained tonal sound. Include a clear approach and departure.":
      change<.075||falling<.66||down<8?"No consistent downward pitch shift. Choose a clear pass with a falling tone.":
      leaps?"The tone jumps between frequencies. Try a section with less overlap.":""
    return {path,change,falling,reason}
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
    const segments=[]
    for(let i=1;i<track.length;i++){
      const [t,x,y,z]=track[i-1],[end,e,n,h]=track[i],dt=end-t
      if(dt<=0||dt>40)continue
      const u=(e-x)/dt,v=(n-y)/dt,w=(h-z)/dt
      segments.push({t,x,y,z,end,e,n,h,u,v,w,speed:u*u+v*v+w*w})
    }
    return segments
  }
  // Along a segment, write P for the position at arrival time if the
  // velocity continued, and delay d for the positive root of |P-vd|=cd.
  // The derivative of emission time is c² d / sqrt((P·v)²+(c²-v²)|P|²).
  // Compute the identical ratio for the trace and the moving overlay.
  function arrival(segment,x,y,c,t){
    const {u,v,w,speed}=segment
    if(speed>=c*c)return null
    const delta=t-segment.t,rx=segment.x-x+delta*u,ry=segment.y-y+delta*v,rz=segment.z+delta*w
    const dot=rx*u+ry*v+rz*w,length=rx*rx+ry*ry+rz*rz
    const disc=Math.sqrt(dot*dot+(c*c-speed)*length)
    const delay=(disc-dot)/(c*c-speed),emission=t-delay,ratio=c*c*delay/disc
    if(emission<segment.t-1e-7||emission>segment.end+1e-7||!(ratio>0))return null
    return {delay,emission,ratio,x:rx+x-u*delay,y:ry+y-v*delay,z:rz-w*delay,u,v}
  }
  function soundAt(track,fit,elapsed){
    const start=elapsed+fit.offset
    for(const segment of prepare(track)){
      if(segment.t>start)break
      const p=arrival(segment,fit.x,fit.y,fit.c,start)
      if(p)return {...p,hz:fit.hz*p.ratio}
    }
    return null
  }
  // Match the STFT centres on the arrival grid for every integer clock
  // shift. Use the earlier segment at a shared endpoint, as in soundAt().
  function prediction(track,x,y,c,curve,div=2,frac=0){
    curve.fill(NaN)
    let n=0
    const c2=c*c
    for(const a of track){
      const X=a.x-x,Y=a.y-y,den=c2-a.speed
      if(den<=0)continue
      const first=a.t+Math.sqrt(X*X+Y*Y+a.z*a.z)/c
      const last=a.end+Math.sqrt(sq(a.e-x)+sq(a.n-y)+a.h*a.h)/c
      const hi=Math.min(curve.length-1,Math.floor((last+30-frac+1e-8)*div))
      const q=X*X+Y*Y+a.z*a.z,dot0=X*a.u+Y*a.v+a.z*a.w
      for(let j=Math.max(0,Math.ceil((first+30-frac-1e-8)*div));j<=hi;j++){
        if(Number.isFinite(curve[j]))continue
        const dt=j/div-30+frac-a.t,dot=dot0+dt*a.speed,dd=q+dt*(dot+dot0)
        const ratio=c2/den*(1-dot/Math.sqrt(dot*dot+den*dd))
        if(ratio>1/1.93&&ratio<1/.07){curve[j]=Math.log(ratio);n++}
      }
    }
    return n
  }
  // Derive a pitch-noise allowance from the median second difference. A
  // very clean tone should not admit all the matches of a noisy pass.
  function allowance(path){
    const rough=[]
    for(let i=1;i+1<path.length;i++){
      const a=path[i-1],b=path[i],c=path[i+1]
      if(a.i+1!==b.i||b.i+1!==c.i)continue
      rough.push(Math.abs(Math.log(b.hz/Math.sqrt(a.hz*c.hz))))
    }
    rough.sort((a,b)=>a-b)
    const jitter=rough.length>=8?rough[rough.length>>1]*1.4826/Math.sqrt(1.5):.002
    return Math.min(.015,.005+2.5*jitter)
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
      for(const cell of queue)for(let a=0;a<probes;a++){
        const start=(cell*probes+a)*H
        for(let b=0;b<H;b++)local[b]+=joint[start+b]
      }
      // Show an actual supported position/clock pair in the peak cell.
      const base=k*probes*H
      let peak=0
      for(let j=1;j<probes*H;j++)if(joint[base+j]>joint[base+peak])peak=j
      parts.push({...point(k,Math.floor(peak/H)),offset:peak%H-30,weight:m/total,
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
  // A smooth pitch bend can fit many unrelated trajectories. Fit a cubic
  // in log pitch using an orthogonal basis on the actual observed times.
  // Keep this test outside the audio-only proposal generator.
  function bend(path){
    const n=path.length,t0=path[0].t,span=path[n-1].t-t0
    const t=path.map(p=>2*(p.t-t0)/span-1)
    const residual=path.map(p=>Math.log(p.hz))
    function remove(y,v){
      let a=0,b=0
      for(let i=0;i<n;i++){a+=y[i]*v[i];b+=v[i]*v[i]}
      for(let i=0;i<n;i++)y[i]-=a/b*v[i]
    }
    const basis=[]
    for(let k=0;k<=3;k++){
      const col=t.map(x=>x**k)
      for(const v of basis)remove(col,v)
      basis.push(col)
      remove(residual,col)
    }
    return Math.sqrt(sum(residual.map(sq))/n)
  }
  // Test endpoints, then the middle of each remaining interval. Partial
  // squared deviations about their own fitted mean cannot decrease when
  // more frames are added. This makes early rejection exact.
  function arranged(path){
    const order=[0,path.length-1],ranges=[[0,path.length-1]]
    for(const [a,b] of ranges){
      if(b-a<=1)continue
      const j=(a+b)>>1
      order.push(j);ranges.push([a,j],[j,b])
    }
    const ix=Int32Array.from(order,j=>path[j].i)
    const values=Float64Array.from(order,j=>Math.log(path[j].hz))
    const mean=sum(values)/values.length
    const variance=sum(values.map(v=>sq(v-mean)))/values.length
    return {ix,values,variance}
  }
  // A bounded search over tiles. At a fixed arrival time write s for the
  // displacement along a segment's velocity and h for the distance across
  // it. The receiver tile changes either projection by at most its radius.
  // Bound the same analytic log pitch used by prediction(), monotonically
  // decreasing in s, with the h ordering reversed when s changes sign.
  function logRatio(s,h,v,c){
    const den=c*c-v*v
    return Math.log(c*c/den*(1-v*s/Math.sqrt(sq(c*s)+den*h*h)))
  }
  function envelope(track,x,y,c,r,low,high){
    low.fill(Infinity);high.fill(-Infinity)
    for(const a of track){
      const v=Math.sqrt(a.speed)
      if(v>=c)continue
      const X=a.x-x,Y=a.y-y,dist=X*X+Y*Y+a.z*a.z
      const start=a.t+(Math.sqrt(dist)-r)/c
      const stop=a.end+(Math.sqrt(sq(a.e-x)+sq(a.n-y)+sq(a.h))+r)/c
      const lo=Math.max(0,Math.ceil((start+30-.375)*4))
      const hi=Math.min(low.length-1,Math.floor((stop+30-.375)*4))
      const along=v?(X*a.u+Y*a.v+a.z*a.w)/v:0
      const cross=Math.sqrt(Math.max(0,dist-sq(along)))
      const near=Math.max(0,cross-r),far=cross+r
      for(let j=lo;j<=hi;j++){
        const s=along+v*(j/4-30+.375-a.t)
        const bottom=s+r>0?logRatio(s+r,near,v,c):logRatio(s+r,far,v,c)
        const top=s-r<0?logRatio(s-r,near,v,c):logRatio(s-r,far,v,c)
        low[j]=Math.min(low[j],bottom-1e-8)
        high[j]=Math.max(high[j],top+1e-8)
      }
    }
  }
  // The distance between two disjoint intervals of possible source tones
  // costs at least half its square for any common tone. Add only disjoint
  // pairs. Skip a tile only when no offset could pass the full RMS test.
  function eligible(obs,bound,low,high){
    const {ix,values}=obs,n=ix.length
    let supported=false
    for(let b=0;b<H;b++){
      const shift=b*4
      if(!Number.isFinite(low[shift+ix[0]]+low[shift+ix[1]]))continue
      supported=true
      let loss=0
      for(let j=0;j+1<n;j+=2){
        const a=shift+ix[j],z=shift+ix[j+1],d=values[j]-values[j+1]
        const gap=Math.max(0,d-high[a]+low[z],low[a]-high[z]-d)
        loss+=.5*gap*gap
        if(loss>bound)break
      }
      if(loss<=bound)return 2
    }
    return supported?1:0
  }
  async function scoreGrid(segments,obs,limit,field,progress){
    const {ix,values}=obs,n=ix.length,bound=n*limit*limit,delta=Math.sqrt(2*bound)
    const curve=new Float64Array(ix[1]+4*(H-1)+1)
    const inv=Float64Array.from({length:n},(_,j)=>1/(j+1))
    const first=segments[0],last=segments.at(-1)
    const left=.375+ix[0]/4-30,right=.375+ix[1]/4-30
    let best=null,supported=false
    if(!first)return {best,supported}
    const tile=8,radius=(tile-1)*step/(sub*Math.SQRT2)+.001
    const low=new Float64Array(curve.length),high=new Float64Array(curve.length)
    for(let top=0;top<side;top+=tile){
      await progress(top/side)
      for(let edge=0;edge<side;edge+=tile)for(const c of speeds){
        const mid=(tile-1)/2
        envelope(segments,center(edge+mid),center(top+mid),c,radius,low,high)
        const possible=eligible(obs,bound,low,high)
        // An envelope is only a bound. If pitch already rules the tile
        // out, test its clock coverage until one actual sample qualifies.
        if(!possible||possible===1&&supported)continue
        for(let row=top;row<top+tile;row++)for(let col=edge;col<edge+tile;col++){
          const x=center(col),y=center(row),cell=Math.floor(row/sub)*G+Math.floor(col/sub)
          const k=cell*probes+row%sub*sub+col%sub
          const start=Math.sqrt(sq(first.x-x)+sq(first.y-y)+sq(first.z))
          const end=Math.sqrt(sq(last.e-x)+sq(last.n-y)+sq(last.h))
          // Skip shifts whose first or last pitch measurement would
          // require extrapolation beyond the observed flight.
          const lo=Math.max(0,Math.ceil(first.t+start/c-left-1e-8))
          const hi=Math.min(H-1,Math.floor(last.end+end/c-right+1e-8))
          if(hi<lo)continue
          supported=true
          if(possible===1)continue
          prediction(segments,x,y,c,curve,4,.375)
          for(let b=lo;b<=hi;b++){
            const shift=4*b
            const p=values[0]-curve[ix[0]+shift],q=values[1]-curve[ix[1]+shift]
            if(!(Math.abs(p-q)<=delta))continue
            let mean=.5*(p+q),loss=.5*sq(p-q)
            for(let j=2;j<n;j++){
              const d=values[j]-curve[ix[j]+shift]-mean
              mean+=d*inv[j]
              loss+=d*d*(1-inv[j])
              if(!(loss<=bound))break
            }
            if(!(loss<=bound))continue
            const err=loss/n
            // Eight effective observations and a 2.2% residual scale.
            // Each admitted sound speed contributes a separate weight.
            field[k*H+b]+=Math.exp(-.5*8*err/sq(.022))
            if(!best||err<best.err)best={err,x,y,c,offset:b-30,hz:Math.exp(mean)}
          }
        }
      }
    }
    return {best,supported}
  }
  async function rank(trace,tracks,progress=async()=>{}){
    const {path,reason}=trace
    if(reason)return {reason}
    if(!tracks.length)return {reason:"No continuous airborne tracks cover the window. Check the archive date and coverage."}
    const simple=drift(path),smooth=bend(path)
    if(simple<.003)return {reason:"A simple pitch sweep fits this sound. There is too little evidence of aircraft motion."}
    const obs=arranged(path),limit=Math.min(allowance(path),.75*simple,.75*smooth,Math.sqrt(.35*obs.variance))
    const joint=new Float32Array(size),cells=new Float32Array(size),matches=[]
    const reject={coverage:0,shape:0}
    for(const [id,raw] of tracks.entries()){
      cells.fill(0)
      const {best,supported}=await scoreGrid(prepare(raw),obs,limit,cells,
        f=>progress(id,tracks.length,f))
      if(!supported){reject.coverage++;continue}
      if(!best){reject.shape++;continue}
      best.check=Math.sqrt(best.err)
      const stats=project(cells)
      for(let i=0;i<joint.length;i++)joint[i]+=cells[i]
      matches.push({id,best,...stats})
    }
    matches.sort((a,b)=>b.total-a.total)
    if(!matches.length)return {reject,limit,simple,smooth,reason:reject.shape?
      "No path fit the whole trace well enough to distinguish it from a smooth pitch change. Check the time and flight coverage.":
      "None of the available paths span the measured tone. Check the time and archive coverage."}
    const all=project(joint)
    for(const a of matches)a.weight=a.total/all.total
    return {matches,all,joint,simple,smooth,reject,limit,flat:Math.sqrt(obs.variance)}
  }
  function project(joint){
    const space=new Float64Array(G*G),time=new Float64Array(H)
    for(let k=0;k<space.length;k++)for(let a=0;a<probes;a++){
      const start=(k*probes+a)*H
      for(let b=0;b<H;b++){
        const w=joint[start+b]
        space[k]+=w;time[b]+=w
      }
    }
    return summarize(space,time,joint)
  }
  // Condition on the same receiver sample AND the same recorder offset.
  // Each pass already marginalized its own path, tone and propagation
  // alternatives. Multiplying separate spatial marginals loses the clock.
  function combine(passes){
    guard(passes.length>=2&&passes.length<=3,"Choose two or three different passes.")
    const missing=passes.findIndex(p=>!p?.joint)
    if(missing!==-1)return {reason:"Pass "+(missing+1)+" did not qualify. Inspect individual passes below."}
    const joint=new Float32Array(size).fill(1)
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
    const joint=new Float32Array(size)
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
  return {pcm,readWave,inspectWave,resample,spectrum,powers,whiten,drift,bend,trace,nearby,coordinates,rank,combine,atOffset,validateSession,example,examplePass,prepare,prediction,soundAt,allowance,G,step,rate,speeds,point,probes,supports}
})()
