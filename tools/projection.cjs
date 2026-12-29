// Untrusted numerical proposer. Only the 24 simulated scenes enter.
// A separate checker reconstructs the partitions and verifies each claim.
"use strict"
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path")
const {once}=require("node:events")
const {C,simulate}=require("./continuous.cjs")
const read=p=>fs.readFileSync(path.resolve(__dirname,"..",p))
const pairs=JSON.parse(read("results/pairing.json")).rows
const cases=JSON.parse(read("results/continuous.json")).rows
const lattice=2**24,scale=2**30
const guard=1.2e-7,bound=131072,maxNodes=1000000
const sq=x=>x*x
const rounded=x=>Math.round(x*lattice)/lattice
const speeds=[333,340,347]

function prepare(pass){
  const measured=pass.points.map(p=>p.hz),physical=C.session(pass)
  const paths=pass.tracks.map((track,j)=>{
    const [t,x,y,h]=track[0],[end,e,n]=track.at(-1),vx=(e-x)/(end-t),vy=(n-y)/(end-t)
    const nominal=[x-t*vx,y-t*vy,h,vx,vy].map(x=>Math.round(x*scale))
    const [a,b,z,u,v]=nominal.map(x=>x/scale)
    const s=u*u+v*v
    const times=pass.points.map(p=>s*(p.i/4+.375)/128)
    return speeds.map(c=>({nominal,a,b,z,u,v,s,c,k:c*c/(c*c-s),h:s*sq(z/128),
      t:times,f:measured,physical,segments:physical.tracks[j],j}))
  })
  return paths.flat()
}

// Positive integer encodes an impossible frequency contrast (i,j).
// Equal indices mean this frame cannot pass the strict factor screen.
function cut(p,ratio,l,h,a,b){
  const {s,c,k,f,t}=p
  const lo=(c*c-s)*(p.h+a*a),hi=(c*c-s)*(p.h+b*b)
  let high=Infinity,low=0,i=0,j=0
  for(let m=0;m<f.length;m++){
    const x=l+t[m],y=h+t[m]
    const r=k*(1-x*Math.sqrt(s/(c*c*x*x+(x<0?lo:hi))))+guard
    const q=k*(1-y*Math.sqrt(s/(c*c*y*y+(y>0?lo:hi))))-guard
    if(r<100/193||q>1.55)return 1+m*513
    const one=f[m]/r,two=f[m]/q
    if(one>low){low=one;i=m}
    if(two<high){high=two;j=m}
    if(low>ratio*high)return 1+i*512+j
  }
  return 0
}
function projected(p,ratio,box){
  const [x,y,b,h,k,w]=box
  const z=(p.u*(p.a-x)+p.v*(p.b-y)+p.s*b)/128,q=Math.abs(p.u*(p.b-y)-p.v*(p.a-x))/128
  const r=(h*Math.abs(p.u)+k*Math.abs(p.v)+p.s*w)/128
  const d=(k*Math.abs(p.u)+h*Math.abs(p.v))/128
  return cut(p,ratio,z-r,z+r,Math.max(0,q-d),q+d)
}
function children(next,b,k){
  const a=b.slice(),v=b.slice(),d=b.length/2
  a[d+k]=v[d+k]=b[d+k]/2
  a[k]-=a[d+k];v[k]+=a[d+k]
  next.push(a,v)
}
function plane(p,ratio,allowance){
  if(allowance<=0)return {}
  let active=[[0,bound/2,bound,bound/2]]
  const tree=[]
  for(let j=0;j<60&&active.length;j++){
    const next=[]
    for(const b of active){
      if(tree.length>=allowance)return {}
      const [x,y,h,d]=b
      const q=cut(p,ratio,x-h,x+h,y-d,y+d)
      if(q)tree.push(q)
      else{
        if(!cut(p,ratio,x,x,y,y))return {trial:[x,y]}
        if(tree.length>=80000||next.length>=24000)return {}
        const k=h>=d?0:1
        tree.push(-1-k);children(next,b,k)
      }
    }
    active=next
  }
  return active.length?{}:{tree}
}

function witness(model,ratio,budget,x,y,b){
  const point={x:rounded(x),y:rounded(y),t:rounded(b)}
  const {x:u,y:v,t}=point
  if(Math.abs(u)>10000||Math.abs(v)>10000||Math.abs(t)>30)return
  const hypotheses=[]
  for(const pass of model){
    const k=pass.findIndex(p=>!projected(p,ratio,[u,v,t,0,0,0])&&C.fits(p.physical,p.segments,p.c,point,budget))
    if(k<0)return
    hypotheses.push(k)
  }
  return {point:[u,v,t].map(x=>x*lattice),hypotheses}
}
function far(a,b){
  const [x,y,t]=a.point,[u,v,s]=b.point
  return Math.hypot(x-u,y-v)>500.001*lattice||Math.abs(t-s)>4.00001*lattice
}
function contrast(model,ratio,budget,hint,p){
  const found=[]
  for(const sign of [-1,1])for(let t=-30;t<=30;t+=.5){
    const [r,q]=hint
    const x=p.a+p.u*t-128*(p.u*r-sign*p.v*q)/p.s
    const y=p.b+p.v*t-128*(p.v*r+sign*p.u*q)/p.s
    const m=witness(model,ratio,budget,x,y,t)
    if(!m)continue
    const other=found.find(v=>far(v,m))
    if(other)return [other,m]
    found.push(m)
  }
}
const world=[0,0,0,10000,10000,30]
function wholly(box,centre){
  if(!centre)return false
  const [x,y,t,h,k,w]=box
  return sq(Math.abs(x-centre[0])+h)+sq(Math.abs(y-centre[1])+k)<sq(249.99999)&&
        Math.abs(t-centre[2])+w<1.99999999
}

