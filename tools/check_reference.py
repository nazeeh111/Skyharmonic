"""Recount every simulated channel and shared clock offset before display."""
from __future__ import annotations
from pathlib import Path
import json
import math
from hashlib import sha256

ROOT=Path(__file__).resolve().parents[1]
EXPECTED='09ac32ce46623108a1b18518658c3afb206187332357dcbfa0aae2e384a0db97'
FILES={'docs/reference-design.md','docs/reach-design.md','tools/reference.cjs',
       'tools/reach.cjs','tools/engine.cjs','tools/turning-scenes.cjs','web/inference.js','web/map.js',
       'web/library.js','web/compute.js','web/scan.js','web/reach.js','web/reference.js'}
NAMES=('plain2','plain3','echo2','echo3')
OFFSETS=(0,.5,1,2,2.5,3,5)
UNIT=10**9


def check(ok):
    if not ok:raise ValueError('Invalid shared-clock comparison')


def valid(q,name):
    n=int(name[-1])
    if q['decision']!='answer':
        check(set(q)=={'decision'} and q['decision'] in ['conflict']+['pass'+str(i+1) for i in range(n)])
        return
    check(set(q)=={'decision','floor','clock','errors'})
    check(len(q['clock'])==len(OFFSETS))
    prior=[UNIT]*3
    for step,entry in zip(OFFSETS,q['clock'],strict=True):
        check(len(entry)==3 and all(type(a) is int and 0<=a<=b for a,b in zip(entry,prior,strict=True)))
        keep,best,upper=entry
        check(keep<=best<=upper<=round(UNIT/max(1,math.ceil(step/2))))
        if step==0:check(keep==best and best>0)
        prior=entry
    base,full,safe=q['errors']
    check((q['floor'] is None)==(safe is None))
    if safe is None:check(n==3)
    else:check(type(q['floor']) is int and 0<=q['floor']<=q['clock'][0][0])
    for row in ([base,full] if safe is None else [base,full,safe]):
        cm,ms,early,target,late=row
        check(type(cm) is int and 0<=cm<=3_000_000 and type(ms) is int and 0<=ms<=57_000)
        check(all(type(b) is bool for b in row[2:]) and not(early and late))
        check(target==(cm<=25_000 and ms<=2_000))
        # Distances are rounded up, so 1,000 ms can straddle the boundary.
        if early or late:check(cm<=25_000 and 1_000<=ms<=5_000)
        if cm<=25_000 and 1_000<ms<=5_000:check(early or late)


def paired(rows):
    out={}
    for number in ('2','3'):
        a,b='plain'+number,'echo'+number
        both=[r['rows'] for r in rows if all(r['rows'][k]['decision']=='answer' for k in (a,b))]
        def profile(key):
            return [sum(bool(d[key]['errors'][i] and d[key]['errors'][i][3]) for d in both)
                    for i in range(3)]
        out[number]=dict(n=len(both),original=profile(a),altered=profile(b),
                         eligible=sum(all(d[k]['floor'] is not None for k in (a,b)) for d in both))
    return out


def recount(data):
    check(set(data)=={'rows','files','seal','entries'} and set(data['files'])==FILES)
    for key,token in data['files'].items():check(sha256((ROOT/key).read_bytes()).hexdigest()==token)
    manifest={'files':data['files'],'entries':data['entries']}
    check(sha256((json.dumps(manifest,separators=(',',':'))+'\n').encode()).hexdigest()==data['seal'])
    rows=data['rows']
    check(len(rows)==len(data['entries'])==48)
    for i,(r,(seed,h)) in enumerate(zip(rows,data['entries'],strict=True)):
        check(type(seed) is int and seed==r['seed']==20201+i and r['donor']==20201+(i+1)%48)
        check(len(h)==64 and all(c in '0123456789abcdef' for c in h))
        check(set(r)=={'seed','donor','rows'} and set(r['rows'])==set(NAMES))
        for name in NAMES:valid(r['rows'][name],name)
        for channel in ('plain','echo'):
            p=r['rows'][channel+'2']['decision']
            if p.startswith('pass'):check(r['rows'][channel+'3']['decision']==p)
    def group(name):
        records=[r['rows'][name] for r in rows]
        a=[r for r in records if r['decision']=='answer']
        b=[r for r in a if r['floor'] is not None]
        high=[r for r in b if r['floor']>=UNIT//2]
        def hits(values,j):return [sum(d['errors'][j][t] for d in values) for t in (2,3,4)]
        bounds=[[sum(d['clock'][i][k] for d in a) for k in range(3)] for i in range(len(OFFSETS))]
        return dict(answers=len(a),robust=len(b),selected=len(high),subset=hits(high,2),
                    grid=hits(a,0),full=hits(a,1),safe=hits(b,2),sum_bounds=bounds)
    return dict(groups={name:group(name) for name in NAMES},common=paired(rows),rows=rows,seal=data['seal'])


def verify():
    buf=(ROOT/'results/reference.json').read_bytes()
    check(sha256(buf).hexdigest()==EXPECTED)
    return recount(json.loads(buf))


if __name__=='__main__':
    info=verify()
    for name,x in info['groups'].items():print(name,{k:q for k,q in x.items() if k!='sum_bounds'})
    print(info['common'])
