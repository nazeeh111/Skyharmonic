"""Recount 480 continuous searches and check previously sampled fits."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
from statistics import median
import json

ROOT=Path(__file__).resolve().parents[1]
RESULTS=ROOT/'results'
EXPECTED='2eac4e2080f1c14a9dde08e1dfc9fdd6ce01f9c3ee31fd66147d96d18e302ebf'
FILES={'docs/continuous-design.md','tools/continuous.cjs','tools/limits.cjs','tools/engine.cjs',
       'web/inference.js','web/simulation.js','web/limits.js','web/continuous.js','results/pairing.json'}
ARMS=('both','first','drift','omitted','swapped','late')
STATES=('bounded','apart','empty','open')
CLEAN=('both','first','drift')
PRIMARY={102,111,112,702,705,709}
LEVELS=(25,50,100,200,500)
BUDGETS={k:LEVELS if k=='both' else (50,200,500) for k in ARMS}


def check(ok):
    if not ok:raise ValueError('Inconsistent continuous comparison.')


def within(v,b):return v is not None and v<=b


def validate(r,earlier):
    arm=r['key']
    fields={'seed','key','budget','state','space','time','depth','seen','retained','witnesses','stopped'}
    if arm in CLEAN:fields.update(('near','exact'))
    check(set(r)==fields and r['budget'] in BUDGETS[arm])
    check(all(type(r[k]) is int and r[k]>=0 for k in ['depth','seen','retained','witnesses']))
    check(1<=r['seen']<=48000 and (r['seen']-1)%8==0 and r['depth']<=11)
    check(1+8*r['depth']<=r['seen'] and r['retained']<=min(r['seen'],8**r['depth']))
    check(r['witnesses']<=r['seen'])
    b=r['budget']
    state=r['state']
    check(state in STATES and r['stopped'] in ('decided','budget','depth'))
    check((state=='open')==(r['stopped']!='decided'))
    check((state=='empty')==(r['retained']==0))
    if r['stopped']=='depth':check(r['depth']==11)
    grid=earlier[arm]['levels'][LEVELS.index(b)]
    if arm in CLEAN:
        check(type(r['exact']) is bool and type(r['near']) is bool)
        check(r['exact']==within(earlier[arm]['truth']['exact'],b))
        check(not r['near'] or r['witnesses'])
        check(not r['exact'] or state!='empty')
    if state=='empty':
        check(r['space'] is None and r['time'] is None and not r['witnesses'] and not grid[1])
        return
    x,y=r['space']
    u,v=r['time']
    check(0<=x<=y<=28285 and 0<=u<=v<=30.0011)
    # Certified fits on the earlier lattice place independent lower limits
    # on any valid *upper* bound over the full continuous domain.
    check((2*y)**2+1e-4>=grid[6]*(312.5/3)**2 and 2*v>=grid[7])
    if r['witnesses']<2:check(x==u==0)
    if state=='apart':check(r['witnesses']>=2 and (x>=250 or u>=2))
    if state=='bounded':check(r['witnesses'] and y<=250 and v<=2)
    if state=='open':check(x<=250 and u<=2 and (not r['witnesses'] or y>250 or v>2))


def group(rows):
    n=len(rows)
    count=Counter(r['state'] for r in rows)
    test=rows[0]['key'] in CLEAN
    out=dict(n=n,**{q:count[q] for q in STATES},found=sum(r['witnesses']>0 for r in rows),
             found_open=sum(r['state']=='open' and r['witnesses']>0 for r in rows),
             budget=sum(r['stopped']=='budget' for r in rows),
             depth=sum(r['stopped']=='depth' for r in rows),
             median_boxes=median(r['seen'] for r in rows),
             most_boxes=max(r['seen'] for r in rows),
             bounded_ids=[r['seed'] for r in rows if r['state']=='bounded'])
    if test:
        out.update(exact=sum(r['exact'] for r in rows),near=sum(r['near'] for r in rows),
                   found_exact=sum(r['exact'] and r['witnesses']>0 for r in rows),
                   bounded_incompatible=sum(not r['exact'] and r['state']=='bounded' for r in rows))
    return out


def recount(data):
    check(set(data)=={'inputs','rows'} and set(data['inputs'])==FILES)
    for p,h in data['inputs'].items():check(sha256((ROOT/p).read_bytes()).hexdigest()==h)
    samples=json.loads((RESULTS/'enclosure.json').read_bytes())['rows']
    check(len(samples)==24)
    earlier={r['seed']:r for r in samples}
    rows=data['rows']
    index={(r['seed'],r['key'],r['budget']):r for r in rows}
    check(len(index)==len(rows)==480)
    check(set(index)=={(i,k,b) for i in earlier for k,levels in BUDGETS.items() for b in levels})
    for r in rows:validate(r,earlier[r['seed']])
    for i in earlier:
        for key,levels in BUDGETS.items():
            for b in levels:
                r=index[i,key,b]
                for high in levels:
                    if b>=high:continue
                    # A later level may stop earlier. The two outer boxes
                    # need not nest, but the physical fit sets do nest.
                    other=index[i,key,high]
                    if r['witnesses']:check(other['state']!='empty')
                    if r['state']=='apart':check(other['state']!='bounded')
                    if r['space'] and other['space']:
                        check(r['space'][0]<=other['space'][1] and r['time'][0]<=other['time'][1])
    primary=[r for r in rows if r['key']=='both' and r['budget']==50 and r['exact']]
    check({r['seed'] for r in primary}==PRIMARY)
    def aggregate(test):
        return {k:{str(b):group([r for r in rows if r['key']==k and r['budget']==b and test(r)])
                   for b in levels} for k,levels in BUDGETS.items()}
    return dict(n=len(rows),total=aggregate(lambda r:True),primary=group(primary),
                earlier=aggregate(lambda r:r['seed']<=112),later=aggregate(lambda r:r['seed']>=701))


def verify(path=None):
    raw=(path or RESULTS/'continuous.json').read_bytes()
    check(sha256(raw).hexdigest()==EXPECTED)
    return recount(json.loads(raw))


if __name__=='__main__':
    print(json.dumps(verify(),indent=2))
