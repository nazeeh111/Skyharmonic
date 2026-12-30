"""Recount all anonymous clock decisions and check their sealed input set."""
from __future__ import annotations

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from statistics import median

ROOT=Path(__file__).resolve().parents[1]
EXPECTED='53a394ae2e5341aaf160c63b0f92e7db12820e9e3347294d6f537661387e0f29'
SOURCES={'docs/tolerance-design.md','docs/tolerance-math.md','docs/reach-design.md',
         'tools/tolerance.cjs','tools/tolerance-inputs.cjs','tools/engine.cjs','tools/reach.cjs',
         'tools/turning-scenes.cjs','web/inference.js','web/library.js','web/map.js',
         'web/scan.js','web/compute.js','web/reach.js','web/tolerance.js'}
ARMS=('two','three','absent','exchange','fault')
SCALE=10**9


def require(ok):
    if not ok:raise ValueError('Invalid clock comparison or unverified prediction record')


def valid_hash(text):
    return isinstance(text,str) and len(text)==64 and all(c in '0123456789abcdef' for c in text)


def integer(v,lo,hi):
    return type(v) is int and lo<=v<=hi


def check_share(record,i,n):
    require(isinstance(record,list) and len(record)==4)
    w,drop,bias,kept=record
    require(integer(w,0,round(SCALE/max(1,(i+3)//4))))
    require(type(kept) is bool and (w>=SCALE//2 if kept else w<=SCALE//2))
    if drop is None:
        require(bias is None and w==0)
    else:
        require(integer(drop,0,n))
        radius=max(0,i-1)
        require(integer(bias,-radius,radius) and (bias+radius)%2==0)


def check_error(err):
    require(isinstance(err,list) and len(err)==4)
    cm,ms,nominal,adverse=err
    require(integer(cm,0,3_000_000) and integer(ms,0,60_000))
    require(nominal is (cm<=25000 and ms<=2000))
    require(adverse is (cm<=25000 and ms<=500))


def check_row(name,row):
    n=2 if name=='two' else 3
    if row['decision']!='answer':
        require(set(row)=={'decision'} and row['decision'] in ['conflict']+['pass'+str(i+1) for i in range(n)])
        return
    require(set(row)=={'decision','weights','retained','errors'})
    curve=row['weights']
    require(isinstance(curve,list) and len(curve)==13)
    ready=row['retained'] is not None
    for i,pair in enumerate(curve):
        require(isinstance(pair,list) and len(pair)==2)
        check_share(pair[0],i,0)
        if not i:require(pair[0][0]>0)
        if ready:
            check_share(pair[1],i,n)
            require(pair[1][0]<=pair[0][0] and (not pair[1][3] or pair[0][3]))
        else:require(pair[1] is None)
        if i:
            for k in range(1+int(ready)):
                prev=curve[i-1][k]
                require(pair[k][0]<=prev[0] and (not pair[k][3] or prev[3]))
    joint=ready and curve[3][1][1] is not None
    if ready:
        ret=row['retained']
        target=curve[3][1][0]
        require(isinstance(ret,list) and len(ret)==4)
        require(all(integer(v,0,target) for v in ret[:3]))
        require(ret[3]==(target if joint else None))
    if name not in ('two','three'):
        require(row['errors'] is None)
    else:
        err=row['errors']
        require(isinstance(err,list) and len(err)==4)
        for exists,q in zip((True,True,ready,joint),err,strict=True):
            if exists:check_error(q)
            else:require(q is None)


def summarize(name,rows):
    values=[a['arms'][name] for a in rows]
    counts=Counter(v['decision'] for v in values)
    yes=[v for v in values if v['decision']=='answer']
    available=[a for a in yes if a['retained'] is not None]
    common=[a for a in available if a['retained'][3] is not None]
    result={'counts':dict(counts),'answers':len(yes),'tests':len(available),'common':len(common)}
    for k,group,label in [(0,yes,'full'),(1,available,'both')]:
        result[label]=[sum(a['weights'][i][k][3] for a in group) for i in range(13)]
        result[label+'_positive']=[sum(a['weights'][i][k][1] is not None for a in group) for i in range(13)]
    result['better']=[sum(r['retained'][3]>r['retained'][i] for r in common) for i in range(3)]
    if name in ('two','three'):
        result['hits']=[[sum(r['errors'][j][k] for r in common) for k in (2,3)] for j in range(4)]
        result['medians']=[round(median(r['retained'][j] for r in common)) if common else None for j in range(4)]
        selected=[a for a in available if a['weights'][3][1][3]]
        result['subset']=[sum(r['errors'][3][k] for r in selected) for k in (2,3)]
        result['all_grid']=[sum(r['errors'][0][k] for r in yes) for k in (2,3)]
        result['pairs']=dict(Counter(('hit' if a['errors'][0][3] else 'miss')+'-'+
                                     ('hit' if a['errors'][3][3] else 'miss') for a in common))
    return result


def recount(data):
    require(set(data)=={'files','seal','entries','rows'} and set(data['files'])==SOURCES)
    for key,digest in data['files'].items():
        require(sha256((ROOT/key).read_bytes()).hexdigest()==digest)
    lock={'files':data['files'],'entries':data['entries']}
    require(sha256((json.dumps(lock,separators=(',',':'))+'\n').encode()).hexdigest()==data['seal'])
    rows=data['rows']
    require(len(rows)==len(data['entries'])==64)
    for i,(row,(seed,digest)) in enumerate(zip(rows,data['entries'],strict=True)):
        require(seed==31201+i and valid_hash(digest))
        require(set(row)=={'seed','donor','arms'} and row['seed']==seed and row['donor']==31201+(i+1)%64)
        arms=row['arms']
        require(set(arms)==set(ARMS))
        for name,q in arms.items():check_row(name,q)
        require(len({a['decision']=='pass1' for a in arms.values()})==1)
        two,three=arms['two']['decision'],arms['three']['decision']
        require((two=='pass2')==(three=='pass2'))
        if three=='answer':require(two=='answer')
    return {'arms':{name:summarize(name,rows) for name in ARMS},
            'rows':rows,'seal':data['seal'],'scheduled':len(rows)*len(ARMS)}


def verify():
    raw=(ROOT/'results/tolerance.json').read_bytes()
    require(sha256(raw).hexdigest()==EXPECTED)
    return recount(json.loads(raw))


if __name__=='__main__':
    q=verify()
    print('Verified',q['scheduled'],'scheduled comparisons and 13 bounds per answer.')
    for k,a in q['arms'].items():
        print(k,a['answers'],'answers of 64,',a['tests'],'deletion tests,',a['both'][3],'kept half at ±1.5 s')
    print('Common three-pass cases, nominal and worst-case hits by method',q['arms']['three']['hits'])
