"""Vector diagrams for the research note. Only generated motion and counts."""
import math

from reportlab.lib.colors import HexColor

from layout import L,R,SPAN,HEIGHT,INK,BOLD,MONO,ACCENT,MUTED,LINE,ALT,WARN

SEA='#0D2837'
DOT='#63E0C8'
SUN='#FFC078'
WHITE='#F1F7F9'
PALE='#BCD4DE'


def curve(d,xy,colour,width=1.3,dash=None):
    c=d.pdf
    p=c.beginPath()
    for j,(x,y) in enumerate(xy):
        (p.moveTo if j==0 else p.lineTo)(x,HEIGHT-y)
    c.saveState()
    c.setStrokeColor(HexColor(colour))
    c.setLineWidth(width)
    if dash:c.setDash(dash)
    c.drawPath(p)
    c.restoreState()


def dot(d,x,y,r,col):
    d.pdf.setFillColor(HexColor(col))
    d.pdf.circle(x,HEIGHT-y,r,stroke=0,fill=1)


def arrow(d,x,y,u,v,color,width=1.15):
    d.rule(x,y,u,v,color,width)
    angle=math.atan2(v-y,u-x)
    for a in [angle-.45,angle+.45]:
        d.rule(u,v,u-6*math.cos(a),v-6*math.sin(a),color,width)


def tones(degrees,c,sign):
    """Dimensionless Doppler ratios at the 222 teaching times."""
    step=78.125
    speed=step*math.sqrt(2)
    s=math.radians(degrees)
    beta=speed/c
    k=1-beta*beta
    r2=1450**2+2*(1406.25*math.sin(s))**2
    center=24+sign*18*(math.cos(s)-1)
    return [(1-beta*x/math.sqrt(x*x+k*r2/speed**2))/k
            for x in (.375+j/4-center for j in range(222))]


def comparison(degrees):
    pairs=[(tones(degrees,c,-1),tones(degrees,c,1)) for c in (333,340,347)]
    def budget(a,b):
        r=[math.log(x/y) for x,y in zip(a,b,strict=True)]
        return math.tanh((max(r)-min(r))/4)
    x,y=pairs[1]
    return (budget(x,y),min(budget(a,b) for a,_ in pairs for _,b in pairs),
            219*max(abs(a-b) for a,b in zip(x,y,strict=True)))


def cover_diagram(d):
    top=d.y
    d.rectangle(L,top,SPAN,206,SEA)
    d.text(L+14,top+12,'01    /    TWO POSSIBLE RECORDERS',8.2,BOLD,PALE)
    ox,oy=L+107,top+105
    for j in range(-3,4):
        d.rule(ox-85,oy+23*j,ox+85,oy+23*j,'#254656',.5)
        d.rule(ox+j*23,oy-69,ox+j*23,oy+69,'#254656',.5)
    arrow(d,ox-88,oy,ox+88,oy,PALE)
    arrow(d,ox,oy+72,ox,oy-72,PALE)
    arrow(d,ox-73,oy+73,ox+73,oy-73,WHITE)
    d.text(ox+64,oy+6,'East',8.1,BOLD,PALE)
    d.text(ox-8,oy-69,'North',8.1,BOLD,PALE,'right')
    d.text(ox+82,oy-65,'3',9,BOLD,WHITE,'right')
    for dx,tag,col in [(-1,'A',DOT),(1,'B',SUN)]:
        x=ox+32.34375*dx
        y=oy-32.34375*dx
        dot(d,x,y,10,col)
        d.text(x,y-4.4,tag,11,BOLD,INK,'center')
    d.rule(L+221,top+13,L+221,top+192,'#3B5B68',.6)
    d.text(L+14,top+185,'A     -18 s',9,BOLD,DOT)
    d.text(L+204,top+185,'B     +18 s',9,BOLD,SUN,'right')
    x0=L+250
    for i,angle in enumerate([0,90]):
        y=top+12+i*90
        d.text(x0,y,('02    /    FLIGHT 3, ORIGINAL HEADING' if i==0 else '03    /    AFTER A 90 DEGREE TURN'),8.2,BOLD,PALE)
        for hz in [300,219,180]:
            h=y+17+(325-hz)*.305
            d.rule(x0,h,R-16,h,'#3A5767',.5)
            if hz!=219:d.text(x0-5,h-3,str(hz),7.5,MONO,PALE,'right')
        for sign,color,dash in [(-1,DOT,None),(1,SUN,[4,3])]:
            path=[(x0+(R-16-x0)*j/221,y+17+(325-219*r)*.305) for j,r in enumerate(tones(angle,340,sign))]
            curve(d,path,color,2 if sign==-1 else 1.6,dash)
    d.text(x0,top+185,'Pitch (Hz)',8.2,BOLD,PALE)
    d.text(R-16,top+185,'56 seconds',8.2,BOLD,PALE,'right')
    d.y+=217
    d.md+=['**Figure 1.** Two paths cross at right angles. At the original third heading A and B have identical pitch curves. A 90 degree turn separates the two predictions. Both use 219 Hz and 340 m/s.','']


