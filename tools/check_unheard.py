"""Recount out-of-pass forecasts and fraction of control failures, offline."""
from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path
from statistics import mean, median
import re

ROOT=Path(__file__).resolve().parents[1]
EXPECTED={'refinement':'0ff2bd65958a77d7aae3f058e53b3de433f96abfeea4e15f64d6b867081c0a69','turning':'c3162d91fe9e29d704429cced1e68e2961da2bd7596dbb1bc543bf1dd36ed08a'}
INPUTS={'docs/unheard-design.md','web/transfer.js','tools/unheard.cjs',
        'tools/refinement.cjs','tools/turning.cjs','tools/turning-scenes.cjs','tools/turning-fit.cjs',
        'tools/precision-scenes.cjs','tools/engine.cjs','web/inference.js','web/phase.js','web/refine.js',
        'web/compute.js','web/scan.js','web/library.js','web/map.js'}
SCORES=('traffic','place','clock','both','flat')
STATUS=('anchor','paths','trace','graded')
SCALE=1_000_000


def check(ok):
    if not ok:
        raise ValueError('Inconsistent withheld-pass ledger')


def integer(x,v=1_000_000):
    return type(x) is int and 0<=x<=v


def verify_case(turn,original,row):
    names=['intact','removed','swapped','slip' if turn else 'late']
    check(set(row)==({'seed','grades'} if turn else {'seed','grades','stress'}))
    check(row['seed']==original['seed'] and type(row['seed']) is int)
    if not turn:check(row['stress'] is original['stress'])
    check(set(row['grades'])==set(names))
    a,b=(p[2] for p in original['motion'])
    for key in names:
        trial=row['grades'][key]
        status=trial['status']
        check(status in STATUS and (status=='anchor')==(not a))
        check(trial['decision']==(original if key=='intact' else original['controls'][key])['decision'])
        if not a:
            check(set(trial)=={'status','decision'})
            continue
        fields={'status','decision','capacity','kept','pairs','clocks'}
        check(set(trial)==fields|({'scores','inside'} if status=='graded' else set()))
        capacity=trial['capacity']
        check(capacity==(768 if key=='removed' else 1536))
        keep=trial['kept']
        check(len(keep)==4 and all(integer(k,capacity) for k in keep))
        check((status=='paths')==(min(keep)==0))
        pairs=trial['pairs']
        check(pairs is None if status=='paths' else integer(pairs,17))
        if key=='late':check(not any(keep))
        if status=='trace':check(pairs<9)
        if status=='graded':
            check(pairs>=9)
            check(len(trial['scores'])==5 and all(integer(k,4_000_000_000) for k in trial['scores']))
            check(len(trial['inside'])==4 and all(integer(k,pairs) for k in trial['inside']))
        clock=trial['clocks']
        matched=b if key=='intact' else original['controls'][key]['second']
        check((clock is None)==(not matched))
        if trial['decision']=='answer':check(type(clock) is dict)
        if clock is None or clock is False:continue
        check(set(clock)=={'mode','zero','same','count','share','target'})
        check(integer(clock['same']) and integer(clock['count'],121) and clock['count']>0)
        check(integer(clock['share']) and clock['share']>=900000 and type(clock['zero']) is bool)
        check(type(clock['mode']) is int and abs(clock['mode'])<=60)
        check(clock['mode']!=0 or clock['zero'])
        check(clock['count']!=1 or clock['zero']==(clock['mode']==0))
        check(clock['same']<=100000 if not clock['zero'] else True)
        if key=='intact':check(clock['target'] is clock['zero'])
        elif key=='slip':check(type(clock['target']) is bool)
        else:check(clock['target'] is None)
    if a:
        common=row['grades']['intact']
        check(row['grades']['swapped']['kept']==common['kept'])
        for k in names[1:]:
            candidate=row['grades'][k]
            if k!='swapped' and candidate['status']==common['status']=='graded':
                check(candidate['scores'][-1]==common['scores'][-1] and candidate['pairs']==common['pairs'])


