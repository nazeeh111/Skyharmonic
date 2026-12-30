"""Verify every possible radius-250 disk footprint on the scoring lattice.

The independent enumeration uses integer sign comparisons only. The browser
tests compare the resulting nine shapes to the actual production footprints.
"""
from __future__ import annotations
from pathlib import Path
import json
import itertools
from hashlib import sha256

ROOT=Path(__file__).resolve().parents[1]


def require(ok):
    if not ok: raise ValueError('Inconsistent place and time check')


def nonpositive(a,b,p,q):
    """Return a+b*sqrt(p/q) <= 0 without floating point arithmetic."""
    require(p>0 and q>0)
    if b==0: return a<=0
    if b<0: return a<=0 or a*a*q<=b*b*p
    return a<0 and a*a*q>=b*b*p


def intersection(i,j):
    # The centre has the form (i,j)/2 + (j,-i)*sqrt((576-25*d)/(100*d)).
    d=i*i+j*j
    require(0<25*d<576)
    mask=set()
    for x,y in itertools.product(range(-4,5),repeat=2):
        # With the origin on the boundary, subtract radius squared.
        a=x*x+y*y-x*i-y*j
        b=2*(y*i-x*j)
        if nonpositive(a,b,576-25*d,100*d):mask.add((x,y))
    require((0,0) in mask and (i,j) in mask)
    return mask


def normal(points):
    left=min(x for x,y in points)
    bottom=min(y for x,y in points)
    return frozenset((x-left,y-bottom) for x,y in points)


def subset(a,b):
    x,y=min(a)
    return any(all((s+i-x,t+j-y) in b for s,t in a) for i,j in b)


def stencil(u,v):
    return {(x,y) for x,y in itertools.product(range(-3,4),repeat=2)
            if (25*x-u)**2+(25*y-v)**2<=3600}


def verify_geometry():
    base=[(0,0)]+[(u*a,v*b) for a in (-1,1) for b in (-1,1) for u,v in ((9,7),(7,9))]
    candidates=[]
    for i,j in itertools.product(range(-4,5),repeat=2):
        if 0<25*(i*i+j*j)<=576: candidates.append(intersection(i,j))
    unique={normal(m) for m in candidates}
    maximal={m for m in unique if not any(len(k)>len(m) and subset(m,k) for k in unique)}
    proposed=[stencil(u,v) for u,v in base]
    require(maximal=={normal(m) for m in proposed})
    require(all(any(subset(a,b) for b in maximal) for a in unique))
    require(sorted(map(len,proposed))==[19]*8+[21])
    require((len(candidates),len(unique),len(maximal))==(68,41,9))
    return [dict(u=u,v=v,points=sorted([list(t) for t in m])) for (u,v),m in zip(base,proposed,strict=True)]


EXPECTED='a953a2766a8ec855c59c24cb42340e1f770bb0b247a79d8d277b35d59224a069'
FILES={'docs/reach-design.md','tools/reach.cjs','tools/engine.cjs','tools/turning-scenes.cjs',
       'web/inference.js','web/map.js','web/library.js','web/compute.js','web/scan.js','web/reach.js'}
GROUPS=('one','b2','b3','removed2','removed3','swapped2','swapped3','slip2','slip3')
BILLION=1_000_000_000


def check_error(e):
    cm,ms,ok=e
    require(type(cm) is int and type(ms) is int and 0<=cm<=3_000_000 and 0<=ms<=60000)
    require(type(ok) is bool and ok==(cm<=25000 and ms<=2000))


