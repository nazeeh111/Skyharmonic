"""Validate the frozen two-pass experiment and recount every outcome locally."""
from hashlib import sha256
import json
import math
from pathlib import Path
import re
from statistics import median

ROOT=Path(__file__).resolve().parents[1]
EXPECTED='b6a781834c6cce22d1d3c4feb86a27a16b0fa0519b198f063e34dceac1bc6962'
INPUTS={'docs/refinement-design.md','tools/engine.cjs','tools/refinement.cjs','tools/precision-scenes.cjs',
        'web/inference.js','web/phase.js','web/compute.js','web/refine.js'}
METHODS=('grid','ridge','phase')
CONTROLS=('removed','swapped','late')
DECISIONS=('first','second','conflict','answer')
ERRORS=('centimetres','milliseconds')
COMMON={'seed','stress','donor','first','motion','decision','controls'}
POSITIVE={'area','span','parts','support','assignment',*METHODS}


def check(ok):
    if not ok:
        raise ValueError('Inconsistent two-pass benchmark')


def integer(x,limit):
    return type(x) is int and 0<=x<=limit


def distribution(values):
    """Median and empirical 90th percentile. Never impute an absent answer."""
    v=sorted(values)
    if not v:
        return [None,None]
    return [median(v),v[math.ceil(.9*len(v))-1]]


def valid_decision(label,a,b):
    if not a:
        return label=='first'
    if not b:
        return label=='second'
    return label in ('conflict','answer')


def valid_error(e):
    check(set(e)=={*ERRORS,'inside'} and integer(e['centimetres'],2828428) and integer(e['milliseconds'],60000))
    check(e['inside'] is (e['centimetres']<=25000 and e['milliseconds']<=2000))


def validate_fit(f,grid,phase):
    check(type(f['kept']) is bool and type(f['evaluated']) is bool)
    valid_error(f['error'])
    check(f['kept'] or f['error']==grid)
    base={'evaluated','kept','error'}
    if not f['evaluated']:
        check(set(f)==base and not f['kept'])
        return
    check(set(f)==base|{'phase','steps','edge','checks','clock_residual_permille','centimetres','shift_ms','ppm'})
    check(integer(f['phase'],2 if phase else 0) and integer(f['steps'],24) and type(f['edge']) is bool)
    check(len(f['checks'])==4 and all(v is None or type(v) is bool for v in f['checks']))
    check(integer(f['clock_residual_permille'],1000) and integer(f['shift_ms'],2000) and integer(f['centimetres'],44195))
    check(len(f['ppm'])==4 and all(integer(x,10000000) for x in f['ppm']))
    start,end,raw,last=f['ppm']
    check(start>=end)
    if not f['phase']:
        check(start==raw and end==last)
    if f['kept']:
        check(f['steps']>0)
    else:
        check(start==end and raw==last and f['centimetres']==f['shift_ms']==0)
    # Errors are rounded up, but proposed movement is rounded to nearest.
    check(abs(grid['centimetres']-f['error']['centimetres'])<=f['centimetres']+1)
    check(abs(grid['milliseconds']-f['error']['milliseconds'])<=f['shift_ms']+1)


def validate(row,seed,stress):
    answered=row['decision']=='answer'
    check(set(row)==COMMON|(POSITIVE if answered else set()))
    check(type(row['seed']) is int and row['seed']==seed and row['stress'] is stress)
    check(type(row['donor']) is int and row['donor']==(seed+1 if seed<4124 else 4101))
    check(len(row['motion'])==2)
    for frames,clear,matched,correct in row['motion']:
        check(integer(frames,142) and all(type(v) is bool for v in (clear,matched,correct)))
        check((not matched or clear) and (not correct or matched))
    a,b=[p[2] for p in row['motion']]
    check(row['first'] is a and valid_decision(row['decision'],a,b))
    check(set(row['controls'])==set(CONTROLS))
    for c in row['controls'].values():
        check(set(c)=={'decision','second','compared','adjusted'})
        check(all(type(c[k]) is bool for k in ('second','compared','adjusted')))
        check(valid_decision(c['decision'],a,c['second']))
        check((not c['adjusted'] or c['compared']) and (not c['compared'] or c['decision']=='answer'))
    if not answered:
        return
    check(type(row['area']) in (float,int) and 0<row['area']<=400)
    check((row['area']/.09765625).is_integer() and integer(row['span'],60))
    check(integer(row['parts'],4096) and 1<=row['parts']<=row['area']/.09765625)
    check(type(row['assignment']) is bool and (not row['assignment'] or all(v[3] for v in row['motion'])))
    check(len(row['support'])==3 and all(type(v) is bool for v in row['support']))
    valid_error(row['grid'])
    for k in METHODS[1:]:
        validate_fit(row[k],row['grid'],k=='phase')
    if row['phase'].get('phase')==0:
        check(row['ridge']==row['phase'])


