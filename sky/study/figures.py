"""Read the 40 public frequency plots as vector data for fixed-reference tests.

Only checksum-pinned publisher files are accepted. This is a reconstruction
of measurements already selected upstream. It is not a waveform extraction.
Never distribute the local arrays or the case-to-source correspondence.
"""
from __future__ import annotations
import csv
import hashlib
import math
import re
import statistics
from pathlib import Path
from .common import PRIVATE,SOURCES,filehash,require,store

Z=SOURCES/'zenodo'
GRAPHS='frequency_vs_time_40_cases.pdf'
DETAIL='results_for_all40_flights.pdf'
DIGESTS={GRAPHS:'1de906bc1cfaad36c47e16d83088f5c8',DETAIL:'450816d44c6019e709e2380662c1919f'}
TABLE_SHA='d3fccfbfbf0d73fedd013f7e024b7d0da8329d93131e94b540561505a2a0f788'


def table():
    file=Z/'final_results_40_cases.csv'
    require(filehash(file)==TABLE_SHA,'unverified measurement table')
    with file.open(encoding='utf-8-sig') as f:rows=list(csv.DictReader(f))
    by={re.search(r'R(\d\d)',r['case']).group(1):r for r in rows}
    require(len(by)==len(rows)==40,'incomplete pinned measurement table')
    return by


def document(name):
    from pypdf import PdfReader
    require(name in DIGESTS,'only publisher figures supported')
    f=Z/name
    with f.open('rb') as src:
        require(hashlib.file_digest(src,'md5').hexdigest()==DIGESTS[name],'incorrect publisher figure')
    return PdfReader(f)


def text_run(args):
    return ''.join(x for x in args[0] if isinstance(x,str)).strip()


def calibration(locations,labels):
    """Least squares between drawn tick marks and their numeric labels."""
    require(len(locations)==len(labels)>=2,'incomplete axis ticks')
    x=statistics.mean(locations)
    y=statistics.mean(labels)
    slope=sum((t-x)*(z-y) for t,z in zip(locations,labels))/sum((t-x)**2 for t in locations)
    shift=y-slope*x
    require(slope>0 and max(abs(t*slope+shift-z) for t,z in zip(locations,labels))<.01,'nonlinear axis')
    return lambda t:slope*t+shift


def groups(ops):
    """Contiguous groups of major grid lines in local PDF user space."""
    lines=[]
    for i,(v,op) in enumerate(ops):
        if op!=b'l' or ops[i-1][1]!=b'm':continue
        a,b=map(float,ops[i-1][0])
        x,y=map(float,v)
        if a==x and abs(y-b)>8:lines.append((i,'x',a))
        if b==y and abs(x-a)>8:lines.append((i,'y',b))
    runs=[]
    for i,kind,t in lines:
        if not runs or runs[-1][0]!=kind or runs[-1][1]+2!=i:
            runs.append([kind,i,[]])
        runs[-1][1]=i
        runs[-1][2].append(t)
    return [r for r in runs if len(r[2])>=2]


def frequency_plot(ops):
    """Extract filled circular marker centers and the two Cartesian axes."""
    runs=groups(ops)
    require(len(runs)>=2 and [r[0] for r in runs[:2]]==['x','y'],'unsupported figure layout')
    xs,ys=runs[0][2],runs[1][2]
    labels=[]
    points=[]
    for i,(v,t) in enumerate(ops):
        if t==b'TJ':
            word=text_run(v)
            if re.fullmatch('[0-9]+',word):
                # The TeX figure typesets 1 000 as two adjacent text runs.
                if labels and labels[-1]==1 and len(word)==3:labels[-1]=1000+int(word)
                else:labels.append(int(word))
        if t==b'B' and ops[i-1][1]==b'm' and ops[i-2][1]==b'h' and ops[i-3][1]==b'c':
            points.append(list(map(float,ops[i-1][0])))
    x=calibration(xs,labels[:len(xs)])
    y=calibration(ys,labels[len(xs):])
    ts=[x(u) for u,v in points]
    hz=[y(v) for u,v in points]
    require(abs(ts[0])<.01 and all(b>a for a,b in zip(ts,ts[1:])),'nonsequential plot')
    require(min(hz)>0 and max(hz)<3000,'unsupported frequency')
    return ts,hz


