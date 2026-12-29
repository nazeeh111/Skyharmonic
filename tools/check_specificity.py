"""Integer assignment checks against a matrix of fixed forecasts and sounds."""
from __future__ import annotations

from hashlib import sha256
from itertools import combinations
import json
import math
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[1]
EXPECTED={'discovery':'6cc474d4f95e5da7472d0b8c30518d6b301cb9a38e226b82fae82e7e085192ea','new':'b7d51f36e8112a63a12129a5c2039840041e7a8db1072bbe9dc3e11b3f6e675a'}
FILES={'docs/specificity-design.md','tools/specificity.cjs','web/signature.js','web/transfer.js',
       'web/inference.js','tools/turning-scenes.cjs','tools/unheard.cjs','tools/engine.cjs',
       'web/compute.js','web/scan.js','web/library.js','web/map.js','results/unheard-turning.json'}
RULES=('marginal','coherent','absolute','log')


def check(ok):
    if not ok:raise ValueError('Invalid assignment comparison')


def scores(cell):
    # Larger is always better. The first two compare against traffic.
    scan,fused,log_scan,log_both=cell
    return (scan-fused,log_both-log_scan,-fused,log_both)


def count_margins(margins):
    return [sum(m>0 for m in margins),sum(m==0 for m in margins),sum(m<0 for m in margins)]


def swaps(matrix,i,j):
    return [a+d-b-c for a,b,c,d in zip(matrix[i][i],matrix[i][j],matrix[j][i],matrix[j][j],strict=True)]


def rank(profile,k):
    best=profile[k]
    return [1+sum(x>best for x in profile),sum(x==best for x in profile)]


def permutation(a):
    """Mean and variance of the sum for a uniform random bijection."""
    n=len(a)
    row=[sum(r) for r in a]
    col=[sum(r) for r in zip(*a,strict=True)]
    total=sum(row)
    # All means are kept as integer numerators on the same n² denominator.
    residual=[[n*n*x-n*row[i]-n*col[j]+total for j,x in enumerate(r)] for i,r in enumerate(a)]
    check(all(not sum(v) for v in residual))
    check(all(not sum(v) for v in zip(*residual,strict=True)))
    v=sum(x*x for line in residual for x in line)
    observed=sum(a[j][j] for j in range(n))
    sigma=math.sqrt(v/(n**4*(n-1)))
    return {'mean_sum':total/n,'observed_sum':observed,'sd_sum':sigma,
            'difference':(observed-total/n)/n/1e6,'sd_mean':sigma/n/1e6}


def aggregate(rows):
    ids=[i for i,r in enumerate(rows) if r['status']=='graded']
    n=len(ids)
    check(n>=3)
    raw=[[rows[i]['columns'][j] for j in ids] for i in ids]
    check(all(v is not None for r in raw for v in r))
    matrix=[[scores(v) for v in r] for r in raw]
    pairs=[(i,j,swaps(matrix,i,j)) for i,j in combinations(range(n),2)]
    fixed=[(i,j,p) for i,j,p in pairs if ids[i]%2==0 and ids[j]==ids[i]+1]
    report={}
    for k,label in enumerate(RULES):
        a=[[cell[k] for cell in r] for r in matrix]
        row_ranks=[rank(r,i) for i,r in enumerate(a)]
        col_ranks=[rank(c,i) for i,c in enumerate(zip(*a,strict=True))]
        margins=[v[k] for _,_,v in pairs]
        observed=count_margins(margins)
        disjoint=count_margins([v[k] for _,_,v in fixed])
        omitted=[count_margins([v[k] for i,j,v in pairs if m not in (i,j)]) for m in range(n)]
        graph=[count_margins([v[k] for i,j,v in pairs if m in (i,j)]) for m in range(n)]
        check([sum(x[j] for x in graph) for j in range(3)]==[2*z for z in observed])
        check([sum(x[j] for x in omitted) for j in range(3)]==[(n-2)*z for z in observed])
        report[label]=dict(all=observed,disjoint=disjoint,omit=omitted,per_case=graph,
                           row_ranks=row_ranks,col_ranks=col_ranks,permutation=permutation(a))
    def value(v):return 2*v[0]+v[1]
    def diff(x):
        return value(report['coherent'][x])-value(report['marginal'][x])
    deltas=[value(c)-value(m) for c,m in zip(report['coherent']['omit'],report['marginal']['omit'],strict=True)]
    # Store comparison margins as signed integer micro-units. Every field
    # needed by the public explorer is a simulated outcome.
    return dict(seeds=[rows[i]['seed'] for i in ids],n=n,attempts=len(rows),pairs=len(pairs),fixed=len(fixed),
                reasons={s:sum(r['status']==s for r in rows) for s in ('anchor','paths','trace')},
                gains=diff('all')/2,drop_range=[min(deltas)/2,max(deltas)/2],
                consistent=bool(diff('all')>0 and min(deltas)>0),
                strict=sum(rows[i]['count']==0 for i in ids),
                methods=report,margins=pairs,matrix=matrix,rotations=[rows[i]['count'] for i in ids])


