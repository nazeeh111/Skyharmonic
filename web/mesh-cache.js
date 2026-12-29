/* Sparse, public simulations only. The builder binds every table to
   the numerical sources. No operator data is ever passed to this code. */
const SkyMeshCache=(()=>{
  "use strict"
  const samples=/* synthetic enclosures */{}
  function unpack(text,n){
    const raw=atob(text),a=new Uint16Array(n).fill(65535)
    let last=-1,word=0,shift=0
    for(let i=0;i<raw.length;i++){
      const b=raw.charCodeAt(i)
      word|=(b&127)<<shift
      if(b&128){
        shift+=7
        if(shift>28)throw Error("Invalid teaching sample.")
        continue
      }
      const v=word&511,x=last+1+(word>>>9)
      if(v>500||x>=n)throw Error("Invalid teaching sample.")
      a[x]=v;last=x;word=0;shift=0
    }
    if(shift!==0)throw Error("Incomplete teaching sample.")
    return a
  }
  function read(key){
    if(!Object.hasOwn(samples,key))return null
    const [lo,hi]=samples[key]
    return {outer:unpack(lo,249856),samples:unpack(hi,2248704)}
  }
  return {read,unpack}
})()
