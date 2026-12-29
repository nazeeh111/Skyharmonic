"""A small deterministic typesetter for the paper and its text companion.

All plots use public summaries, a generated illustration or the mathematical
motion model. No recording or site data are read by this module.
"""
from __future__ import annotations

import os
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.lib.utils import ImageReader
from PIL import Image

INK='#102B38'
BODY='#203C46'
ACCENT='#056B65'
MUTED='#506775'
LIGHT='#E9F4F1'
LINE='#C5D8D7'
ALT='#F4F7F8'
WARN='#904819'
WARM='#FDF3E8'
SANS='Helvetica'
BOLD='Helvetica-Bold'
SERIF='Times-Bold'
MONO='Courier'
WIDTH,HEIGHT=612,792
L,R=49,563
SPAN=R-L
TOP=66
LIMIT=731

def fmt(x,decimals=0):
    return '—' if x is None else f'{x:,.{decimals}f}'


def per(x,n=1):
    return '—' if x is None else fmt(100*x,n)+'%'


def wrap(text,width,face,size):
    lines=[]
    partial=''
    for word in str(text).split():
        full=partial+' '+word if partial else word
        if partial and stringWidth(full,face,size)>width:
            lines.append(partial)
            partial=word
        else:partial=full
    if partial:lines.append(partial)
    return lines