def outcome(row,method):
    return row['grid'] if method=='grid' else row[method]['error']


def compare(rows,metric,pair):
    changes=[outcome(r,pair[1])[metric]-outcome(r,pair[0])[metric] for r in rows]
    return [sum(x<0 for x in changes),changes.count(0),sum(x>0 for x in changes)]


def group(rows):
    answered=[r for r in rows if r['decision']=='answer']
    scores={}
    for k in METHODS:
        values=[outcome(r,k) for r in answered]
        scores[k]={**{name:distribution(e[name] for e in values) for name in ERRORS},
                   'inside':sum(e['inside'] for e in values)}
        if k=='grid':
            continue
        info=[r[k] for r in answered if r[k]['evaluated']]
        scores[k].update(
            evaluated=len(info),kept=sum(d['kept'] for d in info),edge=sum(d['edge'] for d in info),
            phase=[sum(d['phase']==i for d in info) for i in range(3)],
            raw_worse=sum(d['ppm'][3]>d['ppm'][2] for d in info),
            local=distribution(d['clock_residual_permille'] for d in info),
            move=distribution(d['centimetres'] for d in info),shift=distribution(d['shift_ms'] for d in info),
            changes=[[sum(d['checks'][i] is v for d in info) for v in (True,False,None)] for i in range(4)])
    controls={}
    for key in CONTROLS:
        entries=[r['controls'][key] for r in rows]
        controls[key]={**{label:sum(c['decision']==label for c in entries) for label in DECISIONS},
                       **{name:sum(c[name] for c in entries) for name in ('compared','adjusted')},
                       'second_matched':sum(c['second'] for c in entries)}
    return dict(total=len(rows),answered=len(answered),first_matched=sum(r['first'] for r in rows),
                eligible=sum(all(p[1] for p in r['motion']) for r in rows),
                decisions={k:sum(r['decision']==k for r in rows) for k in DECISIONS},
                support=[sum(r['support'][i] for r in answered) for i in range(3)],
                both_paths=sum(r['assignment'] for r in answered),scores=scores,controls=controls,
                area=distribution(r['area'] for r in answered),span=distribution(r['span'] for r in answered),
                multiple=sum(r['parts']>1 for r in answered),
                paired={a+'_'+b:{m:compare(answered,m,(a,b)) for m in ERRORS}
                        for a,b in [('grid','ridge'),('grid','phase'),('ridge','phase')]})


def recount(data):
    check(set(data)=={'files','seal','rows'} and set(data['files'])==INPUTS)
    check(re.fullmatch(r'[0-9a-f]{64}',data['seal']))
    for name,expected in data['files'].items():
        check(sha256((ROOT/name).read_bytes()).hexdigest()==expected)
    rows=data['rows']
    check(len(rows)==48)
    for i,row in enumerate(rows):
        validate(row,4101+i//2,bool(i%2))
    return dict(stable=group(rows[::2]),perturbed=group(rows[1::2]))


def verify(path=None):
    raw=(path or ROOT/'results/refinement.json').read_bytes()
    check(sha256(raw).hexdigest()==EXPECTED)
    return recount(json.loads(raw))


if __name__=='__main__':
    print(json.dumps(verify(),indent=2))
