"""Check generated flyovers with integer arithmetic and rational bounds.

The floating-point search is untrusted. Reconstruct complete partitions
from the root. Check every discarded leaf using at most two observations
per rejected path and speed. See docs/projection-design.md.
"""
from __future__ import annotations

from collections import Counter
from fractions import Fraction
from hashlib import sha256
import json
from math import isfinite,isqrt,hypot
from pathlib import Path
import subprocess
import argparse

ROOT=Path(__file__).resolve().parents[1]
RESULTS=ROOT/'results'
SPEEDS=(333,340,347)
L=2**24       # Physical space and clock grid for split planes.
G=2**30       # Nominal line coefficients.
F=10**12      # Factor bounds at this scale.
GUARD=10**5   # 1e-7, independent of square-root rounding.
EXTENT=131072*L
SCALE=128*G*G
WORLD=(0,0,0,10000*L,10000*L,30*L)
PLANE=(0,EXTENT//2,EXTENT,EXTENT//2)
MAX=1000000
EXPECTED='1d6ee4146069285a7f40478f1cb7acaf04b083b86ab5d858d81b4a3fcd35da8b'
LEDGER='projection.json'
BUNDLE='projection-proofs.json'


def check(ok,why='Invalid projection proof'):
    if not ok:
        raise ValueError(why)


def exact(x):
    check(type(x) in (int,float) and isfinite(x))
    return Fraction(x)


def fingerprint(value):
    raw=json.dumps(value,sort_keys=True,allow_nan=False,separators=(',',':')).encode()
    return sha256(raw).hexdigest()


def measures(samples):
    times=[]
    values=[]
    for a in samples:
        check(set(a)=={'i','hz'})
        i=a['i']
        check(type(i) is int and 0<=i<480)
        times.append((2*i+3)*(L//8))
        values.append(exact(a['hz']))
    check(24<=len(times)<=480 and times==sorted(set(times)) and min(values)>0)
    den=max(f.denominator for f in values)
    pitch=[v*den for v in values]
    check(all(p.denominator==1 for p in pitch))
    return times,[v.numerator for v in pitch]


class PathBound:
    """One nominal line and speed. Time spans and errors use rationals."""
    def __init__(self,track,nominal,measured):
        check(len(nominal)==5 and all(type(v) is int for v in nominal))
        self.a,self.b,height,self.u,self.v=nominal
        u,v=self.u,self.v
        self.m=m=u*u+v*v
        self.height_term=m*(height*L)**2
        check(0<m<(220*G)**2 and height>=800*G)
        self.times,self.f=measured
        self.shift=[m*t for t in self.times]
        self.track=[tuple(map(exact,a)) for a in track]
        check(len(self.track)>=2)
        A,B,H,U,V=[Fraction(v,G) for v in nominal]
        for (t,x,y,z),(s,e,n,h) in zip(self.track,self.track[1:]):
            check(0<s-t<=40 and h==z and h>=800,'Broken track or unsupported height')
            dx,dy=(e-x)/(s-t),(n-y)/(s-t)
            check(dx*dx+dy*dy<220**2)
            check((abs(U-dx)+abs(V-dy))*10**8<=1,'Nominal velocity error')
            delta=abs(x-t*dx-A)+abs(y-t*dy-B)+abs(z-H)
            check(delta*10**7<=1,'Nominal line position error')
        z1,z2,a,b=self.project(WORLD)
        check(-EXTENT*SCALE<=z1<=z2<=EXTENT*SCALE and 0<=a<=b<=EXTENT*SCALE,
              'Projection does not cover the domain')

    def project(self,box):
        x,y,t,h,k,w=box
        dx=self.a*L-G*x
        dy=self.b*L-G*y
        z=self.u*dx+self.v*dy+self.m*t
        q=abs(self.u*dy-self.v*dx)
        dz=G*(abs(self.u)*h+abs(self.v)*k)+self.m*w
        dq=G*(abs(self.v)*h+abs(self.u)*k)
        return z-dz,z+dz,max(0,q-dq),q+dq

    def supported(self,p,c):
        x,y,b=map(lambda a:Fraction(a,L),p)
        for first,idx in ((True,0),(False,-1)):
            t,a,d,h=self.track[idx]
            delta=Fraction(self.times[idx],L)+b-t
            r2=(a-x)**2+(d-y)**2+h*h
            if first:
                check(delta>=0 and (c*delta)**2>=r2,'Before first supported arrival')
            else:
                check(delta<=0 or (c*delta)**2<=r2,'After last supported arrival')


class SpeedBound:
    def __init__(self,path,c):
        self.path=path
        self.c=c
        self.c2=(G*c)**2
        self.d=self.c2-path.m
        self.mf=path.m*F*F
        check(2*self.d>self.c2)

    def factor(self,x,q,upper):
        # Enclose the signed square root to one integer unit on either
        # side. The guard accounts separately for line approximation.
        xx=x*x
        r=isqrt((self.mf*xx)//(self.c2*xx+self.d*(q*q+self.path.height_term)))
        if x<0:r=-r-1
        if upper:return (self.c2*(F-r)+self.d-1)//self.d+GUARD
        return (self.c2*(F-r-1))//self.d-GUARD

    def hi(self,a,index):
        x=a[0]+self.path.shift[index]
        return self.factor(x,a[2] if x<0 else a[3],True)

    def lo(self,a,index):
        x=a[1]+self.path.shift[index]
        return self.factor(x,a[2] if x>0 else a[3],False)

    def reject(self,a,code,budget):
        i,j=divmod(code-1,512)
        f=self.path.f
        check(0<=i<len(f) and 0<=j<len(f),'Unknown observation')
        high=self.hi(a,i)
        low=self.lo(a,j)
        if i==j:
            check(high*193<100*F or low*20>31*F,'Invalid frequency screen')
        else:
            check(f[i]*low*(10000-budget)>f[j]*high*(10000+budget),
                  'Insufficient pitch contrast')

    def witness(self,p,budget):
        self.path.supported(p,self.c)
        a=self.path.project((*p,0,0,0))
        maximum,minimum=(0,1),(1,0)
        for i,f in enumerate(self.path.f):
            low,high=self.lo(a,i),self.hi(a,i)
            check(low*193>100*F and high*20<31*F and high>=low,'Pitch outside screen')
            if f*maximum[1]>low*maximum[0]:maximum=f,low
            if f*minimum[1]<high*minimum[0]:minimum=f,high
        check(maximum[0]*minimum[1]*(10000-budget)<=minimum[0]*maximum[1]*(10000+budget),
              'Witness cannot guarantee permitted pitch')


def models(inputs,lines):
    check(len(inputs)==len(lines))
    paths=[]
    for item,n in zip(inputs,lines,strict=True):
        check(set(item)=={'points','tracks'} and len(item['tracks'])==len(n) and len(n) in (1,2))
        observed=measures(item['points'])
        row=[]
        for raw,nominal in zip(item['tracks'],n,strict=True):
            path=PathBound(raw,nominal,observed)
            row.extend(SpeedBound(path,c) for c in SPEEDS)
        paths.append(row)
    return paths


def vector(a,n):
    check(type(a) is list and len(a)==n and all(type(x) is int for x in a))
    return tuple(a)


def inside(box,centre):
    x,y,t,h,k,w=box
    u,v,s=centre
    return ((abs(x-u)+h)**2+(abs(y-v)+k)**2<=(250*L)**2 and abs(t-s)+w<=2*L)


def split(b,k):
    d=len(b)//2
    check(0<=k<d and b[d+k]>0 and b[d+k]%2==0,'Invalid partition')
    left=list(b)
    left[d+k]//=2
    right=left[:]
    left[k]-=left[d+k]
    right[k]+=left[d+k]
    return tuple(left),tuple(right)


def independent_arrivals(model,position):
    """An extra floating-point test, separate from the integer proof.

    Invert emission time by bisection on actual segments. Compare the
    direct physical Doppler formula with every claimed factor interval.
    """
    p=model.path
    c=model.c
    x,y,t=(v/L for v in position)
    bounds=p.project((*position,0,0,0))
    vertices=[[float(a) for a in q] for q in p.track]
    arrivals=[s+hypot(u-x,v-y,h)/c for s,u,v,h in vertices]
    j=0
    for i,stamp in enumerate(p.times):
        clock=stamp/L+t
        while j+2<len(vertices) and clock>arrivals[j+1]:
            j+=1
        check(arrivals[j]-1e-10<=clock<=arrivals[j+1]+1e-10)
        s,u,v,h=vertices[j]
        end,e,n,_=vertices[j+1]
        dx,dy=(e-u)/(end-s),(n-v)/(end-s)
        def receiver_delta(when):
            return u-x+dx*(when-s),v-y+dy*(when-s)
        left,right=s,end
        for _ in range(50):
            mid=(left+right)/2
            if mid+hypot(*receiver_delta(mid),h)/c>clock:right=mid
            else:left=mid
        rx,ry=receiver_delta((left+right)/2)
        radial=(dx*rx+dy*ry)/hypot(rx,ry,h)
        observed=c/(c+radial)
        check(model.lo(bounds,i)/F<=observed<=model.hi(bounds,i)/F,'Direct arrival disagreement')


def separated(points):
    """Exact tests for a diametral conflict or an acute circumcircle."""
    check(2<=len(points)<=3)
    if max(p[2] for p in points)-min(p[2] for p in points)>4*L:return True
    sides=sorted((x-u)**2+(y-v)**2 for i,(x,y,_) in enumerate(points)
                 for u,v,_ in points[:i])
    if sides[-1]>(500*L)**2:return True
    if len(points)==2 or sides[0]+sides[1]<=sides[2]:return False
    (x,y,_),(u,v,_),(a,b,_)=points
    cross=(x-a)*(v-b)-(y-b)*(u-a)
    return sides[0]*sides[1]*sides[2]>4*cross**2*(250*L)**2


def physical(example,paths,budget):
    p=vector(example['point'],3)
    check(all(abs(x)<=v for x,v in zip(p,WORLD[3:],strict=True)))
    check(set(example)=={'point','hypotheses'})
    for row,i in zip(paths,vector(example['hypotheses'],len(paths)),strict=True):
        check(0<=i<len(row))
        row[i].witness(p,budget)
        independent_arrivals(row[i],p)
    return p


class Partition:
    def __init__(self,paths,budget):
        self.paths=paths
        self.budget=budget
        self.planes=self.volume=self.rejects=self.inside=self.screens=0
        self.depth=0
        self.spans=set()

    def cover(self,tree,model=None,remaining=None,centre=None):
        check(type(tree) is list and 1<=len(tree)<=7*MAX and all(type(x) is int for x in tree))
        boxes=[PLANE if model else WORLD]
        i=0
        depth=0
        def take():
            nonlocal i
            check(i<len(tree),'Missing branch')
            i+=1
            return tree[i-1]
        def cut(p,a,code):
            p.reject(a,code,self.budget)
            self.rejects+=1
            u,v=divmod(code-1,512)
            self.spans.add(abs(p.path.times[u]-p.path.times[v]))
            self.screens+=int(u==v)
        while boxes:
            check(depth<=90 and self.planes+self.volume+len(boxes)<=MAX,'Proof limit exceeded')
            self.depth=max(self.depth,depth)
            children=[]
            for box in boxes:
                if model:self.planes+=1
                else:self.volume+=1
                code=take()
                if code<0:
                    children.extend(split(box,-1-code))
                elif model:
                    x,y,h,k=box
                    a=tuple(v*SCALE for v in (x-h,x+h,y-k,y+k))
                    cut(model,a,code)
                elif code==0:
                    check(centre and inside(box,centre),'Outside proposed cover')
                    self.inside+=1
                else:
                    check(1<=code<=len(remaining),'Unknown pass')
                    for p in remaining[code-1]:
                        cut(p,p.path.project(box),take())
            depth+=1
            boxes=children
        check(i==len(tree),'Unused instructions')

    def verify(self,proof):
        state=proof['state']
        check(state in ('empty','bounded','apart'))
        keys={'lines','state','planes'}
        if state=='apart':
            check(not proof['planes'])
            check(2<=len(proof['examples'])<=3)
            check(separated([physical(v,self.paths,self.budget) for v in proof['examples']]),
                  'The proposed fits allow a common answer')
            keys.add('examples')
        else:
            centre=None
            if state=='bounded':
                centre=vector(proof['centre'],3)
                check(len(proof['examples'])==1)
                p=physical(proof['examples'][0],self.paths,self.budget)
                check(inside((*p,0,0,0),centre))
                keys.update(('centre','examples'))
            check(len(proof['planes'])<=len(self.paths))
            remaining=[row[:] for row in self.paths]
            for j,trees in enumerate(proof['planes']):
                remaining[j]=[]
                for p,t in zip(self.paths[j],trees,strict=True):
                    if t is None:remaining[j].append(p)
                    else:self.cover(t,model=p)
            self.cover(proof['tree'],remaining=remaining,centre=centre)
            keys.add('tree')
        check(set(proof)==keys,'Unexpected proof fields')
        how=('separation' if state=='apart' else 'cover' if state=='bounded' else
             'projection' if self.volume==1 else 'joint')
        witnesses=len(proof.get('examples',[]))
        frames=witnesses*sum(len(row[0].path.f) for row in self.paths)
        return dict(state=state,method=how,planes=self.planes,volume=self.volume,depth=self.depth,
                    witnesses=witnesses,frames=frames,
                    contrasts=self.rejects-self.screens,screens=self.screens,contained=self.inside,
                    distinct_spans=len(self.spans),
                    shortest=min(self.spans)//(L//4) if self.spans else None,
                    longest=max(self.spans)//(L//4) if self.spans else None)


def signed_input(row):
    return fingerprint([row[k] for k in ('seed','key','budget','passes')])


def too_early(passage):
    # A convex norm along a segment cannot exceed its endpoint maximum.
    times,_=measures(passage['points'])
    earliest=Fraction(times[0],L)-30
    for track in passage['tracks']:
        check(len(track)>=2)
        last=max(exact(r[0]) for r in track)
        check(last<earliest)
        for _,a,b,h in track:
            dx,dy,dz=abs(exact(a))+10000,abs(exact(b))+10000,exact(h)
            check((min(SPEEDS)*(earliest-last))**2>dx*dx+dy*dy+dz*dz,
                  'Trajectory might have time support')


def accept(row,expected):
    """Bind the whole input and condition to a separate reference."""
    check(set(row)=={'seed','key','budget','passes','proof'})
    check(signed_input(row)==expected,'Changed condition or signal')
    budget=row['budget']
    check(type(budget) is int and 0<=budget<=500)
    check(row['key'] in ('first','both','drift','swapped','late','omitted'))
    check(len(row['passes'])==(1 if row['key']=='first' else 2))
    for j,passage in enumerate(row['passes']):
        check(len(passage['tracks'])==(1 if j==1 and row['key']=='omitted' else 2))
    proof=row['proof']
    if proof['state']=='open':
        check(set(proof)=={'state','cause'})
        return {'state':'open'}
    if row['key']=='late':
        check(proof=={'state':'empty','before':1})
        too_early(row['passes'][1])
        return dict(state='empty',method='timing')
    return Partition(models(row['passes'],proof['lines']),budget).verify(proof)


def bind(original,row):
    check(all(type(row[k]) is type(original[k]) and row[k]==original[k]
              for k in ('seed','key','budget')),'Unexpected case, order or pitch limit')


def external(solve):
    """Regenerate from the checked-in simulation. No external inputs."""
    cmd=['node','tools/projection.cjs']
    if not solve:cmd.append('--inputs')
    with subprocess.Popen(cmd,cwd=ROOT,stdout=subprocess.PIPE) as child:
        try:
            for i,raw in enumerate(child.stdout,1):
                yield json.loads(raw)
                if i%20==0:print('Replayed',i,'of 480',flush=True)
        finally:
            child.stdout.close()
            if child.poll() is None:child.wait()
        check(child.returncode==0,'Failed to generate comparisons')


def encoded(rows):
    """The only input to this encoder is simulated by tools/projection.cjs."""
    bank=[]
    index={}
    cases=[]
    for row in rows:
        refs=[]
        for p in row['passes']:
            h=fingerprint(p)
            if h not in index:
                index[h]=len(bank)
                bank.append(p)
            refs.append(index[h])
        cases.append({**{k:row[k] for k in ('seed','key','budget','proof')},'inputs':refs})
    return {'model':'Skyharmonic / generated trajectories and pitch samples only / v1',
            'signals':bank,'cases':cases}


def decoded(bundle):
    check(set(bundle)=={'model','signals','cases'} and bundle['model']==encoded([])['model'])
    check(len(bundle['cases'])==480)
    bank=bundle['signals']
    ids=set()
    for row in bundle['cases']:
        check(set(row)=={'seed','key','budget','inputs','proof'})
        refs=row['inputs']
        check(all(type(i) is int and 0<=i<len(bank) for i in refs))
        ids.update(refs)
        yield {**{k:row[k] for k in ('seed','key','budget','proof')},'passes':[bank[i] for i in refs]}
    check(len(ids)==len(bank),'Unexpected generated signal')


def analyze(rows,reference,prior):
    results=[]
    for row,h,previous in zip(rows,reference,prior,strict=True):
        bind(previous,row)
        detail=accept(row,h)
        check(previous['state'] in ('open',detail['state']) or detail['state']=='open',
              'Conflict with earlier decision')
        r={k:row[k] for k in ('seed','key','budget')}
        results.append(dict(**r,original=previous['state'],input_hash=h,
                            proof_hash=fingerprint(row['proof']),**detail))
    return results


def summarize(rows):
    def counts(items):
        return {v:sum(r['state']==v for r in items) for v in ('bounded','apart','empty','open')}
    changed=[r for r in rows if r['original']=='open']
    fields=('planes','volume','contrasts','screens','contained','witnesses','frames')
    def metrics(items):
        return {name:sum(r.get(name,0) for r in items) for name in fields}
    def display(r):
        return {k:r[k] for k in ('seed','key','budget','state','original','planes','volume','contrasts',
                'screens','contained','witnesses','frames','method','depth') if k in r}
    return dict(n=len(rows),original=dict(Counter(r['original'] for r in rows)),
                total=counts(rows),was_open=counts(changed),
                methods=dict(Counter(r.get('method','open') for r in rows)),
                work=metrics(rows),open_work=metrics(changed),rows=[display(r) for r in rows],
                conditions={k:counts([r for r in rows if r['key']==k]) for k in
                            ('first','both','drift','omitted','swapped','late')})


def files():
    prior=json.loads((RESULTS/'continuous.json').read_bytes())
    return set(prior['inputs'])|{'results/continuous.json','docs/projection-design.md',
             'docs/projection-replay.md','docs/projection-math.md','tools/projection.cjs'}


def file_hashes():
    return {s:sha256((ROOT/s).read_bytes()).hexdigest() for s in sorted(files())}


def verify(folder=RESULTS,*,mode='summary'):
    """In summary mode check public digests and the complete ordered count."""
    check(mode in ('summary','proofs','inputs','solve'))
    raw=(folder/LEDGER).read_bytes()
    check(sha256(raw).hexdigest()==EXPECTED,'Changed projection summary')
    ledger=json.loads(raw)
    check(ledger['files']==file_hashes(),'Projection inputs changed')
    bundle=(folder/BUNDLE).read_bytes()
    check(ledger['bundle']==sha256(bundle).hexdigest(),'Changed proof instructions')
    original=json.loads((RESULTS/'continuous.json').read_bytes())['rows']
    rows=ledger['rows']
    check(len(rows)==len(original)==480)
    for r,p in zip(rows,original,strict=True):
        bind(p,r)
        check(r['original']==p['state'] and (p['state'] in ('open',r['state']) or r['state']=='open'))
    if mode!='summary':
        rebuilt=list(decoded(json.loads(bundle)))
        check(len(rebuilt)==len(rows))
        reference=[v['input_hash'] for v in rows]
        check(analyze(rebuilt,reference,original)==rows,'Proof or checked outcome changed')
        if mode in ('inputs','solve'):
            for old,new in zip(rebuilt,external(mode=='solve'),strict=True):
                bind(old,new)
                check(signed_input(old)==signed_input(new),'Generated measurements changed')
                if mode=='solve':
                    check(fingerprint(old['proof'])==fingerprint(new['proof']),'Proposed proof changed')
    return summarize(rows)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_mutually_exclusive_group()
    group.add_argument('--inputs',action='store_true',help='Also regenerate every signal and trajectory.')
    group.add_argument('--solve',action='store_true',help='Also repeat the full numerical search.')
    args=parser.parse_args()
    mode='solve' if args.solve else 'inputs' if args.inputs else 'proofs'
    result=verify(mode=mode)
    result.pop('rows')
    print(json.dumps(result,indent=2))
    print('Checked',result['n'],'simulations and',result['work']['frames'],'witness frames ·',mode)


if __name__=='__main__':
    main()
