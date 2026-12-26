/* Cross-block consistency of spectral constellations. Doppler divides every
   observed tone by the same ratio at a given time. No pitch-class labels,
   templates, true frequencies or recording metadata enter these features. */
const SkyTransport=(()=>{
  "use strict"
  const M=SkyMatch,N=896
  function peaks(row){
    const candidates=[]
    for(let k=55;k<=1300;k++){
      const power=row[k]
      if(power<12||row[k-1]>=power||power<row[k+1])continue
      const contrast=power-.5*(row[k-9]+row[k+9])
      if(contrast<8)continue
      candidates.push({k,v:Math.min(36,power)*Math.min(1,contrast/18)})
    }
    const kept=[]
    for(const {k,v} of candidates.sort((a,b)=>b.v-a.v||a.k-b.k)){
      const u=100*Math.log(k)
      if(kept.some(p=>Math.abs(p.u-u)<2||Math.abs(p.k-k)<5))continue
      kept.push({u,v,k})
      if(kept.length===8)break
    }
    return kept
  }
  function outside({left,right,end}){
    const a=M.powers(left),b=M.powers(right)
    M.whiten(a.concat(b))
    return [{start:0,rows:a.map(peaks)},{start:4*end+1,rows:b.map(peaks)}]
  }
  function inside(samples,start){
    return {start:4*start,rows:M.whiten(M.powers(samples)).map(peaks)}
  }
  function spectrum(block,ratios,offset=0,count=8){
    const bins=new Float64Array(N),rows=block.rows
    const j0=offset+block.start
    let used=0
    for(let i=0;i<rows.length;i++){
      const scale=ratios[j0+i]
      if(!(scale>.5&&scale<1.55))continue
      used++
      const shift=100*Math.log(scale),r=rows[i],len=Math.min(r.length,count)
      if(!len)continue
      // Separated peaks cannot touch the same interpolated bin.
      let norm=0
      for(let j=0;j<len;j++){
        const p=r[j],u=p.u-shift,z=u-Math.floor(u)
        norm+=p.v*p.v*((1-z)**2+z*z)
      }
      const factor=1/(rows.length*Math.sqrt(norm))
      for(let j=0;j<len;j++){
        const p=r[j],u=p.u-shift,k=Math.floor(u),z=u-k
        bins[k]+=p.v*(1-z)*factor
        bins[k+1]+=p.v*z*factor
      }
    }
    return used>=.8*rows.length?bins:null
  }
  function dot(a,b){
    let v=0
    for(let i=0;i<N;i++)v+=a[i]*b[i]
    return v
  }
  // Choose a shift before seeing the held audio. Coverage is a property of
  // the track alone. A missing prediction is never replaced by a later fit.
  function lock(blocks,ratios,offsets,middle,count=8){
    let chosen=null
    for(const offset of offsets){
      let support=0
      for(let j=0;j<middle.length;j++){
        const q=ratios[offset+middle.start+j]
        if(q>.5&&q<1.55)support++
      }
      if(support<.8*middle.length)continue
      const a=spectrum(blocks[0],ratios,offset,count)
      if(!a)continue
      const b=spectrum(blocks[1],ratios,offset,count)
      if(!b)continue
      const pair=dot(a,b)
      if(!chosen||pair>chosen.pair)chosen={a,b,pair,offset,count}
    }
    return chosen
  }
  function reveal(model,hidden,ratios){
    if(!model)return null
    const {a,b,pair,offset,count}=model
    const m=spectrum(hidden,ratios,offset,count)
    if(!m)return null
    const cross=(dot(a,m)+dot(b,m))/2
    return {pair,cross,pooled:(pair+2*cross)/3}
  }
  return {peaks,outside,inside,spectrum,lock,reveal}
})()
