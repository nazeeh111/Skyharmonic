"""Independent exact arithmetic on the public squared-radius comparisons.

A full rebuild with node tools/radius.cjs verifies the supports themselves,
including all simulated points and the time-labelled cube membership.
"""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
import json
from math import gcd,isqrt,sqrt
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[1]
RESULTS=ROOT/'results'
EXPECTED='9ca24425abeb486d1cd47ad26c009ecf8e814935dce6fc629d69533cba21e578'
D=4096
METRES=Fraction(20000,D)
SECONDS=Fraction(60,D)
EMPTY=sha256(b'[[],[]]').hexdigest()


def check(ok):
    if not ok:raise ValueError('Inconsistent finite radius audit.')


def squared(value):
    a,b,n=value
    check(isinstance(a,str) and isinstance(b,str) and a.isdecimal() and b.isdecimal())
    x,y=int(a),int(b)
    check(0<y and gcd(x,y)==1 and n in (1,2,3) and type(n) is int)
    check((n==1)==(x==0))
    return Fraction(x,y)*METRES**2


def compare(row,prior):
    base={'seed','key','budget','stamp','state'}
    check(all(row[k]==prior[k] for k in ('seed','key','budget')))
    check(re.fullmatch(r'[0-9a-f]{64}',row['stamp']))
    if prior['state']=='empty':
        check(set(row)==base and row['state']=='empty' and row['stamp']==EMPTY)
        return dict(state='empty')
    check(set(row)==base|{'diameter','inner','outer','time'})
    check(row['stamp']!=EMPTY)
    check((row['inner'] is not None)==bool(prior['witnesses']))
    x=squared(row['inner']) if row['inner'] else Fraction(0)
    y=squared(row['outer'])
    diameter=row['diameter']
    check(type(diameter) is int and 0<=diameter<=2*D**2)
    check(Fraction(str(prior['space'][0]))**2<=x<=y<=Fraction(str(prior['space'][1]))**2)
    check(x*4>=diameter*METRES**2)
    size=row['inner'][2] if row['inner'] else 0
    check(size<=prior['witnesses'])
    if size<=2:check(x*4==diameter*METRES**2)
    else:check(x*4>diameter*METRES**2)
    check(row['outer'][2] in (2,3))
    first,last=row['time']
    check(type(first) is int and type(last) is int and 0<=first<=last<=D)
    check(prior['witnesses']>=2 or not first)
    t=first*SECONDS/2
    u=last*SECONDS/2
    check(Fraction(str(prior['time'][0]))<=t<=u<=Fraction(str(prior['time'][1])))
    state='open'
    if row['inner']:
        if x>250**2 or t>2:state='apart'
        elif y<=250**2 and u<=2:state='bounded'
    check(row['state']==state and (prior['state']=='open' or prior['state']==state))
    stronger=x>250**2 and diameter*METRES**2<=500**2
    return dict(state=state,space=x>250**2,clock=t>2,triple=stronger,
                independent=stronger and t<=2,inner=size,outer=row['outer'][2],
                prior_open=prior['state']=='open',
                lower_gain=sqrt(x)-prior['space'][0],upper_gain=prior['space'][1]-sqrt(y))


def group(items):
    active=[q for q in items if q['state']!='empty']
    support=lambda k:{str(i):sum(item[k]==i for item in active) for i in range(4)}
    return dict(n=len(items),states=dict(Counter(q['state'] for q in items)),
                inner=support('inner'),outer=support('outer'),
                resolved=sum(q['prior_open'] and q['state']!='open' for q in active),
                max_lower_gain_m=round(max((q['lower_gain'] for q in active),default=0),4),
                max_upper_gain_m=round(max((q['upper_gain'] for q in active),default=0),4),
                **{k:sum(q[k] for q in active) for k in ('space','clock','triple','independent')})


def decimetres(bound,*,up):
    """Round an exact squared radius outwards, even at a threshold."""
    sq=squared(bound)*100
    m=isqrt(sq.numerator//sq.denominator)
    return m+int(up and m*m<sq)


def recount(data):
    previous=json.loads((RESULTS/'continuous.json').read_bytes())
    inputs=set(previous['inputs'])|{'results/continuous.json','tools/radius.cjs','web/disc.js',
                                    'web/cover.js','docs/radius-design.md'}
    check(set(data)=={'files','rows'} and set(data['files'])==inputs)
    for p,h in data['files'].items():check(sha256((ROOT/p).read_bytes()).hexdigest()==h)
    rows=data['rows']
    check(len(rows)==len(previous['rows'])==480)
    checked=[compare(r,v) for r,v in zip(rows,previous['rows'],strict=True)]
    remaining=[dict(seed=r['seed'],condition=r['key'],budget=r['budget'],found=v['witnesses'],
                    lower=decimetres(r['inner'],up=False) if r['inner'] else None,
                    upper=decimetres(r['outer'],up=True))
               for r,v in zip(rows,previous['rows'],strict=True) if r['state']=='open']
    return dict(unresolved_dm=remaining,total=group(checked),by_condition={k:group([q for r,q in zip(rows,checked) if r['key']==k])
                for k in ('first','both','omitted','swapped','late','drift')})


def verify(path=None):
    raw=(path or RESULTS/'radius.json').read_bytes()
    check(sha256(raw).hexdigest()==EXPECTED)
    return recount(json.loads(raw))


if __name__=='__main__':
    print(json.dumps(verify(),indent=2))
