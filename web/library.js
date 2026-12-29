/* Indexed traffic only. Parse bounded, deflated records locally with the File
   API, using the exact same 30-byte observations as sky.archive. */
const SkyLibrary=(()=>{
  const decoder=new TextDecoder('utf-8',{fatal:true})
  const need=(condition,message="Not a valid Skyharmonic traffic archive.")=>{
    if(!condition)throw Error(message)
  }
  const view=bytes=>new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength)
  const bytes=async(file,offset,length,limit=32*1024*1024)=>{
    need(Number.isSafeInteger(offset)&&offset>=0&&Number.isSafeInteger(length)&&length>=0&&length<=limit&&offset+length<=file.size)
    const body=new Uint8Array(await file.slice(offset,offset+length).arrayBuffer())
    need(body.byteLength===length)
    return body
  }
  async function inflate(input,limit){
    const reader=new Blob([input]).stream().pipeThrough(new DecompressionStream('deflate')).getReader()
    const parts=[]
    let n=0
    for(;;){
      const {done,value}=await reader.read()
      if(done)break
      n+=value.byteLength
      if(n>limit){await reader.cancel();throw Error("Archive record exceeds its safety limit.")}
      parts.push(value)
    }
    const arr=new Uint8Array(n)
    let cursor=0
    for(const part of parts){arr.set(part,cursor);cursor+=part.byteLength}
    return arr
  }
  async function points(blob){
    const data=await inflate(blob,30*15000)
    need(data.length&&data.length%30===0)
    const d=view(data),out=[]
    for(let i=0;i<data.length;i+=30){
      const t=d.getFloat64(i,true),y=d.getInt32(i+8,true)*1e-6,x=d.getInt32(i+12,true)*1e-6
      const ft=d.getInt32(i+16,true),geo=d.getInt32(i+20,true)
      const speed=d.getUint16(i+24,true),bearing=d.getUint16(i+26,true)
      const mode=d.getUint8(i+28),ground=d.getUint8(i+29)
      need(t>=0&&t<4102444800&&Math.abs(x)<=180&&Math.abs(y)<=90&&mode<=4&&ground<=1)
      out.push([t,y,x,ft===-2147483648?null:ft,speed===65535?null:speed/10,
                bearing===65535?null:bearing/10,mode,geo===-2147483648?null:geo,!!ground])
    }
    return out
  }
  function flight(row){
    const [id,hex,reg,model,name,call,t0,t1,n,covered,gaps,max_gap,start,len]=row
    need(Number.isSafeInteger(id)&&[hex,reg,model,name,call].every(x=>typeof x==="string"&&x.length<=70)&&
      [t0,t1,n,covered,gaps,max_gap,start,len].every(Number.isFinite)&&t1>=t0&&n>=1&&n<=300000&&len>0)
    return {id,hex,reg,model,name,call,t0,t1,n,covered,gaps,max_gap,start,len}
  }
  // Each short prefix points to a list ordered by observation count,
  // then ID. One 32-bit offset per field and prefix length. The matcher
  // never builds this directory. The explorer warms it in idle slices.
  function createSearch(lookup){
    const rank=(a,b)=>b.n-a.n||a.id-b.id
    const matches=(f,q)=>f.call.startsWith(q)||f.hex.startsWith(q)||f.reg.startsWith(q)||f.model.startsWith(q)
    const capacity=128+16384+65536
    let data=null,building=false
    function key(s,size){
      if(s.length<size)return -1
      if(size===1)return s.charCodeAt(0)&127
      const prefix=s.charCodeAt(0)*128+s.charCodeAt(1)
      if(size===2)return 128+(prefix&16383)
      // A collision only adds candidates. Verify each complete string.
      return 16512+((prefix*257+s.charCodeAt(2))&65535)
    }
    function* compile(){
      // Published files have ascending segment IDs and integral counts.
      // Counting sort is then stable. Keep a total order for older files.
      const rows=new Array(lookup.size)
      let sorted=true,previous=-Infinity,max=0,i=0
      for(const f of lookup.values()){
        if(f.id<=previous||!Number.isInteger(f.n)||f.n<1||f.n>300000)sorted=false
        previous=f.id
        if(f.n>max)max=f.n
        if(++i%4096===0)yield
      }
      if(sorted){
        const start=new Uint32Array(max+1)
        for(const f of lookup.values()){start[f.n]++;if(++i%4096===0)yield}
        let pos=0
        for(let j=max;j>0;j--){const n=start[j];start[j]=pos;pos+=n}
        for(const f of lookup.values()){rows[start[f.n]++]=f;if(++i%4096===0)yield}
      }else{
        let j=0
        for(const f of lookup.values())rows[j++]=f
        rows.sort(rank)
      }
      const head=new Uint32Array(capacity),exact=new Uint32Array(capacity)
      const links=new Uint32Array(rows.length*12)
      for(let i=rows.length-1;i>=0;i--){
        const f=rows[i]
        for(let width=1;width<=3;width++){
          const a=key(f.call,width),b=key(f.hex,width),c=key(f.reg,width),d=key(f.model,width)
          let at=i*12+(width-1)*4
          if(a>=0){exact[a]|=1<<f.call.length;links[at]=head[a];head[a]=at+1}
          if(b>=0){
            exact[b]|=1<<f.hex.length
            if(b!==a){links[at+1]=head[b];head[b]=at+2}
          }
          if(c>=0&&c!==a&&c!==b){links[at+2]=head[c];head[c]=at+3}
          if(d>=0&&d!==a&&d!==b&&d!==c){links[at+3]=head[d];head[d]=at+4}
        }
        if(i%2048===0)yield
      }
      // Only a complete directory is observable, even if a tab changes.
      data={head,exact,links,rows}
    }
    function find(q){
      const order=(a,b)=>Number(b.call===q)-Number(a.call===q)||Number(b.hex===q)-Number(a.hex===q)||rank(a,b)
      if(!q.length||lookup.size<512||building){
        const rows=[]
        for(const f of lookup.values())if(matches(f,q))rows.push(f)
        return rows.sort(order).slice(0,40)
      }
      if(!data)for(const _ of compile()){}
      const {head,exact,links,rows}=data
      const h=key(q,Math.min(q.length,3)),out=[]
      // A later exact callsign or address can outrank the initial 40.
      // Length bits wrap modulo 32, which only causes extra checks.
      const possible=!!(exact[h]&(1<<q.length))
      for(let i=head[h];i;i=links[i-1]){
        const f=rows[Math.floor((i-1)/12)]
        if(out.length>=40&&f.call!==q&&f.hex!==q)continue
        if(matches(f,q))out.push(f)
        if(!possible&&out.length===40)break
      }
      return possible?out.sort(order).slice(0,40):out
    }
    find.prepare=async yieldIfBusy=>{
      if(data||building||lookup.size<512)return
      building=true
      try{
        for(const _ of compile())if(!await yieldIfBusy())return
      }finally{building=false}
    }
    return find
  }
  async function open(file){
    need(file.size>56&&file.size<20000000000)
    const tail=await bytes(file,file.size-44,44)
    need(decoder.decode(tail.slice(36))==="SKYTRK01"&&decoder.decode(await bytes(file,0,8))==="SKYTRK01")
    const size=view(tail).getUint32(32,true)
    const head=await bytes(file,file.size-44-size,size)
    need(!!crypto.subtle,"Use a current browser with file integrity checks.")
    const hash=new Uint8Array(await crypto.subtle.digest("SHA-256",head))
    need(hash.every((x,i)=>x===tail[i]),"Archive directory checksum failed.")
    const manifest=JSON.parse(decoder.decode(await inflate(head,128*1024*1024)))
    const {summary,blocks,flights}=manifest
    need(manifest.version===1&&manifest.slot_seconds===300&&manifest.point_bytes===30)
    need(summary?.flights===flights.length&&flights.length>0&&flights.length<800000)
    need(typeof summary.key==='string'&&summary.key.length<=80&&typeof summary.source?.provider==="string"&&
      typeof summary.source.release==="string"&&summary.t0>0&&summary.t1>=summary.t0&&summary.t1<4102444800)
    need(Array.isArray(summary.histogram)&&summary.histogram.length<=576&&summary.histogram.every(r=>r.length===3&&r.every(Number.isFinite)))
    const lookup=new Map(flights.map(item=>{const f=flight(item);return [f.id,f]}))
    need(lookup.size===flights.length)
    if(summary.source.frames!==undefined){
      const frames=summary.source.frames
      need(summary.source.kind==="snapshot"&&Array.isArray(frames)&&frames.length>0)
      for(const [i,frame] of frames.entries()){
        need(frame&&frame.length===2&&Number.isFinite(frame[0])&&frame[0]>=summary.t0&&frame[0]<=summary.t1&&(!i||frames[i-1][0]<frame[0]))
        need(Array.isArray(frame[1])&&frame[1].length<=50000)
        const ids=new Set()
        for(const item of frame[1]){
          need(Array.isArray(item)&&item.length===2&&lookup.has(item[0])&&!ids.has(item[0])&&
            Number.isFinite(item[1])&&item[1]<=frame[0]&&frame[0]-item[1]<=90.001)
          const f=lookup.get(item[0])
          need(f.t0<=item[1]&&item[1]<=f.t1)
          ids.add(item[0])
        }
      }
    }
    const slots=new Map()
    async function block(slot){
      if(slots.has(slot))return slots.get(slot)
      if(!Object.hasOwn(blocks,slot))return null
      const [offset,length]=blocks[slot]
      need(length%32===0)
      const data=view(await bytes(file,offset,length,6000000))
      if(slots.size>4)slots.delete(slots.keys().next().value)
      slots.set(slot,data)
      return data
    }
    const trackCache=new Map()
    async function track(id){
      if(trackCache.has(id))return trackCache.get(id)
      const f=lookup.get(id)
      need(f)
      const buf=await bytes(file,f.start,f.len,24000000),d=view(buf)
      const list=[]
      for(let i=0;i<buf.length;){
        const n=d.getUint32(i,true);i+=4
        need(n>0&&i+n<=buf.length&&list.length<=580)
        list.push(buf.subarray(i,i+n));i+=n
      }
      const all=[]
      for(let i=0;i<list.length;i+=24)all.push(...await Promise.all(list.slice(i,i+24).map(points)))
      const joined=all.flat()
      need(joined.length===f.n&&joined.every((p,i)=>!i||joined[i-1][0]<p[0]))
      const record={...f,points:joined}
      if(trackCache.size>=8)trackCache.delete(trackCache.keys().next().value)
      trackCache.set(id,record)
      return record
    }
    // Adjacent minute windows use many of the same five-minute slices.
    // Bound retained observations and entries even for untrusted indexes.
    const recentSlices=new Map()
    let cachedPoints=0
    async function readSlice(offset,len){
      const hit=recentSlices.get(offset)
      if(hit){
        need(hit.len===len)
        recentSlices.delete(offset);recentSlices.set(offset,hit)
        return hit.values
      }
      const values=await points(await bytes(file,offset,len,512000))
      const prior=recentSlices.get(offset)
      if(prior){need(prior.len===len);return prior.values}
      while(recentSlices.size>=4096||cachedPoints+values.length>240000){
        const oldest=recentSlices.keys().next().value
        cachedPoints-=recentSlices.get(oldest).values.length
        recentSlices.delete(oldest)
      }
      recentSlices.set(offset,{len,values})
      cachedPoints+=values.length
      return values
    }
    async function windowAt(at,box){
      const start=Math.floor(at/60)*60,end=start+60,a=start-(summary.source.frames?90:45),b=end+45
      let [west,south,east,north]=box.split(',').map(Number)
      const px=.27/Math.max(.01745,Math.cos(Math.max(Math.abs(north),Math.abs(south))*Math.PI/180))
      if((east-west+360)%360+2*px>=360||west===-180&&east===180){west=-180;east=180}
      else{west=SkyMap.wrap(west-px);east=SkyMap.wrap(east+px)}
      const ids=new Map()
      let capped=false
      for(let slot=Math.floor(a/300);slot<=Math.floor(b/300);slot++){
        const d=await block(slot)
        if(!d)continue
        for(let i=0;i<d.byteLength;i+=32){
          const minX=d.getInt32(i+16,true)/1e6,minY=d.getInt32(i+20,true)/1e6
          const maxX=d.getInt32(i+24,true)/1e6,maxY=d.getInt32(i+28,true)/1e6
          if(minY>north+.27||maxY<south-.27||(west<=east?(minX>east||maxX<west):(minX>east&&maxX<west)))continue
          const id=d.getUint32(i,true),f=lookup.get(id)
          need(f)
          if(f.t1<a||f.t0>b)continue
          if(!ids.has(id)){
            if(ids.size>=1100){capped=true;continue}
            ids.set(id,[])
          }
          const offset=Number(d.getBigUint64(i+4,true)),len=d.getUint32(i+12,true)
          need(offset>=f.start+4&&offset+len<=f.start+f.len)
          ids.get(id).push([offset,len])
        }
      }
      const selected=[...ids.keys()]
      const rows=[]
      async function readOne(id){
        const p=[]
        for(const [offset,len] of ids.get(id)){
          const values=await readSlice(offset,len)
          p.push(...values.filter(q=>q[0]>=a&&q[0]<=b))
        }
        if(p.length)rows.push({...lookup.get(id),points:p})
      }
      for(let i=0;i<selected.length;i+=24)await Promise.all(selected.slice(i,i+24).map(readOne))
      rows.sort((a,b)=>a.id-b.id)
      return {start,end,capped,flights:rows}
    }
    const find=createSearch(lookup)
    summary.key="disk-"+Array.from(hash.slice(0,12)).join("-")
    return {summary,track,windowAt,find}
  }
  // Keep only normalized points and the reports known at each provider time.
  function series(replies,key,airport,modes){
    need(replies.length>=2&&replies.length<=60)
    const batches=[...replies].sort((a,b)=>a.stats.utc-b.stats.utc)
    const aircraft=new Set(),directory=new Map(),frames=[],by_source={},bins=new Map()
    let t0=batches[0].stats.utc,t1=batches.at(-1).stats.utc,positions=0,breaks=0
    need(t1-t0<=86400,"Choose responses from a single 24-hour window.")
    for(const {stats,flights} of batches){
      const available=new Map()
      for(const flight of flights){
        const k=JSON.stringify([flight.hex,flight.call,flight.model,flight.reg,flight.name])
        if(!directory.has(k)){
          directory.set(k,{...flight,id:directory.size+1,observed:new Map()})
          aircraft.add(flight.hex)
        }
        const f=directory.get(k),point=flight.points[0],time=point[0]
        if(f.observed.has(time)){
          need(JSON.stringify(f.observed.get(time))===JSON.stringify(point),
            "Two reports disagree at the same position time. Check the saved responses.")
        }else{
          f.observed.set(time,point)
          const mode=modes[point[6]],bin=300*Math.floor(time/300)
          by_source[mode]=(by_source[mode]||0)+1
          if(!bins.has(bin))bins.set(bin,[0,new Set()])
          const bucket=bins.get(bin)
          bucket[0]++;bucket[1].add(f.id)
          t0=Math.min(t0,time);positions++
        }
        available.set(f.id,Math.max(time,available.get(f.id)||0))
      }
      const pairs=[...available].sort((a,b)=>a[0]-b[0])
      const prior=frames.at(-1)
      if(prior&&prior[0]===stats.utc){
        need(JSON.stringify(prior[1])===JSON.stringify(pairs),"Two provider replies disagree at the same time.")
      }else frames.push([stats.utc,pairs])
    }
    need(frames.length>=2,"Select at least two different response times.")
    const flights=Array.from(directory.values())
    need(flights.length>0,"None of these responses have eligible reports. Open one file to inspect it.")
    for(const f of flights){
      f.points=[...f.observed.values()].sort((a,b)=>a[0]-b[0])
      delete f.observed
      f.t0=f.points[0][0];f.t1=f.points.at(-1)[0];f.n=f.points.length
      for(let i=1;i<f.points.length;i++){
        const a=f.points[i-1],b=f.points[i],dt=b[0]-a[0]
        f.max_gap=Math.max(f.max_gap,dt)
        if(SkyMap.canJoin(a,b))f.covered+=dt
        else{f.gaps++;breaks++}
      }
    }
    const histogram=[...bins].sort((a,b)=>a[0]-b[0]).map(([bucket,[n,ids]])=>[bucket,n,ids.size])
    const source={kind:"snapshot",provider:"adsb.lol",release:airport+" · Saved responses",
      license:"ODbL 1.0",frames,responses:frames.length}
    const summary={source,t0,t1,positions,breaks,by_source,histogram,flights:flights.length,
      aircraft:aircraft.size,key}
    return {flights,summary}
  }
  async function unpack(text){
    if(typeof DecompressionStream==="undefined")throw Error("Use a current browser or the local Python server.")
    const binary=atob(text)
    const bytes=new Uint8Array(binary.length)
    for(let i=0;i<binary.length;i++)bytes[i]=binary.charCodeAt(i)
    return JSON.parse(decoder.decode(await inflate(bytes,128*1024*1024)))
  }
  return {open,series,unpack,createSearch}
})()
