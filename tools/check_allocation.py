"""Verify a crossed virtual day, including every integer histogram count.

This recount uses ordinary integer addition and explicit scores. It does
not use the packed-polynomial arithmetic in the experiment.
"""
from collections import Counter
from hashlib import sha256
from itertools import product
from math import comb,factorial
from pathlib import Path
import json

if __package__:
    from .check_choice import FILES as DAY, FIELDS, NAMES, count, score
else:
    from check_choice import FILES as DAY, FIELDS, NAMES, count, score

ROOT=Path(__file__).resolve().parents[1]
RESULTS=ROOT/'results'
EXPECTED='ebdba6b2ed4502b5b4f63f72b1f231df14771ea1cfc06961ebbec56f8511221a'
FILES=DAY|{'docs/allocation-design.md','sky/study/allocation.py',
           'sky/study/allocation_counts.py','results/choice.json'}
POLICIES=('next','separate','all')
SITES=('S1','S2','S3','S4')
OUTCOMES=('usable','answers','km','near')
SIZE=factorial(32)//factorial(8)**4


def check(value):
    if not value:raise ValueError('Inconsistent allocation experiment.')


def simple_histogram(table):
    check(len(table)==32 and all(len(row)==4 and all(x in (0,1) for x in row) for row in table))
    state={(0,0,0,0,0):1}
    # Reverse the order of windows as a check on grouping by time.
    for row in table[::-1]:
        nxt={}
        for (a,b,c,d,s),value in state.items():
            for key,n in (((a+1,b,c,d,s+row[0]),a),((a,b+1,c,d,s+row[1]),b),
                          ((a,b,c+1,d,s+row[2]),c),((a,b,c,d+1,s+row[3]),d)):
                if n<8:nxt[key]=nxt.get(key,0)+value
        state=nxt
    hist=[state.get((8,8,8,8,j),0) for j in range(33)]
    check(sum(hist)==SIZE and sum(j*n for j,n in enumerate(hist))*4==SIZE*sum(map(sum,table)))
    return hist


