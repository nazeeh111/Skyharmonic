"""Cross four virtual positions with all 32 sealed traffic windows.

Only the defined short-horizon, six-second replay is supported. Keep true
position and injected offset outside selection and subset enumeration.
"""
import argparse
import math
import os
import numpy as np

from . import choice,background
from .allocation_counts import distributions
from .common import ROOT,PRIVATE,RESULTS,canonical,digest,read,filehash,require,offline,lock
from .estimator import cell,GRID
from .pathak import read_cases

FILES=choice.FILES+('docs/allocation-design.md','sky/study/allocation.py',
                    'sky/study/allocation_counts.py','results/choice.json')
POLICIES=('next','separate','all')
WINDOWS=tuple(f'G{j:02d}' for j in range(1,33))
SITES=tuple(f'S{j}' for j in range(1,5))
DELAY=6


def packets(case):
    ready,tracks,inspect=choice.task(dict(case,reports={}),DELAY,'primary')
    require(not tracks,'trajectory updates disabled for this comparison')
    require(all(f.tag==i for i,f in enumerate(ready)),'forecast order changed')
    forecasts=[vars(f) for f in ready]
    schedules,orders={},{}
    for p in POLICIES:
        r,w,counts,_=choice.schedule(ready,inspect,p)
        a=dict(eligible=r['eligible'],inspections=r['inspections'],wait_s=r['wait_s'],
               **choice.retain(r,w,None,None,False))
        a['events']=[dict(options=e['options'],discard=e['discard'],
                           invalid=not inspect(ready[e['tag']],e['complete']).valid,
                           counts=list(c) if c is not None else None)
                       for e,c in zip(r['log'],counts,strict=True)]
        schedules[p]=a
        if p in ('next','all'):orders[p]=[e['tag'] for e in r['log']]
    cap=choice.ceiling(ready,inspect,{},DELAY)
    require(cap['used']==schedules['all']['used'],'different all-pass gate')
    for p in ('next','separate'):
        a=schedules[p]
        require(not a['answer'] or a['point'] in cap['accepted'],'capped answer missing from subsets')
    return dict(forecast=digest([forecasts,orders]),opportunities=len(ready),
                ceiling=cap,policies=schedules)


def inputs():
    return {p:filehash(ROOT/p) for p in FILES}


def crossed(data,j,i,draws,records):
    truth=draws[i][0]
    offset=draws[j][1]
    case=background.data_for(data,j,DELAY,records,truth,offset,'short')
    require(case['truth']==truth and case['shift']==offset and case['id']==WINDOWS[j],'virtual input')
    require(case['site']==SITES[j%4],'unexpected legacy assignment')
    case['site']=SITES[i]
    del case['truth'],case['shift']
    return case


def generate(cache,dest):
    require(not dest.exists(),'use a new simulation directory')
    dest.mkdir(mode=0o700,parents=True)
    design=inputs()
    pin=lock(dest/'plan.json',design)
    tracking={}
    draws=choice.generated()
    require(len({tuple(p) for p,t in draws})==4 and
            all(p==draws[j%4][0] for j,(p,t) in enumerate(draws)),'unknown sites')
    records=read_cases()
    for j,data in enumerate(choice.stream(cache)):
        common=None
        for i,site in enumerate(SITES):
            name=WINDOWS[j]+'-'+site
            case=crossed(data,j,i,draws,records)
            result=packets(case)
            if common is None:common=result['forecast']
            require(result['forecast']==common,'site changed forecasts or fixed orders')
            tracking[name]=lock(dest/(name+'.json'),result)
            print('Sealed',name,len(tracking),'of 128 virtual comparisons',flush=True)
    require(len(tracking)==128 and design==inputs(),'changed allocation design')
    return lock(dest/'answers.lock',dict(design=pin,answers=tracking))


def evaluate_row(a,truth,offset):
    p=a.pop('point')
    t=a.pop('clock_s')
    mask=np.unpackbits(np.frombuffer(bytes.fromhex(a.pop('mask')),dtype=np.uint8))
    require(len(mask)==GRID**2,'region size')
    a.update(covered=bool(a['used'] and mask[cell(*truth)]),
             error_m=round(math.dist(p,truth),3) if p is not None else None,
             clock_error_s=round(abs(t-offset),3) if t is not None else None)
    a['false_confident']=a['answer'] and not a['covered']


def score_at(dest,expected):
    path=dest/'answers.lock'
    require(filehash(path)==expected,'changed answer index')
    manifest=read(path)
    require(filehash(dest/'plan.json')==manifest['design'] and
            read(dest/'plan.json')==inputs(),'input changes')
    answers=manifest['answers']
    require(set(answers)=={w+'-'+s for w in WINDOWS for s in SITES},'incomplete allocation')
    for name,h in answers.items():
        require(filehash(dest/(name+'.json'))==h,'changed predictions')
    previous=read(RESULTS/'choice.json')
    baseline={(r['id'],r['policy']):r for r in previous['rows']
              if r['delay']==DELAY and r['control']=='primary'}
    caps={r['id']:r['forecast'] for r in previous['ceilings'] if r['delay']==DELAY}
    draws=choice.generated()
    rows=[]
    for j,w in enumerate(WINDOWS):
        for i,s in enumerate(SITES):
            actual=read(dest/(w+'-'+s+'.json'))
            truth,offset=draws[i][0],draws[j][1]
            cap=actual['ceiling']
            errors=[math.dist(p,truth) for p in cap['accepted']]
            counts=dict(usable=cap['used'],tested=cap['tested'],answers=len(errors),
                        km=sum(x<=1000 for x in errors),near=sum(x<=250 for x in errors))
            row=dict(id=w,site=s,opportunities=actual['opportunities'],ceiling=counts,
                     policies=actual['policies'])
            for p in POLICIES:
                a=row['policies'][p]
                for key in a['events']:require(set(key)=={'invalid','options','discard','counts'},'unexpected field')
                evaluate_row(a,truth,offset)
                ref=baseline[w,p]
                require(a['eligible']==ref['eligible'] and row['opportunities']==ref['opportunities'],
                        'changed eligibility')
                if i!=j%4:continue
                prior=dict(**ref['forecast'],**{k:ref[k] for k in ('inspections','eligible','wait_s')})
                prior['events']=[{k:b[k] for k in ('invalid','options','discard','counts')}
                                 for b in ref['events']]
                require(s==ref['site'] and a==prior,'changed diagonal outcome')
                require(counts==caps[w],'changed diagonal ceiling')
            rows.append(row)
    return dict(files=inputs(),rows=rows,allocation=distributions(rows))


if __name__=='__main__':
    os.umask(0o077)
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('label',help='Unused private simulation directory')
    cli.add_argument('--stream',default='full-day')
    cli.add_argument('--verify',help='Check and score existing locked predictions by digest')
    cli.add_argument('--candidate',action='store_true',help='Save an anonymous candidate after checking')
    args=cli.parse_args()
    require(all(n.replace('-','').isalnum() for n in (args.stream,args.label)),'local study labels required')
    dest=PRIVATE/'allocations'/args.label
    with offline():
        seal=args.verify or generate(background.BASE/args.stream,dest)
        print('Answer seal',seal,flush=True)
        result=score_at(dest,seal)
        if args.candidate:
            print('Public candidate',lock(dest/'scores.json',result))
        else:
            require(canonical(result)==canonical(read(RESULTS/'allocation.json')),'allocation replay changed')
            print('Reproduced every crossed window and exact schedule histogram.')