def count(rows,key):
    tab=[r['grades'][key] for r in rows]
    bank=[(r['seed'],q['clocks']) for r,q in zip(rows,tab,strict=True) if q.get('clocks')]
    graded=[q for q in tab if q['status']=='graded']
    clocks=[q for _,q in bank]
    wins=[q['scores'][0]-q['scores'][3] for q in graded]
    def stat(fn,values):
        return None if not values else round(fn(values)/SCALE,6)
    answered=[q for q in tab if q['decision']=='answer']
    alert=[q for q in answered if q.get('clocks') and not q['clocks']['zero']]
    delta=[mean(wins[:i]+wins[i+1:])/SCALE for i in range(len(wins))] if len(wins)>1 else []
    explained=sum(q['scores'][0]>q['scores'][3] for q in answered if q['status']=='graded')
    return dict(n=len(rows),answered=len(answered),stronger_answers=explained,
                observed={s:sum(q['status']==s for q in tab) for s in STATUS},
                scores={k:stat(mean,[q['scores'][j] for q in graded]) for j,k in enumerate(SCORES)},
                band={k:sum(q['inside'][j] for q in graded) for j,k in enumerate(SCORES[:4])},
                pairs=sum(q['pairs'] for q in graded),
                mean_gain=stat(mean,wins),median_gain=stat(median,wins),
                sensitivity=[round(op(delta),6) for op in (min,max)] if delta else [],
                paired=[sum(x>0 for x in wins),wins.count(0),sum(x<0 for x in wins)],
                checks=len(clocks),incompatible=sum(q.get('clocks') is False for q in tab),
                zero=sum(c['zero'] for c in clocks),flagged_answers=len(alert),
                target=sum(c['target'] is True for c in clocks) if key in ('intact','slip') else None,
                exact=sum(c['mode']==(0 if key=='intact' else (4 if seed%2 else -4))
                          for seed,c in bank) if key in ('intact','slip') else None,
                opposite=sum(c['mode']*(1 if seed%2 else -1)<0 for seed,c in bank) if key=='slip' else None,
                median_size=median(c['count'] for c in clocks) if clocks else None)


def recount(data,source,panel):
    check(panel in EXPECTED and set(data)=={'files','originalSeal','seal','rows'})
    check(data['originalSeal']==source['seal'] and re.fullmatch('[a-f0-9]{64}',data['seal']))
    check(set(data['files'])==INPUTS)
    for k,h in data['files'].items():check(h==sha256((ROOT/k).read_bytes()).hexdigest())
    turn=panel=='turning'
    rows=data['rows']
    check(len(rows)==len(source['rows'])==(24 if turn else 48))
    for old,row in zip(source['rows'],rows,strict=True):
        verify_case(turn,old,row)
    groups={'turning':rows} if turn else {'stable':rows[::2],'perturbed':rows[1::2]}
    for grouped in groups.values():
        for row,other in zip(grouped,grouped[1:]+grouped[:1],strict=True):
            q=row['grades']['swapped']
            v=other['grades']['intact']
            if q['status']==v['status']=='graded':
                check(q['scores'][-1]==v['scores'][-1] and q['pairs']==v['pairs'])
    return {name:{k:count(grouped,k) for k in grouped[0]['grades']} for name,grouped in groups.items()}


def read_panel(panel,path=None):
    if __package__:
        from . import check_refinement,check_turning
    else:
        import check_refinement,check_turning
    (check_turning if panel=='turning' else check_refinement).verify()
    raw=(path or ROOT/f'results/unheard-{panel}.json').read_bytes()
    check(sha256(raw).hexdigest()==EXPECTED[panel])
    source=json.loads((ROOT/f'results/{panel}.json').read_bytes())
    return recount(json.loads(raw),source,panel)


def verify():
    return {k:v for name in EXPECTED for k,v in read_panel(name).items()}


if __name__=='__main__':print(json.dumps(verify(),indent=2))