def verify_entry(item,name):
    n=1 if name=='one' else int(name[-1])
    if item['decision']!='answer':
        require(set(item)=={'decision'} and item['decision'] in
                ['pass'+str(i+1) for i in range(n)]+(['conflict'] if n>1 else []))
        return
    require(set(item)=={'decision','marginal','full','safe','missing','errors'})
    full,safe,missing=item['full'],item['safe'],item['missing']
    require(missing==sorted(set(missing)) and
            all(n==3 and type(j) is int and 0<=j<n for j in missing))
    marginal=item['marginal']
    require(len(marginal)==2)
    require(all(type(v) is int and 0<=v<=BILLION for v in full+(safe or [])+marginal))
    require(min(marginal)>=full[0]>0)
    if n==1 or missing:
        require(len(full)==1 and safe is None)
    else:
        require(len(full)==len(safe)==n+1)
        require(min(full)<=min(safe)<=safe[0]<=full[0])
    errors=item['errors']
    if name in ('one','b2','b3'):
        first,second,last=errors
        check_error(first)
        check_error(second)
        require((last is None)==(safe is None))
        if last is not None:check_error(last)
    else:require(errors is None)


def recount(data):
    require(set(data)=={'rows','files','seal','entries'} and set(data['files'])==FILES)
    for key,token in data['files'].items():
        require(sha256((ROOT/key).read_bytes()).hexdigest()==token)
    manifest={'files':data['files'],'entries':data['entries']}
    require(sha256((json.dumps(manifest,separators=(',',':'))+'\n').encode()).hexdigest()==data['seal'])
    rows=data['rows']
    require(len(rows)==len(data['entries'])==24)
    for i,(r,(seed,h)) in enumerate(zip(rows,data['entries'],strict=True)):
        require(type(seed) is int and seed==r['seed']==10201+i and r['donor']==10201+(i+1)%24)
        require(len(h)==64 and all(c in '0123456789abcdef' for c in h))
        require(set(r)=={'seed','donor','comparisons'} and set(r['comparisons'])==set(GROUPS))
        entries=r['comparisons']
        for name in GROUPS:verify_entry(entries[name],name)
        for k in ('b','removed','swapped','slip'):
            a,b=entries[k+'2'],entries[k+'3']
            if entries['one']['decision']!='answer':
                require(a['decision']==b['decision']=='pass1')
            if a['decision']=='pass2':require(b['decision']=='pass2')
            if b['decision']=='answer':require((2 in b['missing'])==(a['decision']=='conflict'))
    def count(name):
        records=[r['comparisons'][name] for r in rows]
        answers=[q for q in records if q['decision']=='answer']
        eligible=[r for r in answers if r['safe'] is not None]
        def hit(r,i):return bool(r['errors'] and r['errors'][i] and r['errors'][i][2])
        def above(seq,key,i):
            return [[sum(min(r[key])>=x if key=='safe' else r[key][0]>=x for r in seq),
                     sum((min(r[key])>=x if key=='safe' else r[key][0]>=x) and not hit(r,i) for r in seq)]
                    for x in (500_000_000,900_000_000)]
        return dict(answers=len(answers),robust=len(eligible),
                    hits=[sum(hit(r,j) for r in answers) for j in range(3)],
                    full=above(answers,'full',1),safe=above(eligible,'safe',2))
    summary={name:count(name) for name in GROUPS}
    common=[r['comparisons'] for r in rows if all(r['comparisons'][k].get('safe') for k in ('b2','b3'))]
    def floors(r):return [min(r[k]['safe']) for k in ('b2','b3')]
    changes=[b-a for a,b in map(floors,common)]
    return dict(arms=summary,common=len(changes),more=sum(v>0 for v in changes),less=sum(v<0 for v in changes),
                equal=sum(v==0 for v in changes),seal=data['seal'],rows=rows)


def verify():
    verify_geometry()
    data=(ROOT/'results/reach.json').read_bytes()
    require(sha256(data).hexdigest()==EXPECTED)
    return recount(json.loads(data))


if __name__=='__main__':
    v=verify()
    for name,arm in v['arms'].items():print(name,arm)
    print('Among',v['common'],'shared answers, stronger',v['more'],'weaker',v['less'],'tied',v['equal'])