function solve(model,planes,budget,ratio,initial,points){
  const remaining=model.map((v,i)=>v.filter((p,j)=>!planes[i][j]))
  let active=[world],total=planes.flat().reduce((n,t)=>n+(t?.length||0),0),deep=0
  const tree=[],examples=[...points]
  const centre=initial?.map(rounded)
  const debug=()=>({total,deep,examples:examples.length,active:active.length})
  for(let depth=0;depth<=87&&active.length;depth++){
    const next=[]
    for(const box of active){
      deep=depth
      if(++total>maxNodes)return {state:"open",info:debug()}
      if(examples.length&&wholly(box,centre)){tree.push(0);continue}
      let rejected=false
      for(const [j,pass] of remaining.entries()){
        const pairs=[]
        for(const p of pass){
          const q=projected(p,ratio,box)
          if(!q)break
          pairs.push(q)
        }
        if(pairs.length===pass.length){
          tree.push(j+1,...pairs);rejected=true;break
        }
      }
      if(rejected)continue
      if(depth>=15&&depth%3===0){
        const point=witness(model,ratio,budget,...box.slice(0,3))
        if(point){
          const other=examples.find(p=>far(p,point))
          if(other)return {state:"apart",examples:[other,point]}
          if(!examples.length||!wholly([box[0],box[1],box[2],0,0,0],centre)){
            examples.push(point)
            if(!centre||examples.length>=1500)return {state:"open",examples,info:debug()}
          }
        }
      }
      const k=depth%3
      if((box[k+3]*lattice)%2!==0||box[k+3]*lattice<2)return {state:"open",examples,info:debug()}
      tree.push(-k-1);children(next,box,k)
    }
    active=next
    if(active.length>100000)return {state:"open",examples,info:debug()}
  }
  if(active.length)return {state:"open",examples,info:debug()}
  if(examples.length){
    assert(centre)
    return {state:"bounded",tree,centre:centre.map(x=>x*lattice),examples:[examples[0]]}
  }
  return {state:"empty",tree}
}

async function propose(record,passes){
  const {budget}=record,ratio=(10000+budget)/(10000-budget)+1e-10
  if(record.key==="late")return {state:"empty",before:1}
  const model=passes.map(prepare),planes=[]
  const lines=model.map(v=>v.filter((p,i)=>i%3===0).map(p=>p.nominal))
  const result=q=>({lines,planes,...q})
  // The earlier numerical calculation can propose a point or centre.
  // Its conclusions are never premises in the independent checker.
  let originalPoints,originalBoxes
  if(record.witnesses){
    const original=await C.run({type:"continuous",budget,passes},undefined,(a,b)=>{originalBoxes=a;originalPoints=b})
    for(const k of ["state","seen","witnesses","retained","depth"])assert.equal(original[k],record[k])
    if(record.state==="apart"){
      const points=[]
      for(const a of originalPoints){
        const b=witness(model,ratio,budget,a.x,a.y,a.t)
        if(!b)continue
        const rival=points.find(p=>far(p,b))
        if(rival)return {lines,planes:[],state:"apart",examples:[rival,b]}
        points.push(b)
      }
      return {state:"open",cause:"missing pair"}
    }
  }
  let available=maxNodes-1
  for(const pass of model){
    const j=planes.length
    const trees=[]
    for(const p of pass){
      const {tree,trial}=plane(p,ratio,available)
      if(tree)available-=tree.length
      if(model.length===1&&trial){
        const pair=contrast(model,ratio,budget,trial,p)
        if(pair)return {lines,planes:[],state:"apart",examples:pair}
      }
      trees.push(tree||null)
    }
    planes.push(trees)
    if(trees.every(Boolean))return result({state:"empty",tree:[j+1]})
  }
  let points=[],initial
  if(record.witnesses){
    const boxes=originalBoxes,witnesses=originalPoints
    const outer=C.radius(boxes,true)
    const clock=(Math.min(...boxes.map(b=>b.t))+Math.max(...boxes.map(b=>b.t)))/2
    for(const a of witnesses){
      const v=witness(model,ratio,budget,a.x,a.y,a.t)
      if(v)points.push(v)
    }
    assert(points.length)
    initial=[outer.x,outer.y,clock]
  }
  const r=solve(model,planes,budget,ratio,initial,points)
  if(r.state==="open")return {state:"open",cause:"partition limit"}
  return r.state==="apart"?{lines,planes:[],state:r.state,examples:r.examples}:result(r)
}

async function generate(seed,inputsOnly=false){
  const source=pairs.find(q=>q.seed===seed)
  assert(source)
  const {arms}=simulate(seed,source.donor),group=[]
  for(const r of cases.filter(x=>x.seed===seed)){
    const {key,budget}=r,passes=arms[key]
    const proof=inputsOnly?undefined:await propose(r,passes)
    group.push({seed,key,budget,passes,proof})
  }
  assert.equal(group.length,20)
  return group
}

async function main(){
  const mode=process.argv[2]
  assert(process.argv.length<=3&&[undefined,"--inputs"].includes(mode))
  for(const {seed} of pairs){
    const group=await generate(seed,mode==="--inputs")
    for(const item of group){
      if(!process.stdout.write(JSON.stringify(item)+"\n"))await once(process.stdout,"drain")
    }
  }
}
module.exports={prepare,plane,projected,cut,witness,propose,solve,generate}
if(require.main===module)main().catch(e=>{console.error(e);process.exitCode=1})
