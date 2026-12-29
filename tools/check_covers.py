"""After locking each proposed cover, compare it to the virtual receiver."""
from fractions import Fraction
from hashlib import sha256
from math import isqrt
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
BUNDLE='projection-proofs.json'
RESULTS=ROOT/'results'
SCALE=2**24
EXPECTED='d975271b3f5404ac2a0d238d553e00190fb62b8b2ba8ec67a4d74a4b1a7e7ffe'
PINS={'results/'+BUNDLE:'fbc1805277946166dfa1d5dc803720f5886859bd0a4e7574de5604d62f40ed59',
      'results/projection.json':'1d6ee4146069285a7f40478f1cb7acaf04b083b86ab5d858d81b4a3fcd35da8b'}


def check(ok):
    if not ok:raise ValueError('Cover-truth comparison disagrees')


def generated(seed):
    """Independently reconstruct only the first three draws of the scene."""
    x=seed^0x54b7912d
    mask=2**32-1
    samples=[]
    for _ in range(3):
        x=(x+0x6d2b79f5)&mask
        v=((x^(x>>15))*(x|1))&mask
        v=(v^(v+(v^(v>>7))*(v|61)))&mask
        samples.append(Fraction(v^(v>>14),2**32))
    a,b,c=samples
    return 8000*a-4000,8000*b-4000,(49*c)//1-24


def ceil_root(sq):
    n=isqrt(sq.numerator//sq.denominator)
    return n+int(n*n<sq)


def inputs():
    paths=set(PINS)|{'docs/cover-truth-design.md','tools/cover-truth.cjs','web/simulation.js','results/continuous.json'}
    h={p:sha256((ROOT/p).read_bytes()).hexdigest() for p in sorted(paths)}
    check(PINS.items()<=h.items())
    return h


def score():
    pins=inputs()
    bundle=json.loads((RESULTS/BUNDLE).read_bytes())
    ledger=json.loads((RESULTS/'projection.json').read_bytes())['rows']
    earlier=json.loads((RESULTS/'continuous.json').read_bytes())['rows']
    check(len(bundle['cases'])==len(ledger)==len(earlier)==480)
    rows=[]
    for case,r,old in zip(bundle['cases'],ledger,earlier,strict=True):
        proof=case['proof']
        check(proof['state']==r['state'])
        check(all(r[k]==case[k]==old[k] for k in ('seed','budget','key')))
        if r['state']!='bounded':continue
        row={k:case[k] for k in ('seed','key','budget')}
        if row['key']=='swapped':
            rows.append(dict(**row,common=False))
            continue
        check(row['key'] in ('both','drift'))
        u,v,clock=(Fraction(q,SCALE) for q in proof['centre'])
        x,y,b=generated(row['seed'])
        d2=(u-x)**2+(v-y)**2
        dt=abs(clock-b)
        inside=d2<=250**2 and dt<=2
        check(not old['exact'] or inside)
        rows.append(dict(**row,common=True,metres=ceil_root(d2),milliseconds=ceil_root((1000*dt)**2),
                         space=d2<=250**2,time=dt<=2,inside=inside,planted_fit=old['exact']))
    return {'files':pins,'rows':rows}


def verify():
    data=(RESULTS/'cover-truth.json').read_bytes()
    check(sha256(data).hexdigest()==EXPECTED)
    table=score()
    check(json.loads(data)==table)
    return table['rows']


if __name__=='__main__':
    print(json.dumps(verify(),indent=2))
