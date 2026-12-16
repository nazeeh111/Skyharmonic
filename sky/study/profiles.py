"""Publish non-spatial rank profiles of virtual forecasts only.

At each observed boundary we retain *counts* of cells before and after the
tie. This permits independent empirical-coverage calculations with no tracks,
study truth, recording metadata, surface coordinates or scientific packages.
There is deliberately no field-input path.
"""
from __future__ import annotations
import argparse
from collections import defaultdict
import math
import os
from pathlib import Path
import numpy as np
from .common import ROOT,RESULTS,read,require,offline,filehash,store
from .score import rank_curve,area_at
from .estimator import cell,CELL_AREA,GRID
from .replay import session_specs,DELAY
from .pathak import read_cases
from .simulate import CACHE,runspec


def release_profile(rows,curves,dest):
    selected=defaultdict(list)
    for r in rows:
        if r['control']=='primary' and r['delay_s']==DELAY and r['used']:
            require(r['cohort'] in ('virtual','schedule','dev','background'),'simulation profiles only')
            key='/'.join([r['cohort'],r['policy'],r['method']])
            selected[key].append((r['id'],curves[r['token']]))
    summary={}
    for key,items in sorted(selected.items()):
        levels=sorted({float(curve[0]) for _,curve in items})
        lookup={}
        # For each virtual case, report the admissible count on either side of
        # a boundary. Both counts include all ties among cells at equal density.
        for code,curve in items:
            require(len(code)==3 and code[0] in 'VDAG' and code[1:].isdigit(),'unexpected public code')
            bounds=[[round(area_at(curve,q,side)/CELL_AREA) for side in (False,True)] for q in levels]
            lookup[code]=dict(ordinal=levels.index(curve[0]),cells=bounds)
        summary[key]=dict(levels=levels,cases=lookup)
    store(dest,dict(schema=1,kind='virtual probability rank counts',side_cells=GRID,cell_km2=CELL_AREA,groups=summary))


def from_lock(name,expected):
    require(name.replace('-','').isalnum(),'invalid simulation name')
    folder=CACHE/name
    pin=folder/'answers.lock'
    require(filehash(pin)==expected,'answer seal mismatch')
    manifest=read(pin)
    require(filehash(folder/'plan.json')==manifest['design'] and read(folder/'plan.json')==runspec(),'design mismatch')
    trial_files=[]
    for cohort,n in [('schedule',25),('dev',12),('virtual',20)]:
        batch=folder/(cohort+'.lock')
        require(filehash(batch)==manifest['batches'][cohort],'batch mismatch')
        listing=read(batch)
        require(len(listing)==n,'incomplete simulation set')
        for key,h in listing:
            require(len(key)==3 and key.isalnum(),'invalid synthetic key')
            answer=folder/(key+'.json')
            require(filehash(answer)==h,'answer modified')
            result=read(answer)
            file=folder/(key+'.npy')
            require(filehash(file)==result['surface_hash'],'posterior modified')
            trial_files.append((key,result['answers'],file))
    truths={s['id']:s['truth'] for s in session_specs(read_cases())}
    require(len(trial_files)==len(truths)==57,'synthetic ledger mismatch')
    curves={}
    selected=[]
    for key,results,file in trial_files:
        idx=cell(*truths[key])
        w=np.load(file,mmap_mode='r',allow_pickle=False)
        require(w.shape==(len(results),GRID*GRID),'unexpected surface shape')
        for r,row in zip(results,w):
            if r['control']=='primary' and r['delay_s']==DELAY and r['used']:
                require(r['id']==key and abs(row.sum()-1)<1e-6 and np.isfinite(row).all() and np.min(row)>=0,'bad surface')
                curves[r['token']]=rank_curve(row,idx)
                selected.append(r)
    release_profile(selected,curves,RESULTS/'profiles.json')
    print('Verified and reduced',len(selected),'synthetic probability surfaces to rank counts.')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('name')
    cli.add_argument('--pin',required=True)
    args=cli.parse_args()
    os.umask(0o077)
    with offline():
        from_lock(args.name,args.pin)
