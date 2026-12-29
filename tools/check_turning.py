"""Public validation for the independently generated turning trajectories."""
from hashlib import sha256
import json
from pathlib import Path
import re

if __package__:
    from .check_refinement import (check,integer,distribution,valid_error,
                                  valid_decision,DECISIONS,ERRORS)
else:
    from check_refinement import (check,integer,distribution,valid_error,
                                 valid_decision,DECISIONS,ERRORS)

ROOT=Path(__file__).resolve().parents[1]
EXPECTED='9d31ef351df90f278639ffc0f79d67ebdd6d907fed6c087e21bdc4c82ee0eb21'
METHODS=('grid','ridge','phase','curve')
INPUTS={'docs/turning-design.md','tools/turning.cjs','tools/turning-scenes.cjs',
        'tools/turning-fit.cjs','tools/refinement.cjs','tools/engine.cjs',
        'web/inference.js','web/refine.js','web/phase.js','web/compute.js',
        'web/scan.js','web/library.js','web/map.js'}
COMMON={'seed','donor','decision','motion','controls'}
POSITIVE={'assignment','area','parts','used','edge','kept','errors','movement'}
CONTROLS=('removed','swapped','slip')


def flags(v):
    return len(v)==3 and all(type(k) is bool for k in v)


def validate(r,seed):
    ok=r['decision']=='answer'
    check(set(r)==COMMON|(POSITIVE if ok else set()))
    check(type(r['seed']) is int and r['seed']==seed)
    check(type(r['donor']) is int and r['donor']==(seed+1 if seed!=8224 else 8201))
    check(len(r['motion'])==2)
    for n,eligible,matched,kept in r['motion']:
        check(integer(n,142) and flags([eligible,matched,kept]))
        check((not kept or matched) and (not matched or eligible))
    a,b=(p[2] for p in r['motion'])
    check(valid_decision(r['decision'],a,b))
    check(set(r['controls'])==set(CONTROLS))
    for c in r['controls'].values():
        check(set(c)=={'decision','second','kept'} and flags(c['kept']))
        check(type(c['second']) is bool and valid_decision(c['decision'],a,c['second']))
        check(c['decision']=='answer' or not any(c['kept']))
    if not ok:return
    check(type(r['area']) in (int,float) and 0<r['area']<=400 and (r['area']/.09765625).is_integer())
    check(integer(r['parts'],4096) and 1<=r['parts']<=r['area']/.09765625)
    check(type(r['assignment']) is bool and (not r['assignment'] or all(v[3] for v in r['motion'])))
    check(type(r['edge']) is bool or r['edge'] is None)
    check(flags(r['kept']) and integer(r['used'],2))
    check(set(r['errors'])==set(METHODS))
    for e in r['errors'].values():valid_error(e)
    x,t=r['movement']
    check(integer(x,88389) and integer(t,4000))
    e=r['errors']
    for j,key in enumerate(METHODS[1:]):
        if not r['kept'][j]:
            check(e[key]==e['phase' if key=='curve' else 'grid'])
        for m,cap in zip(ERRORS,(44195,2001),strict=True):
            check(abs(e[key][m]-e['grid'][m])<=cap)
    for m,move in zip(ERRORS,(x,t),strict=True):
        check(abs(e['phase'][m]-e['curve'][m])<=move+1)
    if not r['kept'][2]:check(x==t==0)
    if not r['used'] and r['edge'] is not None:check(e['ridge']==e['phase'])


def recount(data):
    check(set(data)=={'files','seal','rows'} and set(data['files'])==INPUTS)
    check(re.fullmatch('[a-f0-9]{64}',data['seal']))
    for k,v in data['files'].items():check(v==sha256((ROOT/k).read_bytes()).hexdigest())
    rows=data['rows']
    check(len(rows)==24)
    for i,r in enumerate(rows):validate(r,8201+i)
    answered=[r for r in rows if r['decision']=='answer']
    values={}
    for j,k in enumerate(METHODS):
        errors=[q['errors'][k] for q in answered]
        values[k]={m:distribution(e[m] for e in errors) for m in ERRORS}
        values[k]['inside']=sum(e['inside'] for e in errors)
        if j:values[k]['kept']=sum(q['kept'][j-1] for q in answered)
    paired={}
    for a,b in [('grid','phase'),('grid','ridge'),('ridge','phase'),('phase','curve')]:
        key=a+'_'+b
        paired[key]={}
        for metric in ERRORS:
            changes=[q['errors'][b][metric]-q['errors'][a][metric] for q in answered]
            wins=sum(x<0 for x in changes)
            losses=sum(x>0 for x in changes)
            paired[key][metric]=[wins,changes.count(0),losses]
            paired[key][metric+'_positive']=bool(wins>losses and all(l<r for l,r in
                zip(values[b][metric],values[a][metric],strict=True)))
    def decisions(records):
        return {k:sum(r['decision']==k for r in records) for k in DECISIONS}
    controls={}
    for k in CONTROLS:
        tab=[r['controls'][k] for r in rows]
        controls[k]={**decisions(tab),'second_matched':sum(q['second'] for q in tab),
                     'kept':[sum(q['kept'][i] for q in tab) for i in range(3)]}
    return dict(total=len(rows),answered=len(answered),decisions=decisions(rows),
                first_matched=sum(q['motion'][0][2] for q in rows),
                both_paths=sum(q['assignment'] for q in answered),
                scores=values,paired=paired,controls=controls,
                move=distribution(q['movement'][0] for q in answered),
                shift=distribution(q['movement'][1] for q in answered),
                edge=sum(q['edge'] is True for q in answered),
                area=distribution(q['area'] for q in answered),
                multiple=sum(q['parts']>1 for q in answered))


def verify(path=None):
    raw=(path or ROOT/'results/turning.json').read_bytes()
    check(sha256(raw).hexdigest()==EXPECTED)
    return recount(json.loads(raw))


if __name__=='__main__':
    print(json.dumps(verify(),indent=2))