def curves():
    from pypdf.generic import ContentStream
    source=document(GRAPHS)
    rows=table()
    require(len(source.pages)==10,'unexpected page count')
    out={}
    for k,page in enumerate(source.pages):
        ops=ContentStream(page.get_contents(),source).operations
        titles=[(j,re.search(r'R(\d\d)',text_run(v)).group(1)) for j,(v,t) in enumerate(ops)
                if t==b'TJ' and re.search(r'R\d\d',text_run(v))]
        require(len(titles)==4,'expected four panels per page')
        for m,(start,key) in enumerate(titles):
            require(key in rows and key not in out,'missing or duplicated label')
            end=titles[m+1][0] if m+1<len(titles) else len(ops)
            try:
                t,f=frequency_plot(ops[start:end])
                require(len(t)==int(rows[key]['n_frequency_points']),'marker count mismatch')
            except ValueError as exc:
                raise ValueError(f"page {k+1} panel {m+1}: {exc}") from exc
            out[key]=[t,f]
        print('Checked figure page',k+1,flush=True)
    require(len(out)==40 and sum(len(t) for t,f in out.values())==14349,'unexpected marker inventory')
    return out


def physical_tokens(ops):
    """Recover geometry from the PGF vector primitives in one report panel.

    Text beyond the axis numbers, the matching public row key and all flight
    identifiers are dropped. Coordinates here are local PDF drawing units.
    """
    labels=[]
    strokes=[]
    dots=[]
    right=[]
    active=None
    run=None
    ident=None
    for i,(args,tag) in enumerate(ops):
        if tag==b'BT':active=[]
        elif tag==b'TJ':
            text=text_run(args)
            if i<70 and re.search(r'R\d\d',text):
                ident=re.search(r'R(\d\d)',text).group(1)
            if active is not None:
                active.append(text or '-')
        elif tag==b'ET':
            text=''.join(active or [])
            # Comma in the embedded TeX symbol font has code 0x3b.
            text=re.sub(r'(?<=\d);(?=\d{3}$)','',text)
            if re.fullmatch(r'-?\d{1,5}',text):labels.append((i,int(text)))
            active=None
        elif tag==b'm':run=[i,[list(map(float,args))]]
        elif tag==b'l' and run:
            x,y=map(float,args)
            a,b=run[1][-1]
            run[1].append([x,y])
            if 4<a-x<4.5 and a>100 and y==b:right.append((i,b))
        elif tag==b'S' and run:
            if len(run[1])>2:strokes.append(run)
            run=None
        elif tag==b'B' and i>=3 and ops[i-1][1]==b'm' and ops[i-2][1]==b'h' and ops[i-3][1]==b'c':
            if not dots or dots[-1][1]+8!=i:dots.append([i,i,[]])
            dots[-1][1]=i
            dots[-1][2].append(list(map(float,ops[i-1][0])))
    return dict(ident=ident,labels=labels,axes=groups(ops),targets=dots,lines=strokes,right=right)


def panels(checkpoint=None):
    """Read each result page after the index. Optional cache is private only."""
    from pypdf.generic import ContentStream
    reader=document(DETAIL)
    require(len(reader.pages)==41,'expected an index and 40 plots')
    if checkpoint:
        checkpoint=Path(checkpoint)
        require(checkpoint.resolve().is_relative_to(PRIVATE.resolve()),'private plot cache only')
        checkpoint.mkdir(mode=0o700,parents=True,exist_ok=True)
    for i,page in enumerate(list(reader.pages)[1:]):
        data=physical_tokens(ContentStream(page.get_contents(),reader).operations)
        if checkpoint:store(checkpoint/f'page-{i+1:02d}.json',data)
        yield data