def recount(data,name):
    check(set(data)=={'files','rows','seal'} and set(data['files'])==FILES)
    for filename,v in data['files'].items():
        check(v==sha256((ROOT/filename).read_bytes()).hexdigest())
    rows=data['rows']
    check(len(rows)==24 and name in ('discovery','new'))
    old=json.loads((ROOT/'results/unheard-turning.json').read_bytes())
    for i,row in enumerate(rows):
        check(set(row)=={'seed','status','forecast','columns','shifts','count','peak'})
        check(type(row['seed']) is int and row['seed']==(8201 if name=='discovery' else 9201)+i)
        status=row['status']
        check(status in ('anchor','paths','graded','trace'))
        digest=row['forecast']
        check(set(digest)=={'marginal','motion'} and len(digest['motion'])==(0 if status in ('anchor','paths') else 2))
        for v in [digest['marginal'],*digest['motion']]:check(re.fullmatch('[a-f0-9]{64}',v))
        check(len(row['columns'])==(0 if status in ('anchor','paths') else 24))
        for cell in row['columns']:
            if cell is None:continue
            check(len(cell)==4 and all(type(x) is int and abs(x)<=10**14 for x in cell))
            check(min(cell[:2])>=0 and max(cell[2:])<=0)
        if status=='graded':
            cell=row['columns'][i]
            check(cell is not None)
            shifts=row['shifts']
            check(len(shifts)==17 and all(type(x) is int and abs(x)<=2*10**14 for x in shifts))
            check(abs(cell[3]-cell[2]-shifts[0])<=1)
            check(type(row['peak']) is int and 1<=row['peak']<=16 and shifts[row['peak']]==max(shifts[1:]))
            check(type(row['count']) is int)
            check(sum(v>shifts[0] for v in shifts[1:])<=row['count']<=sum(v>=shifts[0] for v in shifts[1:]))
        else:
            check(not row['shifts'] and row['count'] is None and row['peak'] is None)
        if name=='discovery':
            q=old['rows'][i]['grades']
            check((q['intact']['status']=='anchor')==(status=='anchor'))
            for k,j in [('intact',i),('swapped',(i+1)%24)]:
                if q[k]['status']=='graded' and q[k]['pairs']==17:
                    check(row['columns'][j][:2]==[q[k]['scores'][0],q[k]['scores'][3]])
    manifest={'files':data['files'],'seeds':[r['seed'] for r in rows],'hashes':[r['forecast'] for r in rows]}
    check(sha256((json.dumps(manifest,separators=(',',':'))+'\n').encode()).hexdigest()==data['seal'])
    # JSON round-trip converts the (i,j,scores) tuples to lists.
    return json.loads(json.dumps(aggregate(rows)))


def panel(name,path=None):
    raw=(path or ROOT/f'results/specificity-{name}.json').read_bytes()
    check(sha256(raw).hexdigest()==EXPECTED[name])
    return recount(json.loads(raw),name)


def verify():
    return {k:panel(k) for k in EXPECTED}


if __name__=='__main__':
    for k,r in verify().items():
        print(k,r['n'],r['pairs'],r['consistent'])
        for method,v in r['methods'].items():print(method,v['all'],v['disjoint'])