def distribution(rows,measure,reported):
    matrix=[[int(rows[w,s]['ceiling'][measure]>0) for s in SITES] for w in NAMES]
    totals=[sum(x) for x in zip(*matrix)]
    hist=simple_histogram(matrix)
    # If only one site can succeed, the result also has a closed form.
    # Pick eight slots for that site. Split the rest into three labelled sets.
    if sum(v>0 for v in totals)==1:
        eligible=sum(totals)
        others=factorial(24)//factorial(8)**3
        for i in range(33):
            expected=comb(eligible,i)*comb(32-eligible,8-i)*others if i<=8 else 0
            check(expected==hist[i])
    scores=[i for i,v in enumerate(hist) if v>0]
    def select(rank):
        acc=0
        for i,v in enumerate(hist):
            acc+=v
            if acc>=rank:return i
        raise ValueError('Missing balanced assignment')
    chosen=sum(v[i%4] for i,v in enumerate(matrix))
    check(reported==dict(n=str(SIZE),counts=list(map(str,hist)),low=min(scores),high=max(scores),
                         observed=chosen,mean=sum(totals)/4,median=(select(SIZE//2)+select(SIZE//2+1))/2))
    return dict(**reported,sites=totals,mixed=sum(0<sum(x)<4 for x in matrix),
                never=sum(not any(x) for x in matrix),always=sum(all(x) for x in matrix),
                windows=[''.join(map(str,x)) for x in matrix])


def check_window(row,reference,diagonal):
    check(set(row)=={'id','site','policies','ceiling','opportunities'} and set(row['policies'])==set(POLICIES))
    cap=row['ceiling']
    check(set(cap)=={'usable','tested','answers','km','near'} and all(count(x) for x in cap.values()))
    check(cap['tested']==sum(comb(cap['usable'],k) for k in (1,2,3)))
    check(cap['near']<=cap['km']<=cap['answers']<=cap['tested'])
    for name,v in row['policies'].items():
        old=reference[row['id'],name]
        check(set(v)==FIELDS|{'events','eligible','inspections','wait_s'})
        check(row['opportunities']==old['opportunities'] and v['eligible']==old['eligible'])
        check(v['inspections']==len(v['events'])<=v['eligible'])
        check(120<=v['wait_s']<=2700 and (name!='all' and v['inspections']==3 or v['wait_s']==2700))
        if name in ('next','all'):
            check(v['inspections']==old['inspections'] and v['wait_s']==old['wait_s'])
            check([x['options'] for x in v['events']]==[x['options'] for x in old['events']])
        else:check(v['inspections']<=3)
        used=0
        for e in v['events']:
            check(set(e)=={'options','invalid','discard','counts'})
            check(type(e['discard']) is bool and type(e['invalid']) is bool)
            check(1<=e['options']<=v['eligible'] and (not e['invalid'] or e['discard']))
            if name=='separate':
                a,b,x,y=e['counts']
                check(all(count(z) for z in e['counts']) and y<=x<=b<=256 and b*2<=a<=b+256)
            else:check(e['counts'] is None)
            used+=not e['discard']
        score({k:v[k] for k in FIELDS},used)
        check(used<=cap['usable'])
        if name=='all':check(used==cap['usable'] and v['inspections']==v['eligible'])
        elif v['answer']:
            check(cap['answers'] and (v['error_m']>=1000 or cap['km']) and
                  (v['error_m']>=250 or cap['near']))
        if row['site']==old['site']:
            check(cap==diagonal[row['id']])
            check(all(v[k]==old['forecast'][k] for k in FIELDS))
            check(all(v[k]==old[k] for k in ('inspections','wait_s','eligible')))
            check(v['events']==[{k:e[k] for k in ('options','invalid','discard','counts')}
                                for e in old['events']])


def totals(group):
    answer={}
    for p in POLICIES:
        subset=[r['policies'][p] for r in group]
        a=[q for q in subset if q['answer']]
        answer[p]=dict(n=len(group),none=sum(not q['eligible'] for q in subset),
            inspected=sum(q['inspections'] for q in subset),used=sum(q['used'] for q in subset),
            answers=len(a),km=sum(q['error_m']<=1000 for q in a),near=sum(q['error_m']<=250 for q in a),
            outside=sum(not q['covered'] for q in a),reasons=dict(Counter(q['reason'] for q in subset)))
    return dict(n=len(group),rules=answer,subsets=sum(r['ceiling']['tested'] for r in group),
                **{k:sum(r['ceiling'][k]>0 for r in group) for k in OUTCOMES})


def recount(data):
    check(set(data)=={'files','rows','allocation'} and set(data['files'])==FILES)
    for name,h in data['files'].items():check(sha256((ROOT/name).read_bytes()).hexdigest()==h)
    rows=data['rows']
    index={(r['id'],r['site']):r for r in rows}
    check(len(index)==len(rows)==128 and set(index)==set(product(NAMES,SITES)))
    parent=json.loads((RESULTS/'choice.json').read_bytes())
    reference={(r['id'],r['policy']):r for r in parent['rows'] if r['control']=='primary' and r['delay']==6}
    diagonal={r['id']:r['forecast'] for r in parent['ceilings'] if r['delay']==6}
    for row in rows:check_window(row,reference,diagonal)
    check(set(data['allocation'])==set(OUTCOMES))
    hist={k:distribution(index,k,data['allocation'][k]) for k in OUTCOMES}
    for a,b in zip(OUTCOMES,OUTCOMES[1:]):
        for key in ('observed','low','high','mean','median'):check(hist[a][key]>=hist[b][key])
    return dict(total=totals(rows),sites={s:totals([r for r in rows if r['site']==s]) for s in SITES},
                histograms=hist)


def verify(path=None):
    raw=(path or RESULTS/'allocation.json').read_bytes()
    check(sha256(raw).hexdigest()==EXPECTED)
    return recount(json.loads(raw))


if __name__=='__main__':
    print(json.dumps(verify(),indent=2))
