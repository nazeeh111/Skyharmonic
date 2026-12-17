/* Local equirectangular view with a standard parallel at the center latitude.
   All layers draw from local data. The browser never requests map tiles. */
const SkyMap = (() => {
  const minute = t => new Date(t*1000).toISOString().slice(11,16)
  const wrap = x => ((x+180)%360+360)%360-180
  const clamp=(v,lo,hi)=>Math.min(hi,Math.max(lo,v))
  const cos=y=>Math.cos(y*Math.PI/180)
  const ink="#eceff3", accent="#75e3ce", secondary="#c4ced5", dim="#9ba8b3", surface="#121417"
  function canJoin(a,b){
    const dt=b[0]-a[0]
    return dt>0 && dt<=45 && a[8]===b[8] && 111200*Math.hypot(wrap(b[2]-a[2])*cos((a[1]+b[1])/2),b[1]-a[1])<=450*dt+250
  }
  function lower(points,t){
    let l=0,r=points.length
    while(l<r){const i=(l+r)>>1;if(points[i][0]<t)l=i+1;else r=i}
    return l
  }
  function breakAt(points,t){
    const i=lower(points,t),a=points[i-1],b=points[i]
    if(!a||!b||b[0]===t||canJoin(a,b))return null
    const reason=b[0]-a[0]>45?"More than 45 seconds apart":a[8]!==b[8]?"Ground status changed":"Position jump"
    return {a,b,reason}
  }
  function nextBreak(points,t){
    if(!points?.length)return null
    let first=null
    for(let i=1;i<points.length;i++){
      const a=points[i-1],b=points[i]
      if(canJoin(a,b))continue
      if(a[0]>=t)return [a,b]
      if(!first)first=[a,b]
    }
    return first
  }
  function position(points,t){
    if(!points?.length)return null
    const i=lower(points,t),b=points[i],a=points[i-1]
    if(b && Math.abs(b[0]-t)<1e-5)return {p:b,prior:b,next:b,exact:true}
    if(!a||!b||!canJoin(a,b))return null
    const w=(t-a[0])/(b[0]-a[0])
    const blend=(i,angle=false)=>a[i]==null||b[i]==null?null:angle?(a[i]+w*wrap(b[i]-a[i])+360)%360:a[i]+w*(b[i]-a[i])
    return {p:[t,blend(1),wrap(a[2]+w*wrap(b[2]-a[2])),blend(3),blend(4),blend(5,true),
        a[6]===b[6]?a[6]:-1,blend(7),a[8]],prior:a,next:b,exact:false}
  }
  function atCursor(f,t,live,frame=null){
    if(live)return {p:f.points.at(-1),exact:true}
    if(!frame)return position(f.points,t)
    if(!frame.has(f.id))return null
    const reported=frame.get(f.id),p=f.points[lower(f.points,reported)]
    return p&&p[0]===reported?{p,exact:true,reportAge:t-reported}:null
  }
  function fit(el){
    const d=clamp(window.devicePixelRatio||1,1,2)
    const {width,height}=el.getBoundingClientRect()
    const w=Math.round(width),h=Math.round(height)
    if(!w||!h)return null
    if(el.width!==w*d||el.height!==h*d){el.width=Math.round(w*d);el.height=Math.round(h*d)}
    const c=el.getContext("2d")
    c.setTransform(d,0,0,d,0,0)
    c.clearRect(0,0,w,h)
    return [c,w,h,d]
  }
  function stroke(c,pts,color,width=1){
    c.beginPath()
    pts.forEach(([x,y],i)=>i?c.lineTo(x,y):c.moveTo(x,y))
    c.strokeStyle=color;c.lineWidth=width;c.stroke()
  }
  function label(c,text,x,y,col=dim,size=12,align="center",weight=400){
    c.font=weight+' '+size+'px "Public Sans",sans-serif'
    c.fillStyle=col;c.textAlign=align;c.textBaseline="middle";c.fillText(text,x,y)
  }
  function symbol(c,x,y,heading,size,color,observed){
    c.save();c.translate(x,y);c.rotate((heading||0)*Math.PI/180);c.scale(size/20,size/20)
    c.beginPath()
    if(heading==null){c.arc(0,0,5,0,Math.PI*2)}
    else{
      c.moveTo(0,-11);c.quadraticCurveTo(1.8,-10,1.65,-6);c.lineTo(1.65,-3.7)
      for(const p of [[9,1],[9,3],[1.5,1],[1,6.6],[4,8.5],[4,10],[0,9],[-4,10],[-4,8.5],[-1,6.6],[-1.5,1],[-9,3],[-9,1],[-1.65,-3.7],[-1.65,-6]])c.lineTo(...p)
      c.quadraticCurveTo(-1.8,-10,0,-11)
    }
    c.closePath();c.lineJoin="round";c.lineWidth=3;c.strokeStyle="#10171d";c.stroke()
    c.fillStyle=observed?color:"#17262a";c.fill()
    c.lineWidth=observed?.75:1.4;c.strokeStyle=color;c.stroke();c.restore()
  }
  class MapView{
    constructor(el,atlas,airports,handlers){
      this.el=el;this.atlas=atlas;this.airports=airports;this.handlers=handlers
      this.layers=document.createElement('canvas');this.cacheKey='';this.items=[]
      this.go(-74,40.75,12);this.bind()
    }
    go(x,y,width){
      this.x=wrap(x);this.y=clamp(y,-89.9,89.9);this.width=clamp(width,.6,360)
      this.cacheKey=''
    }
    fix(w,h){
      this.w=w;this.h=h
      this.sx=w/this.width;this.sy=this.sx/Math.max(.18,cos(this.y))
      if(this.width>240)this.sy=Math.min(this.sy,h/180)
    }
    box(){
      const half=this.h/(2*this.sy)
      return [this.width>=360?-180:wrap(this.x-this.width/2),Math.max(-90,this.y-half),
              this.width>=360?180:wrap(this.x+this.width/2),Math.min(90,this.y+half)]
    }
    project(lon,lat){return [this.w/2+wrap(lon-this.x)*this.sx,this.h/2+(this.y-lat)*this.sy]}
    visible([x,y],pad=0){return x>=-pad&&x<=this.w+pad&&y>=-pad&&y<=this.h+pad}
    shift(px,py,finish=true){
      this.go(this.x-px/this.sx,this.y+py/this.sy,this.width);this.handlers.move(finish)
    }
    zoom(factor,px=this.w/2,py=this.h/2){
      const x=this.x+(px-this.w/2)/this.sx,y=this.y-(py-this.h/2)/this.sy
      this.width=clamp(this.width*factor,.6,360);this.fix(this.w,this.h)
      this.go(x-(px-this.w/2)/this.sx,y+(py-this.h/2)/this.sy,this.width)
      this.handlers.move(true)
    }
    bind(){
      const el=this.el,touches=new Map()
      let dragged=false,span=0
      const local=e=>{const r=el.getBoundingClientRect();return [e.clientX-r.left,e.clientY-r.top]}
      const dist=()=>{const [a,b]=[...touches.values()];return Math.hypot(a[0]-b[0],a[1]-b[1])}
      el.addEventListener('pointerdown',e=>{
        if(e.button!==0)return
        el.setPointerCapture(e.pointerId)
        touches.set(e.pointerId,local(e));dragged=touches.size>1
        if(dragged)span=dist()
      })
      el.addEventListener('pointermove',e=>{
        const [x,y]=local(e)
        if(!touches.has(e.pointerId)){
          const item=this.hit(x,y)
          el.style.cursor=item?"pointer":"grab";this.handlers.hover(item,x,y);return
        }
        const [a,b]=touches.get(e.pointerId)
        if(!dragged&&Math.hypot(x-a,y-b)<4)return
        dragged=true;touches.set(e.pointerId,[x,y]);this.handlers.hover(null)
        if(touches.size===1)this.shift(x-a,y-b,false)
        else{const n=dist();if(n>5&&span>5)this.zoom(span/n);span=n}
      })
      const release=e=>{
        if(!touches.has(e.pointerId))return
        touches.delete(e.pointerId)
        if(!dragged&&e.type==='pointerup'){
          const hit=this.hit(...local(e));if(hit)this.handlers.pick(hit)
        }else if(!touches.size)this.handlers.move(true)
      }
      el.addEventListener('pointerup',release);el.addEventListener('pointercancel',release)
      el.addEventListener('pointerleave',()=>this.handlers.hover(null))
      el.addEventListener('wheel',e=>{e.preventDefault();this.zoom(Math.exp(clamp(e.deltaY,-120,120)*.003),...local(e))},{passive:false})
      el.addEventListener('keydown',e=>{
        const pan={ArrowLeft:[80,0],ArrowRight:[-80,0],ArrowUp:[0,80],ArrowDown:[0,-80]}[e.key]
        if(pan){e.preventDefault();this.shift(...pan)}
        if(e.key==="+"||e.key==="=")this.zoom(.65)
        if(e.key==="-")this.zoom(1.55)
      })
    }
    hit(x,y){
      let closest=null,best=17
      for(const item of this.items){
        const d=Math.hypot(item.x-x,item.y-y)
        if(d<best){closest=item.f;best=d}
      }
      return closest
    }
    background(w,h,d){
      const layer=this.layers
      layer.width=Math.round(w*d);layer.height=Math.round(h*d)
      const c=layer.getContext('2d')
      c.setTransform(d,0,0,d,0,0)
      c.fillStyle="#101920";c.fillRect(0,0,w,h)
      const [west,south,east,north]=this.box()
      const paint=(shapes,fill,border)=>{
        for(const [bounds,...rings] of shapes){
          const [l,b,r,t]=bounds
          if(b>north||t<south || (west<=east?(r<west||l>east):(l>east&&r<west)))continue
          if((r-l)*this.sx<.55&&(t-b)*this.sy<.55)continue
          for(const offset of [-360,0,360]){
            if(l+offset>this.x+this.width/2||r+offset<this.x-this.width/2)continue
            c.beginPath()
            for(const ring of rings){
              let lastX,lastY
              for(const [lon,lat] of ring){
                const x=w/2+(lon+offset-this.x)*this.sx,y=h/2+(this.y-lat)*this.sy
                if(lastX===undefined)c.moveTo(x,y)
                else if(Math.abs(lastX-x)+Math.abs(lastY-y)>.4)c.lineTo(x,y)
                else continue
                lastX=x;lastY=y
              }
              if(fill)c.closePath()
            }
            if(fill){c.fillStyle=fill;c.fill('evenodd')}
            c.strokeStyle=border;c.lineWidth=.8;c.stroke()
          }
        }
      }
      paint(this.atlas.land,"#222b31","#52616a")
      if(this.width<40)paint(this.atlas.urban,"#2d383e","#344047")
      if(this.width<95)paint(this.atlas.states,null,"#4a555d")
      if(this.width<55)paint(this.atlas.rivers,null,"#324953")
      paint(this.atlas.lakes,"#101920","#37444d")
      const nice=degrees=>[.05,.1,.25,.5,1,2,5,10,15,30,60].find(x=>x>=degrees)||60
      const dx=nice(85/this.sx),dy=nice(80/this.sy)
      for(let x=Math.ceil((this.x-this.width/2)/dx)*dx;x<=this.x+this.width/2;x+=dx){
        const px=w/2+(x-this.x)*this.sx
        stroke(c,[[px,0],[px,h]],"#8099aa20",.8)
      }
      for(let y=Math.ceil(south/dy)*dy;y<=north;y+=dy){
        const py=h/2+(this.y-y)*this.sy
        stroke(c,[[0,py],[w,py]],"#8099aa20",.8)
      }
      const placed=[]
      const claim=(x,y,width,height)=>{
        if(x+width/2>w-6||x-width/2<6||y>h-32||y<12)return false
        if(placed.some(([u,v,b,d])=>Math.abs(u-x)<(width+b)*.5+8&&Math.abs(v-y)<(height+d)*.5+6))return false
        placed.push([x,y,width,height]);return true
      }
      function cityLabel(text,x,y,sz,bright){
        c.font='500 '+sz+'px "Public Sans",sans-serif'
        c.lineWidth=3;c.lineJoin='round';c.strokeStyle='#1b242bd9';c.textAlign='center';c.textBaseline='middle'
        c.strokeText(text,x,y)
        label(c,text,x,y,bright?"#bdc9d1":"#9dabb5",sz,'center',500)
      }
      for(const [name,,lon,lat,pop] of this.atlas.cities){
        if(pop<Math.max(1000000,6000*this.width**1.14))continue
        const [x,y]=this.project(lon,lat)
        if(!this.visible([x,y]))continue
        if(claim(x,y,name.length*8,20))cityLabel(name,x,y,14,true)
      }
      if(this.width<40){
        for(const [iata,,,,,lon,lat,large] of this.airports){
          if(!large&&this.width>4)break
          const [x,y]=this.project(lon,lat)
          if(!this.visible([x,y])||!claim(x+16,y,39,13))continue
          c.strokeStyle='#94a6ad';c.lineWidth=1;c.beginPath();c.arc(x,y,3,0,Math.PI*2);c.stroke()
          label(c,iata,x+7,y+1,"#a8b8c1",11,"left",500)
        }
      }
      for(const [name,,lon,lat,pop] of this.atlas.cities){
        const [x,y]=this.project(lon,lat)
        if(pop<Math.max(25000,2000*this.width**1.4)||!this.visible([x,y]))continue
        const sz=pop>3000000?14:12
        if(claim(x,y,name.length*sz*.6,sz+4))cityLabel(name,x,y,sz,false)
      }
      const kmPerPx=111.2*cos(this.y)/this.sx
      const km=[.01,.02,.05,.1,.2,.5,1,2,5,10,20,50,100,200,500,1000,2000,5000].filter(x=>x<kmPerPx*85).pop()||.01
      this.handlers.scale(km,Math.round(km/kmPerPx))
    }
    draw(flights,t,focus,live=false,frame=null){
      const setup=fit(this.el)
      if(!setup)return []
      const [c,w,h,d]=setup
      this.fix(w,h)
      const key=[w,h,d,this.x,this.y,this.width].join()
      if(this.cacheKey!==key){this.background(w,h,d);this.cacheKey=key}
      c.drawImage(this.layers,0,0,w,h)
      const arr=[]
      for(const f of flights){
        const match=atCursor(f,t,live,frame)
        if(!match)continue
        const [x,y]=this.project(match.p[2],match.p[1])
        if(!this.visible([x,y]))continue
        arr.push({x,y,f,match,center:Math.hypot(x-w/2,y-h/2)})
      }
      arr.sort((a,b)=>a.center-b.center)
      this.items=arr
      const selected=arr.find(i=>i.f.id===focus?.id)
      if(focus){
        const path=focus.points
        const paint=(future)=>{
          c.beginPath()
          let pen=false
          for(let i=1;i<path.length;i++){
            const a=path[i-1],b=path[i]
            if((a[0]>=t)!==future || !canJoin(a,b)){pen=false;continue}
            const u=this.project(a[2],a[1]),v=this.project(b[2],b[1])
            if(Math.abs(u[0]-v[0])>w/2){pen=false;continue}
            if(!pen)c.moveTo(...u)
            c.lineTo(...v);pen=true
          }
          c.lineWidth=future?1.4:2;c.setLineDash(future?[5,5]:[])
          c.strokeStyle=future?"#75e3ce9c":accent;c.stroke();c.setLineDash([])
        }
        if(!live)paint(true)
        paint(false)
        let last=null
        for(const p of path){
          if(p[0]>t)break
          const xy=this.project(p[2],p[1])
          if(!this.visible(xy)||last&&Math.hypot(xy[0]-last[0],xy[1]-last[1])<32)continue
          c.beginPath();c.arc(...xy,2.8,0,Math.PI*2);c.fillStyle=accent;c.fill()
          c.strokeStyle="#142326";c.lineWidth=1;c.stroke();last=xy
        }
      }
      const size=arr.length>500?8:arr.length>155?12:17
      for(const i of arr){
        if(i===selected)continue
        const {x,y,f,match}=i,p=match.p
        c.globalAlpha=p[8]?.6:.87
        if(!live&&size>10&&!p[8]&&p[5]!=null){
          const before=position(f.points,t-30)
          if(before){
            const tail=this.project(before.p[2],before.p[1])
            if(Math.abs(tail[0]-x)<w/2)stroke(c,[tail,[x,y]],"#91a9b965",1)
          }
        }
        symbol(c,x,y,p[5],p[8]?size*.7:size,p[8]?dim:secondary,match.exact)
        c.globalAlpha=1
      }
      if(selected){
        const {x,y,f,match}=selected
        c.strokeStyle="#75e3ce80";c.lineWidth=1;c.beginPath();c.arc(x,y,19,0,Math.PI*2);c.stroke()
        symbol(c,x,y,match.p[5],25,accent,match.exact)
        const text=f.call
        c.font='500 13px "Public Sans",sans-serif'
        const lw=Math.min(128,c.measureText(text).width+24)
        const left=x+lw+30>w?x-lw-24:x+24,top=clamp(y-42,8,h-45)
        stroke(c,[[x+(left<x?-15:15),y-11],[left+(left<x?lw:0),top+15]],accent,1)
        c.beginPath();c.roundRect(left,top,lw,28,5);c.fillStyle="#112626";c.fill()
        c.lineWidth=1;c.strokeStyle="#75e3ce88";c.stroke()
        label(c,text,left+lw/2,top+14,accent,13,'center',500)
      }
      return arr
    }
  }
  function density(el,hist,t,start,end){
    const cf=fit(el);if(!cf)return
    const [c,w,h]=cf
    const peak=Math.max(1,...hist.map(x=>x[1])),duration=Math.max(1,end-start)
    const bw=Math.max(1,w*300/duration)
    for(const [ts,count] of hist){
      const x=(ts-start)/duration*w
      if(x>w||x+bw<0)continue
      const hh=Math.max(1,(h-5)*count/peak)
      c.fillStyle=ts<=t?"#558b86":"#3e4851"
      c.fillRect(x,h-hh,Math.max(1,bw-1),hh)
    }
    const needle=(t-start)/duration*w
    stroke(c,[[needle,0],[needle,h]],accent,1.5)
  }
  function trackIntervals(el,track,t){
    const cf=fit(el);if(!cf)return
    const [c,w,h]=cf,p=track.points
    const at=x=>w*(x-track.t0)/Math.max(.001,track.t1-track.t0)
    const split=at(t)
    c.fillStyle="#3e4851";c.fillRect(0,5,w,h-5)
    c.fillStyle="#558b86";c.fillRect(0,5,split,h-5)
    for(let i=1;i<p.length;i++){
      const a=p[i-1],b=p[i]
      const x=at(a[0]),dx=Math.max(1,at(b[0])-x)
      if(canJoin(a,b)){
        if(dx>=5){c.fillStyle="#12141788";c.fillRect(x,5,1,h-5)}
        continue
      }
      c.fillStyle=surface;c.fillRect(x,5,dx,h-5)
      c.fillStyle="#ebbe69";c.fillRect(x,h-4,dx,4)
    }
    stroke(c,[[split,0],[split,h]],accent,1.5)
  }
  function profile(el,track,t){
    const cf=fit(el);if(!cf)return
    const [c,w,h]=cf
    const points=track.points
    const height=p=>p[8]?0:p[3]
    const max=Math.max(5000,Math.ceil(points.reduce((m,p)=>Math.max(m,height(p)||0),0)/5000)*5000)
    const x=ts=>31+(w-35)*(ts-track.t0)/Math.max(1,track.t1-track.t0)
    const y=v=>10+(h-34)*(1-v/max)
    for(let i=0;i<3;i++){
      const v=max*i/2
      stroke(c,[[31,y(v)],[w-4,y(v)]],"#31363d")
      label(c,v?v/1000+"k":"0",27,y(v),dim,11,'right')
    }
    for(let i=0;i<3;i++){
      const ts=track.t0+(track.t1-track.t0)*i/2
      label(c,minute(ts),x(ts),h-7,dim,11,['left','center','right'][i])
    }
    c.beginPath()
    for(let i=1;i<points.length;i++){
      const a=points[i-1],b=points[i]
      if(!canJoin(a,b)){
        c.fillStyle="#ebbe6918"
        c.fillRect(x(a[0]),7,Math.max(1,x(b[0])-x(a[0])),h-30)
        c.fillStyle="#ebbe69"
        c.fillRect(x(a[0]),h-25,Math.max(1,x(b[0])-x(a[0])),2)
        continue
      }
      if(height(a)==null||height(b)==null)continue
      c.moveTo(x(a[0]),y(height(a)));c.lineTo(x(b[0]),y(height(b)))
    }
    c.strokeStyle=accent;c.lineWidth=1.5;c.stroke()
    if(t>=track.t0&&t<=track.t1){
      stroke(c,[[x(t),4],[x(t),h-21]],ink)
      const pos=position(points,t)
      if(pos&&height(pos.p)!=null){
        c.beginPath();c.arc(x(t),y(height(pos.p)),3.5,0,Math.PI*2);c.fillStyle=ink;c.fill()
      }
    }
  }
  return {MapView,wrap,clamp,atCursor,position,canJoin,breakAt,nextBreak,fit,profile,density,trackIntervals,minute,label,stroke}
})()
