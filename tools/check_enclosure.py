"""Audit all sampled witnesses, relaxed cell counts and planted-path checks."""
from hashlib import sha256
from pathlib import Path
import json

ROOT=Path(__file__).resolve().parents[1]
RESULTS=ROOT/'results'
EXPECTED='87122cff4fade3abaa3edc0dbb6973aea1c4bc83949f4c254562bc5588846400'
INPUTS={'docs/enclosure-design.md','tools/enclosure.cjs','tools/limits.cjs','tools/engine.cjs',
        'web/inference.js','web/simulation.js','web/limits.js','web/envelope.js','results/pairing.json'}
LEVELS=(25,50,100,200,500)
ARMS=('first','both','omitted','swapped','late','drift')
CLEAN={'first','both','drift'}


def check(condition):
    if not condition:raise ValueError('Inconsistent spatial sensitivity ledger.')


def number(v):return v if v is not None else 65535


def arm(row,baseline,clean):
    check(row['screen'] is baseline['screen'])
    if not row['screen']:
        check(row=={'screen':False})
        return
    check(set(row)==({'screen','levels','truth'} if clean else {'screen','levels'}))
    if clean:
        t=row['truth']
        check(set(t)=={'exact','centre','any','originalPath','outer'})
        check(all(v is None or type(v) is int and 0<=v<=500 for v in t.values()))
        check(number(t['exact'])==number(baseline['original'] if number(baseline['original'])<=500 else None))
        check(t['centre']==baseline['center'])
        check(number(t['outer'])<=number(t['exact']))
        check(number(t['outer'])<=number(t['any'])<=min(number(t['centre']),number(t['originalPath'])))
    previous=[0]*8
    for level,stats,earlier in zip(LEVELS,row['levels'],baseline['levels'],strict=True):
        check(all(type(v) is int and v>=u for v,u in zip(stats,previous,strict=True)))
        base,supported,outer,points,locations,clocks,d2,span=stats
        check(base==earlier[0] and base<=supported<=outer<=4096*61)
        check(supported<=points<=supported*9 and locations<=36864 and clocks<=61)
        check(max(locations,clocks)<=points<=locations*clocks)
        check(0<=d2<=2*191**2 and (d2>0)==(locations>1))
        check(0<=span<=60 and (span>0)==(clocks>1) and clocks-1<=span)
        check(d2>=9*earlier[3] and span>=earlier[4])
        if clean:
            check(number(t['any'])>level or supported)
            check(number(t['outer'])>level or outer)
        previous=stats


def summarize(rows):
    out={'n':len(rows)}
    for key in ARMS:
        valid=[r for r in rows if r[key]['screen']]
        outcomes=[]
        for i,level in enumerate(LEVELS):
            values=[r[key]['levels'][i] for r in valid]
            tight=[r for r in valid if r[key]['levels'][i][1]>0 and r[key]['levels'][i][7]<=4
                   and r[key]['levels'][i][6]*(312.5/3)**2<=500**2]
            data=dict(any=sum(v[1]>0 for v in values),centre_any=sum(v[0]>0 for v in values),
                      narrow=len(tight),narrow_ids=[r['seed'] for r in tight],
                      unresolved_only=sum(v[2]>0 and v[1]==0 for v in values),
                      empty=sum(v[2]==0 for v in values),original_pairs=sum(v[0] for v in values),
                      confirmed_pairs=sum(v[1] for v in values),
                      unresolved_pairs=sum(v[2]-v[1] for v in values))
            if key in CLEAN:
                def ok(r,label):return number(r[key]['truth'][label])<=level
                data.update({label:sum(ok(r,label) for r in valid) for label in
                             ('centre','originalPath','exact','outer')})
                data.update(true_cell=sum(ok(r,'any') for r in valid),
                            restored=sum(ok(r,'exact') and ok(r,'any') and not ok(r,'centre') for r in valid),
                            recovered_original=sum(ok(r,'exact') and ok(r,'originalPath') and not ok(r,'centre') for r in valid),
                            unresolved_true=sum(ok(r,'exact') and not ok(r,'any') for r in valid),
                            narrow_misses=sum(not ok(r,'any') for r in tight))
            outcomes.append(data)
        out[key]=dict(screen=len(valid),levels=outcomes)
    return out


def verify(path=None):
    raw=(path or RESULTS/'enclosure.json').read_bytes()
    check(sha256(raw).hexdigest()==EXPECTED)
    data=json.loads(raw)
    check(set(data)=={'rows','inputs','levels'} and tuple(data['levels'])==LEVELS)
    check(set(data['inputs'])==INPUTS)
    for name,h in data['inputs'].items():check(sha256((ROOT/name).read_bytes()).hexdigest()==h)
    previous=json.loads((RESULTS/'limits.json').read_bytes())['rows']
    rows=data['rows']
    check(len(rows)==len(previous)==24)
    for r,b in zip(rows,previous,strict=True):
        check(set(r)=={'seed','donor',*ARMS} and r['seed']==b['seed'] and r['donor']==b['donor'])
        for k in ARMS:arm(r[k],b[k],k in CLEAN)
        for subset,superset in [('both','first'),('omitted','both'),('swapped','first'),('late','first')]:
            if not r[subset]['screen']:continue
            for a,z in zip(r[subset]['levels'],r[superset]['levels'],strict=True):
                check(all(x<=y for x,y in zip(a,z,strict=True)))
    return dict(total=summarize(rows),earlier=summarize(rows[:12]),later=summarize(rows[12:]))


if __name__=='__main__':
    print(json.dumps(verify()['total'],indent=2))