class Paper:
    def __init__(self,dest,edition):
        # Fix the document timestamp to the archive review date for reproducible builds.
        os.environ['SOURCE_DATE_EPOCH']='1798502400'
        self.pdf=Canvas(str(dest),pagesize=(WIDTH,HEIGHT),invariant=1,pageCompression=1)
        self.pdf.setTitle('Skyharmonic | What does an aircraft sound add to a traffic record?')
        self.pdf.setSubject('Civil ADS-B, acoustic association, uncertainty and selective replay')
        self.pdf.setAuthor('Skyharmonic research project')
        self.pdf.setCreator('Skyharmonic, reproducible manuscript source')
        self.edition=edition
        self.n=0
        self.start=0
        self.prefix=''
        self.next_part=None
        self.log=[]
        self.md=[]
        self.warn=[]

    def begin_part(self,name,prefix=''):
        self.next_part=(name,prefix)

    def text(self,x,top,text,size=10,face=SANS,colour=BODY,align='left',width=None):
        value=str(text)
        self.pdf.setFillColor(HexColor(colour))
        width0=stringWidth(value,face,size)
        if width is not None and width0>width+.01:
            size*=width/width0
            if size<7.25:self.warn.append((self.n,'small text',round(size,1),value[:50]))
        self.pdf.setFont(face,size)
        put={'left':self.pdf.drawString,'right':self.pdf.drawRightString,'center':self.pdf.drawCentredString}[align]
        put(x,HEIGHT-top-size*.78,value)

    def rectangle(self,x,y,w,h,fill):
        self.pdf.setFillColor(HexColor(fill))
        self.pdf.rect(x,HEIGHT-y-h,w,h,stroke=0,fill=1)

    def rule(self,x,y,x2,y2,colour=LINE,weight=.7):
        self.pdf.setStrokeColor(HexColor(colour))
        self.pdf.setLineWidth(weight)
        self.pdf.line(x,HEIGHT-y,x2,HEIGHT-y2)

    def logo(self):
        for j,offset in enumerate([0,5,10]):
            self.rule(L+offset,36,L+offset+4,29,ACCENT,1.45)
            self.rule(L+offset+4,29,L+offset+7,33,ACCENT,1.45)
            self.rule(L+offset+7,33,L+offset+12,24,ACCENT,1.45)

    def close_page(self):
        bottom=round(self.y,1)
        self.log.append((self.n,bottom))
        if bottom>LIMIT:self.warn.append((self.n,'overflow',round(self.y-LIMIT,1)))
        self.rule(L,745,R,745)
        self.text(L,755,'SKYHARMONIC     /     '+self.edition.upper(),8,BOLD,MUTED)
        self.text(R,754,self.prefix+str(self.n-self.start).zfill(2),9.2,BOLD,ACCENT,'right')
        self.pdf.showPage()

    def page(self,section,title,subtitle=None,cover=False):
        if self.n:self.close_page()
        if self.next_part is not None:
            self.edition,self.prefix=self.next_part
            self.start=self.n
            self.pdf.addPageLabel(self.n,style='D',start=1,prefix=self.prefix or None)
            self.next_part=None
        self.n+=1
        self.pdf.bookmarkPage('page'+str(self.n))
        self.pdf.addOutlineEntry(title,'page'+str(self.n))
        self.logo()
        self.text(L+31,26,'SKYHARMONIC',10,BOLD,INK)
        self.text(R,27,section.upper(),8.5,BOLD,ACCENT,'right')
        self.rule(L,49,R,49,INK,1.)
        self.y=TOP
        sz=33 if cover else 25
        for phrase in wrap(title,SPAN,SERIF,sz):
            self.text(L,self.y,phrase,sz,SERIF,INK)
            self.y+=sz*1.08
        self.y+=8
        self.md+=['#'*(1 if cover else 2)+' '+title,'']
        if subtitle:
            self.para(subtitle,11.4,15.3,MUTED,space=13)
        else:self.y+=3

    def skip(self,x=8):self.y+=x

    def para(self,text,size=10.8,step=14.7,colour=BODY,space=10):
        for ln in wrap(text,SPAN,SANS,size):
            self.text(L,self.y,ln,size,SANS,colour,width=SPAN)
            self.y+=step
        self.y+=space
        self.md+=[text,'']

    def note(self,text):
        self.para(text,9.3,12.4,MUTED,space=10)

    def sub(self,text):
        self.y+=5
        self.text(L,self.y,text,13.4,BOLD,INK,width=SPAN)
        self.y+=20
        self.md+=['### '+text,'']

    def callout(self,head,text,warn=False):
        size=10.6
        lines=wrap(text,SPAN-28,SANS,size)
        height=37+len(lines)*14
        accent= WARN if warn else ACCENT
        self.rectangle(L,self.y,SPAN,height,WARM if warn else LIGHT)
        self.rectangle(L,self.y,2.5,height,accent)
        self.text(L+13,self.y+10,head,11,BOLD,accent,width=SPAN-25)
        for i,line in enumerate(lines):self.text(L+13,self.y+27+i*14,line,size,SANS,BODY)
        self.y+=height+12
        self.md+=['> **'+head+'**','>', '> '+text,'']

    def equation(self,*lines):
        self.rectangle(L,self.y,SPAN,14*len(lines)+16,ALT)
        for i,line in enumerate(lines):self.text(L+12,self.y+9+14*i,line,10,MONO,INK,width=SPAN-24)
        self.y+=14*len(lines)+26
        self.md+=['```',*lines,'```','']

    def table(self,headers,rows,widths,*,size=9.4,step=18,left=(0,),highlight=(),emph=()):
        widths=[SPAN*x/sum(widths) for x in widths]
        pad=5.2
        self.y+=2
        self.md+=['| '+' | '.join(headers)+' |','| '+' | '.join('---' for h in headers)+' |']
        def display(row,is_head=False,mark=False):
            assert len(headers)==len(row)==len(widths)
            x=L
            for i,(word,w) in enumerate(zip(row,widths)):
                align='left' if i in left else 'right'
                at=x+pad if align=='left' else x+w-pad
                face=BOLD if is_head or mark or i in emph else SANS
                c='#FFFFFF' if is_head else ACCENT if mark else BODY
                sz=size if not is_head else min(size,9.)
                self.text(at,self.y+(step-sz)*.5+1,word,sz,face,c,align,width=w-2*pad)
                x+=w
            self.y+=step
        self.rectangle(L,self.y,SPAN,step,INK)
        display(headers,True)
        for i,row in enumerate(rows):
            mark=i in highlight
            if i%2 or mark:self.rectangle(L,self.y,SPAN,step,LIGHT if mark else ALT)
            display(row,mark=mark)
            self.md+=['| '+' | '.join(map(str,row))+' |']
        self.rule(L,self.y,R,self.y)
        self.y+=11
        self.md+=['']

    def link(self,label,url,note=None):
        size=10
        self.text(L,self.y,label,size,BOLD,ACCENT,width=SPAN)
        x2=L+min(stringWidth(label,BOLD,size),SPAN)
        self.pdf.linkURL(url,(L,HEIGHT-self.y-size-2,x2,HEIGHT-self.y+2),relative=0,thickness=0)
        self.md+=['['+label+']('+url+')','']
        self.y+=15
        if note:self.para(note,9.6,12.5,MUTED,space=9)
        else:self.y+=5

    def bars(self,series,*,denom=1,reference=None):
        # Labels, explicit values and a zero baseline avoid color-only encoding.
        origin=L+140
        length=SPAN-200
        top=self.y+3
        self.md+=['| Condition | Rate |','| --- | --- |']
        for i,(name,value,colour) in enumerate(series):
            y=top+i*22
            self.text(L,y,name,9.8,SANS,INK)
            self.rectangle(origin,y+1,length,9,ALT)
            self.rectangle(origin,y+1,length*value/denom,9,colour)
            self.text(R,y,per(value/denom),10,BOLD,colour,'right')
            self.md+=['| '+name+' | '+per(value/denom)+' |']
        bottom=top+(len(series)-1)*22+12
        if reference is not None:
            at=origin+length*reference/denom
            self.pdf.setDash([2,2])
            self.rule(at,top-3,at,bottom+1,INK,.8)
            self.pdf.setDash([])
        self.y=bottom+13
        self.md+=['']

    def region_figure(self,demo):
        side=137
        self.y+=4
        for i,a in enumerate(demo['regions']):
            x=L+31+i*253
            y=self.y
            n=a['n']
            self.rectangle(x,y,side,side,ALT)
            self.rule(x,y+side/2,x+side,y+side/2,LINE)
            self.rule(x+side/2,y,x+side/2,y+side,LINE)
            for k,value in enumerate(a['values']):
                if not value:continue
                c=ACCENT if value>90 else '#46988F' if value>25 else '#81BBB2'
                self.rectangle(x+k%n*side/n,y+side-(k//n+1)*side/n,side/n+.1,side/n+.1,c)
            dx,dy=demo['truth']
            x0=x+dx*side
            y0=y+(1-dy)*side
            self.rule(x0-3,y0,x0+3,y0,INK,1)
            self.rule(x0,y0-3,x0,y0+3,INK,1)
            self.text(x+side/2,y+side+7,'20 km',8.4,BOLD,MUTED,'center')
            self.text(x+side+10,y+45,('One pass','Two passes')[i],10,BOLD,INK)
            self.text(x+side+10,y+63,fmt(a['area'],2)+' km²',10.4,BOLD,ACCENT)
        self.y+=side+27
        self.md+=['Illustrated 90% regions in a synthetic 20 km square. One pass gives '+str(demo['regions'][0]['area'])+
                  ' km². Two passes give '+str(demo['regions'][1]['area'])+' km².','']

    def spectrum(self,demo):
        # Derive the plotted heatmap only from the reproducible synthetic signal.
        nx=demo['times']
        ny=demo['bins']
        rgba=bytearray()
        for i in range(ny-1,-1,-1):
            for j in range(nx):
                q=min(1,demo['z'][i*nx+j]/255)
                rgba.extend([int(14+55*q),int(38+113*q),int(53+117*q)])
        img=Image.frombytes('RGB',(nx,ny),bytes(rgba))
        w=SPAN-39
        h=122
        x=L+34
        y=self.y+4
        self.pdf.drawImage(ImageReader(img),x,HEIGHT-y-h,w,h)
        y_at=lambda f:y+h-h*(f-demo['low'])/(demo['high']-demo['low'])
        for f in [100,150,200,250,300]:
            self.text(x-6,y_at(f)-3.5,str(f),8.7,SANS,MUTED,'right')
        for t in (0,15,30,45,60):
            self.text(x+w*t/60,y+h+5,str(t)+' s',8.7,SANS,MUTED,'center' if 0<t<60 else ('left' if t==0 else 'right'))
        pts=demo['curve']
        for j,(a,b) in enumerate(zip(pts,pts[1:])):
            self.rule(x+(j+.5)*w/nx,y_at(a),x+(j+1.5)*w/nx,y_at(b),'#FFCB6A',1.5)
        self.y+=h+30
        self.md+=['Synthetic spectrogram spanning 100–300 Hz and 0–60 seconds, with the predicted arrival frequency.','']

    def pair_charts(self,data):
        """Vector heatmaps from the introductory synthetic flyover."""
        places,times=data['places'],data['times']
        independent=[(i,j,p*t) for i,p in enumerate(places) for j,t in enumerate(times) if p*t]
        y=self.y+19
        w,h=(SPAN-18)/2,112
        dx,dy=w/len(times),h/len(places)
        panels=[('Independent weights',independent),('Joint weights',data['pairs'])]
        for idx,(name,values) in enumerate(panels):
            x=L+idx*(w+18)
            self.text(x,self.y,name,10.2,BOLD,INK)
            self.text(x+w,self.y,fmt(len(values))+' pairs',9.6,BOLD,ACCENT,'right')
            self.rectangle(x,y,w,h,ALT)
            high=max(v for i,j,v in values)
            for i,j,v in values:
                q=.22+.78*(v/high)**.5
                colour='#'+''.join(f'{round(a+(b-a)*q):02x}' for a,b in
                                    [(234,5),(247,93),(246,87)])
                self.rectangle(x+j*dx,y+i*dy,dx,dy,colour)
            for r,label,align in [(0,str(data['lo'])+' s','left'),(.5,'0 s','center'),(1,'+'+str(data['hi'])+' s','right')]:
                self.text(x+r*w,y+h+5,label,8.7,SANS,MUTED,align)
        self.y=y+h+24
        self.md += [f"Generated flyover. {len(places)} cells by {len(times)} whole seconds. "
                    f"Independent weights fill {len(independent):,} pairs. Joint weights fill "
                    f"{len(data['pairs']):,} pairs along a narrow diagonal.",'']

    def save(self,textfile,strict=True):
        self.close_page()
        self.pdf.save()
        textfile.write_text('\n'.join(self.md).rstrip()+'\n',encoding='utf-8')
        print('Page lower edges',self.log)
        if self.warn:
            print('Layout flags',self.warn)
            if strict:raise ValueError('Manuscript layout needs review')