def velocity(d):
    top=d.y
    d.rectangle(L,top,SPAN,142,ALT)
    x,y=L+105,top+106
    scale=67
    arrow(d,x-84,y,x+100,y,MUTED,.8)
    arrow(d,x,y+20,x,y-95,MUTED,.8)
    d.pdf.setStrokeColor(HexColor(ACCENT))
    d.pdf.setLineWidth(1.2)
    d.pdf.circle(x+.5*scale,HEIGHT-y+.5*scale,scale/math.sqrt(2),stroke=1,fill=0)
    for u,v,label,colour in [(1,0,'East',ACCENT),(0,1,'North',ACCENT),(1,1,'w',ACCENT),(-1,1,'Turned',WARN)]:
        at=x+u*scale
        b=y-v*scale
        if label in ('w','Turned'):arrow(d,x,y,at,b,colour,1)
        dot(d,at,b,3.3,colour)
        dx,dy,align={'East':(4,5,'left'),'North':(-8,-9,'right'),
                     'Turned':(0,-14,'center'),'w':(7,-12,'left')}[label]
        d.text(at+dx,b+dy,label,9,BOLD,colour,align)
    d.text(x-5,y+6,'0',9,MONO,MUTED,'right')
    d.text(L+236,top+16,'The velocity condition',12,BOLD,INK)
    for i,text in enumerate([
        'Each point is a velocity vector, in units of 78.125 m/s.',
        'Every velocity that preserves the tie must lie on the',
        'circle with diameter from zero to w. The paths must',
        'also satisfy the midpoint condition below.',
        'Turning the third vector leaves the circle.']):
        d.text(L+236,top+40+i*16,text,10,colour=WARN if i==4 else INK,width=SPAN-250)
    d.y+=154
    d.md+=['**Figure 2.** In velocity space east, north and their sum w lie on the same circle through zero. The third velocity turned by 90 degrees lies outside it.','']


def orientation(d):
    rows=[comparison(deg) for deg in range(181)]
    nominal=max(range(181),key=lambda i:rows[i][0])
    robust=max(range(181),key=lambda i:rows[i][1])
    peak=max(range(181),key=lambda i:rows[i][2])
    assert (nominal,robust,peak)==(97,97,180)
    assert [i for i,row in enumerate(rows) if row[0]>.05]==list(range(55,147))
    assert [i for i,row in enumerate(rows) if row[1]>.05]==list(range(57,145))
    top=d.y
    d.rectangle(L,top,SPAN,152,ALT)
    for j,(heading,limit,unit) in enumerate([('Largest instantaneous gap',160,'Hz'),('Pitch variation needed for a tie',.08,'%')]):
        x=L+39+255*j
        d.text(x,top+11,heading,10.2,BOLD,INK)
        y=top+122
        for t in [0,.5,1]:
            d.rule(x,y-t*88,x+203,y-t*88,LINE,.7)
            d.text(x-6,y-t*88-3,str(int(t*limit*(100 if j else 1)))+unit,7.5,BOLD,MUTED,'right')
        for v in (0,45,90,135,180):
            d.text(x+v/180*203,y+8,str(v)+'°',8,BOLD,MUTED,'center')
        for col,color in ([(2,WARN)] if not j else [(0,ACCENT),(1,WARN)]):
            points=[(x+i/180*203,y-88*row[col]/limit) for i,row in enumerate(rows)]
            curve(d,points,color,1.6,[3,2.5] if col==1 else None)
            i=nominal if j else peak
            if col!=1:dot(d,*points[i],3.1,color)
    d.y+=164
    d.md+=['**Figure 3.** Over 181 integer rotations the greatest instantaneous difference occurs at 180 degrees. The strongest shape distinction occurs at 97 degrees. The solid shape curve assumes 340 m/s and the dashed curve allows three sound speeds separately.','']
    return rows


