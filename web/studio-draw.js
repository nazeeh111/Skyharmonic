/* Shared maps and plots for the two forms of ambiguity. The current
   endpoints always come from specific surviving location / clock pairs. */
const SkyStudioDraw=(()=>{
  "use strict"
  const $=id=>document.getElementById(id)
  const mint="#81efd1",warm="#ffc078",white="#f4fbfd",ink="#0a171f",soft="#adbdc9"
  const font=(v,weight=500)=>weight+" "+v+"px 'Public Sans',sans-serif"
  function canvas(id){
    const el=$(id),c=el.getContext("2d")
    c.clearRect(0,0,el.width,el.height)
    c.lineCap="round";c.lineJoin="round"
    return c
  }
  function stroke(c,xy,color,width=2,dash=[]){
    if(xy.length<2)return
    c.lineWidth=width;c.strokeStyle=color;c.setLineDash(dash)
    c.beginPath()
    for(const [j,p] of xy.entries())j?c.lineTo(...p):c.moveTo(...p)
    c.stroke();c.setLineDash([])
  }
  function circle(c,x,y,r,color,edge,width=2){
    c.beginPath();c.arc(x,y,r,0,Math.PI*2)
    if(color){c.fillStyle=color;c.fill()}
    if(edge){c.lineWidth=width;c.strokeStyle=edge;c.stroke()}
  }
  function label(c,str,x,y,color=white,size=29,align="center",shadow=true){
    c.save();c.font=font(size,600);c.textAlign=align;c.textBaseline="middle"
    if(shadow){c.strokeStyle=ink;c.lineWidth=9;c.strokeText(str,x,y)}
    c.fillStyle=color;c.fillText(str,x,y);c.restore()
  }
  function field(id,side,step){
    const c=canvas(id),scale=960/side
    const to=(x,y)=>[480+x*scale,480-y*scale]
    c.fillStyle=ink;c.fillRect(0,0,960,960)
    for(let k=-side/2;k<=side/2;k+=step){
      const shade=k===0?"#45616e":"#223946"
      stroke(c,[to(k,-side/2),to(k,side/2)],shade,2)
      stroke(c,[to(-side/2,k),to(side/2,k)],shade,2)
      for(let j=-side/2;j<=side/2;j+=step)circle(c,...to(k,j),2.5,"#557280")
    }
    for(const r of [step,3*step,5*step])circle(c,480,480,r*scale,null,"#304854",1.5)
    stroke(c,[[28,922],[124,922]],white,4)
    for(const x of [28,124])stroke(c,[[x,916],[x,928]],white,3)
    label(c,(step/1000)+" km",28,892,white,26,"left")
    label(c,"N ↑",925,43,white,28,"right")
    return {c,to}
  }
  function pin(c,x,y,k,other){
    const color=k===0?mint:warm,dir=k===0?-1:1
    const [u,v]=other||[x,y]
    const crowded=Math.hypot(u-x,v-y)<133
    let dx=crowded?dir*71:0,dy=crowded?0:y<106?67:-67
    if(x+dx<42||x+dx>918){
      dx=x<480?70:-70
      dy=y<100?k*70:y>860?-k*70:dir*58
    }
    const px=Math.max(43,Math.min(917,x+dx)),py=Math.max(43,Math.min(917,y+dy))
    stroke(c,[[x,y],[px,py]],ink,8)
    stroke(c,[[x,y],[px,py]],color,4)
    circle(c,px,py,37,ink,ink,5)
    circle(c,px,py,32,color)
    label(c,k?"B":"A",px,py+1,ink,34,"center",false)
    circle(c,x,y,13,ink,color,4)
    circle(c,x,y,5,color)
  }
  function pins({c,to},points){
    const ends=points.map(p=>to(p.x,p.y))
    if(ends.length===2){
      stroke(c,ends,"#08121bdd",10)
      stroke(c,ends,white,4,[12,12])
    }
    for(let k=0;k<ends.length;k++)pin(c,...ends[k],k,ends[1-k])
    if(ends.length===2&&ends[0][0]===ends[1][0]&&ends[0][1]===ends[1][1]){
      circle(c,...ends[0],13,ink,mint,4);circle(c,...ends[0],6,warm)
    }
  }
  function jet(c,x,y,a,color,n){
    c.save();c.translate(x,y);c.rotate(a)
    c.beginPath()
    const points=[[28,0],[21,5],[9,5],[-5,25],[-12,25],[-6,5],[-17,4],[-22,12],[-27,12],[-24,0],
      [-27,-12],[-22,-12],[-17,-4],[-6,-5],[-12,-25],[-5,-25],[9,-5],[21,-5]]
    for(const [i,p] of points.entries())i?c.lineTo(...p):c.moveTo(...p)
    c.closePath();c.fillStyle=color;c.strokeStyle=ink;c.lineWidth=7;c.stroke();c.fill();c.restore()
    const dx=n===1?0:46,dy=n===1?-51:n===2?1:y<130?48:-39
    label(c,String(n),Math.min(x+dx,911),y+dy,color,30)
  }
  function geometry(flights,turn,selected){
    const scene=field("geo-map",10000,1000)
    const c=scene.c
    const angles=flights.map(f=>Math.atan2(-f.v,f.u))
    const arrow=(a,r)=>[480+r*Math.cos(a),480+r*Math.sin(a)]
    const tones=angles.map((_,i)=>i===selected?white:i===2?"#afcaff":"#85a9bf")
    const order=[0,1,2].filter(i=>i!==selected).concat(selected)
    for(const i of order){
      const a=angles[i],color=tones[i]
      const arrowLine=[arrow(a,-720),arrow(a,720)]
      stroke(c,arrowLine,color+(i===selected?"35":"16"),i===selected?22:14)
      stroke(c,arrowLine,color,i===selected?5:3,i===2?[]:[16,13])
    }
    if(turn>0){
      const from=-Math.PI/4
      stroke(c,[arrow(from,32),arrow(from,380)],"#b8cdea80",3,[7,12])
      c.beginPath();c.arc(480,480,120,from,angles[2],true)
      c.lineWidth=3;c.strokeStyle="#e8c28b";c.stroke()
    }
    circle(c,480,480,10,ink,white,3)
    for(const i of order){
      const a=angles[i],r=i===2?300:405
      jet(c,...arrow(a,r),a,tones[i],i+1)
    }
    pins(scene,SkyTwins.positions)
    $("geo-map").setAttribute("aria-label","North up, 10 km across. A southwest, B northeast. "+
      "Flights 1 and 2 go east and north. Flight 3 heads "+((405-turn)%360)+" degrees from north. "+
      "Each crosses the centre. The two locations are 3.98 km apart.")
  }
  function feasible(data,state,ends,series){
    const scene=field("limit-map",20000,2000)
    const {c,to}=scene
    const known=[]
    for(const entry of series)if(!known.includes(entry.track)){
      known.push(entry.track)
      let points=[]
      for(const [j,[t,x,y]] of entry.track.entries()){
        if(j&&t-entry.track[j-1][0]>40){
          stroke(c,points,"#819db6",3,[12,13]);points=[]
        }
        points.push(to(x,y))
      }
      stroke(c,points,"#819db6",3,[12,13])
    }
    if(state.fine){
      c.strokeStyle="#c49555";c.lineWidth=1.8
      for(const k of state.unresolved)c.strokeRect((k%64)*15+2,(63-Math.floor(k/64))*15+2,11,11)
    }
    const width=state.fine?5:15,gap=state.fine?.18:.8
    for(const k of state.cells){
      const x=(state.fine?SkyEnvelope.col(k):k%64)*width
      const y=(state.fine?191-SkyEnvelope.row(k):63-Math.floor(k/64))*width
      c.fillStyle=state.fine?"#95d7ea":"#73b4c7"
      c.fillRect(x+gap,y+gap,width-2*gap,width-2*gap)
    }
    pins(scene,ends)
    const clock=canvas("limit-seconds"),inc=960/61
    for(let j=0;j<61;j++){
      const [a,b]=ends.map(p=>p.offset===j-30)
      const ok=(state.fine?data.chosen.clock[j]:data.clock[j])<=state.tolerance
      clock.fillStyle=ok?"#73b4c7":state.fine&&data.outer.clock[j]<=state.tolerance?"#c49555":"#354651"
      clock.fillRect(j*inc+1,ok?27:50,inc-3,ok?34:11)
      if(a||b){
        clock.fillStyle=a?mint:warm
        clock.fillRect(j*inc,7,inc-1,54)
        if(a&&b){clock.fillStyle=warm;clock.fillRect(j*inc,34,inc-1,27)}
      }
    }
    $("limit-map").setAttribute("aria-label","20 km square, north up. "+state.cells.length+
      " compatible positions. "+(state.fine?state.unresolved.length+" cells with unresolved times only. ":"")+(ends.length?"Letters mark the examples listed below. Dashed paths show the selected pass.":""))
  }
  // Samples are grouped into runs to leave explicit gaps in the trace.
  function plot(id,curves,duration,low,high,axis,desc,marks=[]){
    const c=canvas(id),left=155,right=1007,top=27,bottom=230
    const place=(t,v)=>[left+(right-left)*t/duration,bottom-(v-low)*(bottom-top)/(high-low)]
    c.fillStyle=ink;c.fillRect(0,0,1040,300)
    const mid=(low+high)/2
    for(const h of [high,mid,low]){
      const y=place(0,h)[1]
      label(c,axis(h),left-21,y,soft,28,"right",false)
      stroke(c,[[left,y],[right,y]],h===mid?"#4a6274":"#324754",2)
    }
    for(const v of [0,.25,.5,.75,1]){
      const x=place(v*duration,0)[0]
      stroke(c,[[x,top],[x,bottom]],"#263946",1.5)
      if(v===0||v===.5||v===1)label(c,+((v*duration).toFixed(1))+" s",x,270,soft,28,v===0?"left":v===1?"right":"center",false)
    }
    for(const [j,line] of curves.entries()){
      const tone=j===0?mint:warm
      const emit=points=>{
        if(points.length===1)circle(c,...points[0],4,tone)
        else stroke(c,points,tone,j?5:7,j?[15,12]:[])
      }
      let chain=[],prior=null
      for(const {t,v} of line){
        if(prior!==null&&t-prior>.26){emit(chain);chain=[]}
        chain.push(place(t,v));prior=t
      }
      emit(chain)
    }
    for(const [j,m] of marks.entries()){
      const [x,y]=place(m.t,m.v)
      const edge=m.second?warm:mint
      circle(c,x,y,13,ink,edge,5)
      const nx=Math.min(right-16,Math.max(left+16,x+(j?27:-27)))
      label(c,String(j+1),nx,y>bottom-42?y-30:y+30,white,30)
    }
    $(id).setAttribute("aria-label",desc)
  }
  function pitch(data){
    const curves=["a","b"].map(k=>data.points.map(p=>({t:p.t,v:p[k]})))
    const freqs=curves.flat().map(p=>p.v)
    const low=Math.floor(Math.min(...freqs)/20)*20,high=Math.ceil(Math.max(...freqs)/20)*20
    const ends=curves.map(line=>Math.round(line[0].v)+" to "+Math.round(line.at(-1).v)+" Hz")
    plot("twin-line",curves,SkyTwins.duration,low,high,val=>Math.round(val)+" Hz",
      "56 seconds of pitch. A from "+ends[0]+". B from "+ends[1]+". Peak difference "+data.gap.toFixed(2)+" Hz.")
  }
  function corrected(series,duration,budget,selected=null){
    const bound=Math.max(.01,budget/100)
    const curves=series.map(s=>s.samples.map(p=>({t:p.t,v:100*(p.hz/s.carrier-1)})))
    const labels=series.map((s,i)=>(i?"B":"A")+" within ±"+(s.cost/100).toFixed(2)+"% of "+s.carrier.toFixed(2)+" Hz")
    const marks=selected?selected.pair.map(p=>({t:p.t,v:100*(p.hz/series[selected.chosen].carrier-1),second:selected.chosen})):[]
    const help=marks.length?" Marked moments at "+marks.map(m=>m.t.toFixed(3)).join(" and ")+" seconds.":""
    plot("limit-line",curves,duration,-bound,bound,v=>v===0?"0%":(v>0?"+":"−")+Math.abs(v).toFixed(2)+"%",
      "Corrected pitch relative to each fitted tone. "+labels.join(". ")+". Breaks mark unobserved samples."+help,marks)
  }
  const write=(id,v)=>{$(id).textContent=v}
  function frontier(turn){
    const enabled=$("turn-flex").checked,data=SkyTurn.scan()
    const b=Number($("turn-tolerance").value)/100
    const key=enabled?"flexible":"nominal",u=data.rows[turn],best=data[key]
    const intervals=SkyLimits.runs(data.rows.filter(p=>p[key]>b).map(p=>p.turn))
    const window=intervals.map(([l,h])=>l===h?l+"°":l+"°–"+h+"°").join(", ")
    const scope=enabled?"each explanation can use 333, 340 or 347 m/s":"both use 340 m/s"
    const threshold=p=>"±"+(p*100).toFixed(2)+"%"
    const lead=u[key]>b?"No common pitch curve at this allowance.":"A common pitch curve is possible."
    const t="At "+turn+"° the two sources need at least "+threshold(u[key])+" to share a curve. "+lead
    const v=window?"Turns that separate these places at "+threshold(b)+" run from "+window+".":
      "No tested turn separates these places at "+threshold(b)+"."
    write("turn-result",t)
    write("turn-window",v+" In this comparison "+scope+".")
    write("turn-best","Try "+best.turn+"°")
    write("turn-peak","Try "+data.peak.turn+"°")
    write("turn-explain","With a fixed 219 Hz source, the biggest gap is "+data.peak.peak.toFixed(1)+" Hz at "+data.peak.turn+
      "°. A different engine pitch can explain much of the difference. At "+best.turn+"° the ratio between curves changes most. A shared pitch then needs "+
      threshold(best[key])+" variation, compared with "+threshold(data.peak[key])+" at "+data.peak.turn+"°.")
    const c=canvas("turn-chart"),x=i=>124+i*(1040-155)/180,y=v=>232-v*2400
    c.fillStyle=ink;c.fillRect(0,0,1040,300)
    for(const tick of [0,.04,.08]){
      const at=y(tick)
      label(c,(100*tick)+"%",96,at,soft,28,"right",false)
      stroke(c,[[x(0),at],[x(180),at]],"#385362",2)
    }
    for(const [a,z] of intervals){
      c.fillStyle="#4ccdab1f"
      c.fillRect(x(a)-2,28,x(z)-x(a)+4,204)
    }
    for(const i of [0,45,90,135,180]){
      label(c,i+"°",x(i),271,soft,28,i===0?"left":i===180?"right":"center",false)
    }
    stroke(c,[[x(0),y(b)],[x(180),y(b)]],warm,4,[12,10])
    stroke(c,data.rows.map(p=>[x(p.turn),y(p[key])]),mint,6)
    stroke(c,[[x(turn),25],[x(turn),232]],white,3)
    circle(c,x(turn),y(u[key]),10,white,ink,3)
    $("turn-chart").setAttribute("aria-label","Required variation by turn, from zero to 180 degrees. "+t+" "+v)
  }
  function clear(){
    for(const id of ["limit-map","limit-seconds","limit-line"]){
      canvas(id);$(id).removeAttribute("aria-label")
    }
  }
  return {geometry,pitch,corrected,feasible,frontier,clear}
})()
