"""Recount every competitor set and clock offset with integers.

The rank table is public. Rebuilding it requires the original verified clips.
"""
from hashlib import sha256
import json
from math import comb
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
RESULTS=ROOT/'results'
METHODS=('support','pitch','forward','direction','peak','interval')
PANELS=('main','reverse','late')
SIZES=(2,5,10,20,40)
EXPECTED='4bedcc7592f904227ef06457e1bccaba0785c20cba36ec95e14e3ef3d0042cc3'


def check(ok):
    if not ok:raise ValueError('Inconsistent exhaustive benchmark')


def integer(x,high):
    return type(x) is int and 0<=x<=high


def validate(row):
    check(set(row)=={'own','pool','r','possible','shared','agree'})
    own,pool,ranks=row['own'],row['pool'],row['r']
    check(integer(own,1) and integer(pool,40) and own<=pool<=39+own)
    check(integer(row['possible'],5) and (own or not row['possible']))
    check(len(ranks)==len(METHODS))
    for rank,hit in ranks:
        check(integer(rank,39) and integer(hit,1) and hit<=own)
        check((rank>=40-pool if own else rank<40-pool) and (not hit or row['possible']))
    if not own:
        check(all(v==ranks[0] for v in ranks))
    common=row['shared']
    p,z=ranks[1][0],ranks[-1][0]
    check(integer(common,min(p,z)) and common>=max(0,p+z-39) and (own or common==p))
    check(len(row['agree'])<=pool)
    correct=0
    for threshold,w,kind in row['agree']:
        check(integer(threshold,2) and integer(w,39) and integer(kind,3))
        if kind>=2:
            correct+=1
            check(w<=common and own and (kind==3)==bool(ranks[-1][1]))
        else:
            check(w<=38)
    check(correct<=1)


def agreements(row,k,tol):
    answer=joint=removed=swapped=0
    for delta,w,kind in row['agree']:
        if delta>tol:continue
        if kind>=2:
            n=comb(w,k-1)
            answer+=n
            if kind==3:joint+=n
        else:
            if kind==1:answer+=comb(w,k-2)
            removed+=comb(w,k-2)
            swapped+=comb(w,k-1)
    d=comb(39,k-1)
    check(joint<=answer<=d and joint<=comb(row['shared'],k-1) and
          removed<=d and swapped<=comb(39,k))
    return [answer,joint,removed,swapped]


def count(queries,k=5):
    """Count all groups containing the paired path. Uniform ties separately."""
    check(2<=k<=40)
    d=comb(39,k-1)
    out={m:[0,0,0,0] for m in METHODS}
    same=empty=support=possible=0
    select=[[0]*4 for _ in range(2)]
    n=0
    for r in queries:
        n+=1
        support+=r['own']
        possible+=r['possible']
        if not r['own']:
            empty+=comb(39-r['pool'],k-1)
        for name,(w,hit) in zip(METHODS,r['r'],strict=True):
            total=comb(w,k-1)
            a=out[name]
            a[0]+=total
            a[1]+=total*r['own']
            a[2]+=total*hit
            a[3]+=hit
        if r['r'][1][1] and r['r'][-1][1]:
            same+=comb(r['shared'],k-1)
        if k==5:
            for h,tol in enumerate((0,2)):
                select[h]=[x+y for x,y in zip(select[h],agreements(r,k,tol),strict=True)]
    check(n>0)
    for hits,supported,joint,known in out.values():
        check(0<=joint<=supported<=hits<=d*n and hits-supported<=empty
              and known<=support<=n and joint<=known*d)
    gains=out['interval'][2]-same
    losses=out['pitch'][2]-same
    check(gains>=0 and losses>=0 and gains+losses+same<=n*d)
    result=dict(n=n,tests=n*d,paths=k,empty=empty,support=support,possible=possible,
                scores=out,same=same,gains=gains,losses=losses)
    if k==5:
        check(all(x<=y for x,y in zip(*select,strict=True)))
        result.update(exact=select[0],agree=select[1],swaps=n*comb(39,k))
    return result


def recount(data):
    base=json.loads((RESULTS/'spectrum.json').read_bytes())
    check(set(data)=={'files','rows'} and len(data['rows'])==len(base['rows'])==40)
    files=data['files']
    check(set(files)=={'docs/tournament-design.md','docs/waveform-sources.json','results/spectrum.json',
       'sky/study/allowance.py','sky/study/audio.py','sky/study/event.py','sky/study/listening.py',
       'sky/study/passages.py','sky/study/tournament.py','sky/study/spectral_scale.py',
       'tools/allowance-trace.cjs','tools/engine.cjs','web/inference.js'})
    for k,h in files.items():check(sha256((ROOT/k).read_bytes()).hexdigest()==h)
    rows=data['rows']
    for r,previous in zip(rows,base['rows'],strict=True):
        check(set(r)==set(PANELS)|{'id','frames','block','screen'})
        check(all(r[k]==previous[k] for k in ('id','frames','block','screen')))
        for key in PANELS:
            check(len(r[key])==61)
            for j,q in enumerate(r[key]):
                validate(q)
                check(q['possible']<=min(5,j+3,63-j) and (r['screen'] or not q['agree']))
        if r['frames']<24:check(not any(q['pool'] for k in PANELS for q in r[k]))
    days=sorted({r['block'] for r in rows})
    check(len(days)==6)
    def cases(key='main',day=None,second=None):
        for r in rows:
            if day and r['block']!=day:continue
            for j,q in enumerate(r[key]):
                if second is None or second==j:yield q
    sizes={str(k):count(cases(),k) for k in SIZES}
    five=sizes['5']
    check(five['tests']==200692440 and five['swaps']==1404847080)
    # Codes 0..39 count rivals beaten at a supported state, plus
    # 40 when the paired clock is within two seconds. Negative codes
    # preserve the ranking among paths with no supported clock.
    matrix={name:[[q['r'][i][0]+40*q['r'][i][1] if q['own'] else -1-q['r'][i][0]
                   for q in r['main']] for r in rows] for i,name in enumerate(METHODS)}
    for k,d in sizes.items():
        for name,signals in matrix.items():
            first=flight=joint=known=0
            for signal in signals:
                for code in signal:
                    v=comb((code if code>=0 else -1-code)%40,int(k)-1)
                    first+=v
                    if code>=0:flight+=v
                    if code>=40:joint+=v;known+=1
            check([first,flight,joint,known]==d['scores'][name])
    return dict(matrix=matrix,sizes=sizes,days={d:count(cases(day=d)) for d in days},
                controls={k:count(cases(k)) for k in ('late','reverse')},
                clocks=[count(cases(second=j)) for j in range(61)],
                records=[dict(id=r['id'],block=r['block'],**count(r['main'])) for r in rows])


def verify(path=None):
    raw=(path or RESULTS/'tournament.json').read_bytes()
    check(sha256(raw).hexdigest()==EXPECTED)
    return recount(json.loads(raw))


if __name__=='__main__':
    r=verify()
    print(json.dumps({'five':r['sizes']['5'],'days':r['days'],'controls':r['controls']},indent=2))