def recording_bands(d,curves):
    top=d.y
    d.rectangle(L,top,SPAN,143,ALT)
    x0=L+135
    def draw(j,name,key):
        y=top+34+23*j
        d.text(L+10,y+2,name,9.1,BOLD,INK)
        fit=0
        for i,c in enumerate(curves):
            amount=c.get(key) if isinstance(key,str) else c['motion'][key] if c['motion'] else None
            x=x0+i*8.25
            inside=amount is not None and amount<=10000
            fit+=inside
            d.rectangle(x,y,6,13,ACCENT if inside else '#D4E0E4')
            if amount is None:
                d.rule(x,y+12,x+6,y+1,WARN,1.1)
        d.text(R-11,y+2,str(fit)+' / 35',9,BOLD,ACCENT,'right')
    for i,c in enumerate(curves):
        if not i or curves[i-1]['day']!=c['day']:
            pos=x0+i*8.25
            d.text(pos,top+10,c['day'],8,BOLD,MUTED)
            if i:d.rule(pos-1.15,top+24,pos-1.15,top+128,MUTED,.7)
    for j,(name,key) in enumerate([('Constructed, 8 s',0),('Constructed, 24 s',2),
                                    ('Observed, nominal start','nominal'),('Observed, both starts','shared')]):
        draw(j,name,key)
    d.y+=153
    d.md+=['**Figure 4.** At ±1%, counts in row order are 33, 23, 15 and 5 of 35 supported comparisons. Each column is a recording. Five missing comparisons are retained.','']

def gains(d,days):
    """Show the two directions of change, without stacking the days."""
    top=d.y
    d.rectangle(L,top,SPAN,146,ALT)
    mid=L+266
    d.text(L+12,top+10,'Day',8.5,BOLD,MUTED)
    d.text(L+85,top+10,'Clips',8.5,BOLD,MUTED,'right')
    d.text(mid-8,top+10,'Lost',9,BOLD,WARN,'right')
    d.text(mid+8,top+10,'Gained',9,BOLD,ACCENT)
    d.text(R-12,top+10,'Net',9,BOLD,INK,'right')
    d.rule(mid,top+25,mid,top+137,MUTED,.7)
    alt=[]
    for j,(day,g) in enumerate(days.items()):
        t=top+29+j*18
        item=g['methods']['direction']
        left,right=item['lost'],item['gained']
        delta=right-left
        alt.append(f'{day} lost {left} and gained {right}')
        d.text(L+12,t,day,9,BOLD,INK)
        d.text(L+85,t,str(g['n']),9,BOLD,MUTED,'right')
        for value,sign,col in [(left,-1,WARN),(right,1,ACCENT)]:
            w=value*.204
            if w:d.rectangle(mid-w if sign<0 else mid,t,w,10,col)
            d.text(mid+(w+5)*sign,t+1,str(value),8.2,BOLD,col,'right' if sign<0 else 'left')
        d.text(R-12,t+1,f'{delta:+d}',9,BOLD,INK,'right')
    d.y+=155
    d.md+=['**Figure 5.** '+'. '.join(alt)+'.','']