def projection(panel,curve,row):
    """Scale elapsed time, speed, height and ground-plane displacement.

    This routine does not use any absolute geographic coordinate.
    """
    axes=panel['axes']
    require([s[0] for s in axes]==list('xyxyxy'),'incomplete grid')
    groups_=[g for g in panel['targets'] if len(g[2])>1]
    require(len(groups_)>=3,'missing markers')
    measured,speed,height=groups_[:3]
    require(len(measured[2])==len(curve[0])==int(row['n_frequency_points']),'plot pairing')
    def ticks(start,end):
        return [t for i,t in panel['labels'] if start<i<end]
    def inv(group,end):
        xaxis,yaxis=axes[group:group+2]
        numbers=ticks(yaxis[1],end)
        nx=len(xaxis[2])
        return calibration(xaxis[2],numbers[:nx]),calibration(yaxis[2],numbers[nx:])
    a,b=inv(0,measured[0])
    sx,sy=inv(2,speed[0])
    rt=[pos for j,pos in panel['right'] if speed[1]<j<height[0]]
    hy=calibration(rt,ticks(max(j for j,pos in panel['right'] if speed[1]<j<height[0]),height[0]))
    zero=a(measured[2][0][0])
    cross_t=max(abs(a(x)-zero-t) for (x,y),t in zip(measured[2],curve[0]))
    cross_hz=max(abs(b(y)-f) for (x,y),f in zip(measured[2],curve[1]))
    require(cross_t<.01 and cross_hz<.01,'measured figure disagreement')
    v=[[sx(x)-zero,sy(y)/3.6] for x,y in speed[2]]
    h=[[sx(x)-zero,hy(y)] for x,y in height[2]]
    require(len(v)==len(h) and max(abs(a[0]-b[0]) for a,b in zip(v,h))<.005,'asynchronous speed and altitude')
    run=[(i,xy) for i,xy in panel['lines'] if i>axes[5][1] and len(xy)>=3]
    require(len(run)>=1,'missing ground path')
    key,g=run[-1]
    gx,gy=inv(4,key)
    path=[[gx(x),gy(y)] for x,y in g]
    return dict(t=[z[0] for z in v],v=[z[1] for z in v],h=[z[1] for z in h],xy=path,
                dt=cross_t,df=cross_hz,zero=zero)


def reconstruct(panel):
    """Map ground vertices to height ticks using local flight kinematics.

    The plotted report uses acoustic arrival time. Undo R/c before checking
    the actual chord speeds. Interior ground vertices and interleaved speed
    midpoints occupy alternating ticks, with clipped endpoints at each side.
    No measured pitch or known KML is used to choose the offset.
    """
    t,v,h,loc=[panel[k] for k in ('t','v','h','xy')]
    count=len(loc)-2
    extra=len(t)-2*count
    require(count>=2 and extra in (1,2,3),'unsupported profile layout')
    options=[]
    for off in [1,2]:
        if (off==1 and extra==3) or (off==2 and extra==1):continue
        indices=[0]+list(range(off,off+2*count,2))+[len(t)-1]
        xyz=[[x,y,h[i]] for (x,y),i in zip(loc,indices,strict=True)]
        emit=[t[i]-math.hypot(*pt)/340 for pt,i in zip(xyz,indices)]
        if any(b<=a for a,b in zip(emit,emit[1:])):continue
        residual=[];midpoint=[]
        for j in range(1,len(indices)-2):
            a,b=indices[j],indices[j+1]
            k=(a+b)//2
            velocity=math.dist(loc[j],loc[j+1])/(emit[j+1]-emit[j])
            if velocity<=0 or v[k]<=0:break
            residual.append(abs(math.log(velocity/v[k])))
            xy=[(x+y)/2 for x,y in zip(loc[j],loc[j+1])]
            u=t[k]-math.hypot(*xy,h[k])/340
            midpoint.append(abs(u-.5*(emit[j]+emit[j+1])))
        if len(residual)!=count-1:continue
        dv=statistics.median(residual)
        dt=statistics.median(midpoint)
        track=[[u,*pt] for u,pt in zip(emit,xyz)]
        options.append((dv+dt,dv,dt,track))
    require(options,'no consistent vertex timing')
    score,dv,dt,track=min(options,key=lambda z:z[0])
    require(dv<.03 and dt<.20,'insufficient geometric agreement')
    if len(options)>1:
        require(abs(options[0][0]-options[1][0])>.001,'ambiguous vertex timing')
    return track,dv,dt