def triangle(d):
    """A counterexample to a diameter-only rule."""
    top=d.y
    d.rectangle(L,top,SPAN,143,ALT)
    x=L+92
    cy=top+72
    r=56
    coords=[(x+math.cos(j*math.tau/3-math.pi/2)*r,cy+math.sin(j*math.tau/3-math.pi/2)*r)
            for j in range(3)]
    p=d.pdf
    p.saveState()
    p.setStrokeColor(HexColor(ACCENT))
    p.setLineWidth(1.2)
    p.circle(x,HEIGHT-cy,r,stroke=1,fill=0)
    p.restoreState()
    curve(d,coords+[coords[0]],INK,1.)
    for a,b in coords:
        curve(d,[(x,cy),(a,b)],WARN,.9,[2,2])
        dot(d,a,b,3.4,INK)
    dot(d,x,cy,2.6,WARN)
    d.text(x,cy+34,'450 m',8.5,BOLD,INK,'center')
    d.text(L+183,top+17,'Three fits can defeat a diameter test',12,BOLD,INK)
    for j,line in enumerate([
        'Every two corners lie 450 m apart. A 250 m disc can cover',
        'any pair. But the centre of an equilateral triangle with these',
        'sides lies 450 divided by the square root of 3 metres from',
        'each corner. Equal weights give a lower bound of 259.8 m.',
        'No 250 m disc can cover all three.']):
        d.text(L+183,top+45+j*16,line,10,BOLD,WARN if j==4 else INK,width=SPAN-196)
    d.y+=152
    d.md+=['**Figure 6.** An equilateral triangle with side 450 m has enclosing radius 259.8 m. Every two vertices can be covered within 250 m. All three cannot.','']

def misleading(d):
    """Independent columns on the same axes. The east axis is omitted."""
    from pathlib import Path
    import json
    table=json.loads((Path(__file__).resolve().parents[1]/'web/assets/precision.json').read_bytes())
    y0=d.y
    d.rectangle(L,y0,SPAN,169,ALT)
    alt=[]
    for j,key in enumerate(('both','swapped')):
        p=table[key]['points']
        x0=L+37+j*256
        title=['Original pair','Second sound swapped'][j]
        convert=lambda t,n:(x0+(t-18)*20,y0+129-(n-3)*54)
        d.text(x0,y0+10,title,10.5,BOLD,INK)
        d.text(x0+200,y0+10,f"{len(p)//3} fits",9.2,BOLD,ACCENT if j==0 else WARN,'right')
        for km in (3,3.5,4,4.5):
            _,y=convert(18,km)
            d.rule(x0,y,x0+200,y,LINE,.75)
            d.text(x0-8,y-3,f'{km:.1f}',8.1,BOLD,MUTED,'right')
        for t in range(18,29,2):
            x,_=convert(t,3)
            d.rule(x,y0+31,x,y0+129,LINE,.6)
            d.text(x,y0+136,f'+{t}',8.1,BOLD,MUTED,'center')
        for i in range(0,len(p),3):
            n=p[i+1]*20/4096-10
            t=p[i+2]*60/4096-30
            assert 3<=n<=4.8 and 18<=t<=28
            dot(d,*convert(t,n),2.5 if not j else 1.05,ACCENT if not j else WARN)
        d.text(x0+100,y0+151,'Start correction (seconds)',8.6,BOLD,INK,'center')
        alt.append(f'{title} has {len(p)//3} tested fits')
    d.y+=177
    d.md+=['**Figure 7.** '+'. '.join(alt)+'. The swapped set is much narrower along the time and north axes.','']


def remaining_radii(d,report):
    """Every unresolved run with at least one tested fit."""
    data=[v for v in report['unresolved_dm'] if v['found']]
    top=d.y
    x=L+146
    u=(SPAN-171)/3000
    labels={'drift':'Pitch drift','both':'Two passes'}
    d.rectangle(L,top,SPAN,160,ALT)
    for k in (0,500,1000,1500,2000,2500,3000):
        z=x+k*u
        colour=WARN if k==2500 else MUTED
        d.text(z,top+14,str(k//10)+' m',8.3,BOLD,colour,'center')
        d.rule(z,top+30,z,top+139,WARN if k==2500 else LINE,1.3 if k==2500 else .6)
    d.text(L+15,top+13,'Scene and test',9,BOLD,INK)
    alt=[]
    for j,item in enumerate(data):
        a,b=item['lower'],item['upper']
        assert a<2500<b<=3000 and len(data)==4
        y=top+45+j*27
        label=str(item['seed'])+'   '+labels[item['condition']]+'   '+('%g%%'%(item['budget']/100))
        d.text(L+15,y-4,label,9.2,BOLD,INK,width=127)
        z=x+u*2500
        d.rule(x+u*a,y,z,y,ACCENT,2.4)
        d.rule(z,y,x+u*b,y,WARN,2.4)
        dot(d,x+u*a,y,3.6,ACCENT)
        d.rectangle(x+u*b-3.2,y-3.2,6.4,6.4,WARN)
        alt.append(label.replace('   ',' ')+' from %.1f to %.1f m'%(a/10,b/10))
    d.y+=169
    d.md+=['**Figure 8.** Four remaining intervals straddle 250 m. Lower bounds use the tested fits, upper bounds use all remaining corners. '+'. '.join(alt)+'.','']


def proof_counts(d,counts):
    """Counts and proportions are both explicit. A row is a condition."""
    top=d.y
    d.rectangle(L,top,SPAN,182,ALT)
    start=L+112
    names=['No fit','Apart','Covered']
    colours=[MUTED,WARN,ACCENT]
    for i,label in enumerate(['Test','Fraction of comparisons',*names]):
        x=[L+13,start,R-126,R-76,R-17][i]
        d.text(x,top+12,label,8.6,BOLD,INK,'left' if i<2 else 'right')
    rows=[('first','First pass'),('both','Both passes'),('drift','Pitch drift'),
          ('omitted','Track missing'),('swapped','Sound swap'),('late','Time shift')]
    alt=[]
    for i,(key,name) in enumerate(rows):
        y=top+41+24*i
        q=counts[key]
        a=[q[k] for k in ('empty','apart','bounded')]
        assert not q['open'] and sum(a)>0
        d.text(L+13,y-4,name,9.3,BOLD,INK)
        x=start
        w=SPAN-285
        for j,value in enumerate(a):
            width=w*value/sum(a)
            if width:
                d.rectangle(x,y-5,width,11,colours[j])
                x+=width
            d.text([R-126,R-76,R-17][j],y-4,str(value),9.3,BOLD,INK,'right')
        alt.append(name+' '+', '.join(map(str,a)))
    d.y+=190
    d.md+=['**Figure 9.** Counts per test, in order of exclusion, incompatible fits and a common cover. '+
           '. '.join(alt)+'. The bars show fractions within each test.','']


def cover_errors(d,results):
    """Show upper-rounded errors for every bounded pair with a key."""
    rows=[r for r in results if r['common']]
    assert len(rows)==14 and all(q['inside'] for q in rows)
    y=d.y
    d.rectangle(L,y,SPAN,260,ALT)
    start=L+133
    right=L+337
    width=122
    d.text(L+13,y+10,'Scene and test',8.5,BOLD,INK)
    for x,label in [(start,'Distance'),(right,'Start time')]:
        d.text(x,y+10,label,8.5,BOLD,INK)
    for x,limit in [(start,'250 m'),(right,'2 s')]:
        d.text(x+width,y+10,limit,8.5,BOLD,MUTED,'right')
        d.rule(x+width,y+25,x+width,y+249,MUTED,.7)
    alt=[]
    for i,r in enumerate(rows):
        label=str(r['seed'])+'    '+('Drift' if r['key']=='drift' else 'Pair')+'   '+('%g%%'%(r['budget']/100))
        z=y+33+i*16
        c=ACCENT if r['planted_fit'] else WARN
        d.text(L+13,z-4,label,8.3,BOLD,INK)
        for x,value,max_value,txt in [(start,r['metres'],250,str(r['metres'])+' m'),
                                      (right,r['milliseconds'],2000,'%.3f s'%(r['milliseconds']/1000))]:
            u=x+width*value/max_value
            d.rule(x,z,x+width,z,LINE,1)
            d.rule(x,z,u,z,c,1.6)
            if r['planted_fit']:dot(d,u,z,3.3,c)
            else:d.rectangle(u-3,z-3,6,6,c)
            d.text(x+width+8,z-4,txt,8.4,BOLD,INK)
        alt.append(label.replace('    ',' ').replace('   ',' ')+
                   ' %d m and %d ms. '%(r['metres'],r['milliseconds'])+
                   ('Planted fit.' if r['planted_fit'] else 'Planted point incompatible.'))
    d.y+=269
    d.md+=['**Figure 10.** Upper bounds on distance and clock error for each proposed centre with a common origin. '+
           ' '.join(alt),'']


def traffic_day(d,summary):
    """Each of 32 cells is a complete, non-overlapping window."""
    rows=[a for a in summary['windows'] if a['delay']==6]
    assert len(rows)==32
    start=L+108
    step=12.35
    y=d.y
    d.rectangle(L,y,SPAN,121,ALT)
    for i in range(0,32,4):
        d.text(start+i*step,y+10,f'{i*45//60:02d} h',8.4,BOLD,MUTED)
    for i,(label,key) in enumerate([('Eligible','eligible'),('Usable','usable'),
                                    ('Could answer','answers'),('Within 1 km','km')]):
        top=y+29+20*i
        d.text(L+10,top+3,label,9.1,BOLD,INK)
        for j,row in enumerate(rows):
            x=start+j*step
            v=row['policies']['all']['eligible'] if not i else row['forecast'][key]
            d.rectangle(x,top,step-1.7,15,('#C3CED3' if not v else [MUTED,INK,ACCENT,WARN][i]))
            if v:d.text(x+(step-1.7)*.5,top+4,str(v) if i<2 else '+',7.55,BOLD,WHITE,'center')
    d.y+=130
    d.md+=['**Figure 11.** Eligible, usable, any accepted combination and accepted within 1 km, chronologically at six seconds of delay. The four answerable windows are G08, G20, G28 and G32. Only G08 and G32 have a close answer.','']

def balanced(d,h):
    """Joint count histogram under the balanced assignment comparison."""
    data=h['answers']
    counts=[int(s) for s in data['counts'][:9]]
    y=d.y
    d.rectangle(L,y,SPAN,171,ALT)
    x=L+54
    for k in (0,10,20,30):
        at=y+125-k*3
        d.text(x-12,at-3,str(k)+'%',8,BOLD,MUTED,'right')
        d.rule(x,at,R-16,at,LINE,.6)
    for j,n in enumerate(counts):
        fraction=100*n/int(data['n'])
        centre=x+25+49*j
        height=3*fraction
        colour=WARN if j==data['observed'] else ACCENT
        d.rectangle(centre-15,y+125-height,30,height,colour)
        label_y=y+113-height
        if min(abs(label_y+3-(y+125-k*3)) for k in (0,10,20,30))<5:label_y-=8
        d.rectangle(centre-20,label_y-1,40,11,ALT)
        d.text(centre,label_y,f'{fraction:.2f}%',8.1,BOLD,colour,'center')
        d.text(centre,y+131,str(j),9,BOLD,INK,'center')
    d.text(x+220,y+151,'Windows with at least one accepted subset',9,BOLD,INK,'center')
    d.y+=179
    d.md+=['**Figure 12.** Fraction of balanced schedules by number of windows with an accepted subset, in order from zero through eight. '+
           ', '.join(f'{100*n/int(data["n"]):.2f}%' for n in counts)+'. The original allocation had four.','']
