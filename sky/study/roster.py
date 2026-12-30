"""Assign anonymized publisher-reference measurements. No site search."""
from __future__ import annotations
import argparse
import os

import numpy as np
from scipy.optimize import linear_sum_assignment

from .common import ROOT,RESULTS,PRIVATE,canonical,filehash,lock,offline,read,require
from .tournament import (N,TRUTH,H,FILES as SOURCES,METHODS,Comparisons,choose,measurements,
                         read_clips,load,pcm,canonical_pcm,center_pcm)

FILES=(*SOURCES,'docs/roster-design.md','sky/study/roster.py','results/tournament.json')
RULES=('support','pitch','direction')
CONDITIONS=('main','reverse','late')
BLOCK=10**13


def cardinality(mask):
    rows,cols=linear_sum_assignment(-mask.astype(np.int64))
    return int(mask[rows,cols].sum())


def optimum(cost):
    """Return a permutation and the original integer cost."""
    r,c=linear_sum_assignment(cost)
    values=cost[r,c]
    require(np.all(values<BLOCK),'requested cardinality impossible')
    return c,int(values.sum())


def exchange_cost(cost,cols):
    """All pairs shortest paths in the assignment exchange graph.

    Vertex i owns column cols[i]. Giving i the column owned by j incurs
    distance[i,j]. Every directed cycle is a feasible reassignment unless
    it uses a forbidden edge. Shortest return paths give exclusion costs.
    """
    order=cost[:,cols]
    distance=order-np.diag(order)[:,None]
    require(not np.any(np.diag(distance)),'invalid diagonal')
    for k in range(len(cols)):
        np.minimum(distance,distance[:,k,None]+distance[k,None,:],out=distance)
    require(not np.any(np.diag(distance)),'nonoptimal assignment')
    return distance


def solve(scores,mask,k):
    """Rows and columns are independently permuted. No key or clock labels."""
    n,m=mask.shape
    require(0<=k<=min(n,m) and scores.shape==mask.shape and scores.dtype==np.int64,'bad roster')
    if not k:return {},set(),set()
    # Integer magnitudes are exactly representable even in a double
    # precision solver. Forbidden costs exceed every legal difference.
    require(np.max(np.abs(scores))<=10**9 and max(n,m)<=40,'unbounded score')
    size=n+m-k
    cost=np.zeros((size,size),dtype=np.int64)
    cost[:n,:m]=np.where(mask,-scores,BLOCK)
    cost[n:,m:]=BLOCK
    cols,_=optimum(cost)
    pairs={i:int(j) for i,j in enumerate(cols[:n]) if j<m}
    require(len(pairs)==k and len(set(pairs.values()))==k,'incorrect budget')
    d=exchange_cost(cost,cols)
    # An alternative optimum must contain a zero-cost cycle through
    # the altered edge. Negative cycles were excluded above.
    cycle=d+d.T==0
    required={i for i in pairs if np.count_nonzero(cycle[i])==1}
    dummy=cols>=m
    # To leave a matched row blank, it must take a dummy column on a
    # zero-cost cycle. Test the first edge itself, then the best return.
    fixed=set()
    for i,j in pairs.items():
        if not np.any(cost[i,cols[dummy]]-cost[i,j]+d[dummy,i]==0):fixed.add(i)
    require(required<=fixed,'pair necessary but row optional')
    return pairs,required,fixed


def aggregate(pairs,required,key,shift,truth):
    total=len(pairs)
    right=[i for i,j in pairs.items() if j==key[i]]
    joint=[i for i in right if abs(int(shift[i,pairs[i]])-int(truth[i]))<=2]
    return [total,len(right),len(joint),len(required),len(required.intersection(right)),
            len(required.intersection(joint))]


def exercise(scores,mask,shift,truth,key,delete):
    """The solver has no access to truth. Only this grading wrapper has it."""
    high=cardinality(mask)
    low=min(20,max(0,high-1))
    result={}
    for field,k in [('maximum',high),('limited',low)]:
        pairs,required,_=solve(scores,mask,k)
        chosen=aggregate(pairs,required,key,shift,truth)
        single={i:int(np.argmax(np.where(mask[i],scores[i],-BLOCK))) for i in pairs}
        result[field]=chosen+aggregate(single,set(),key,shift,truth)[1:3]
    if not delete:return result
    forced=unavoidable=false=0
    retained=set(required)
    all_answers=np.zeros(6,dtype=np.int64)
    for omit in range(mask.shape[1]):
        fewer=mask.copy()
        fewer[:,omit]=False
        selected,must,fixed=solve(scores,fewer,low)
        all_answers+=aggregate(selected,must,key,shift,truth)
        # The affected row is used only here, after the solve.
        affected=int(np.flatnonzero(key==omit)[0])
        false+=int(affected in selected)
        unavoidable+=int(affected in fixed)
        forced+=int(affected in must)
        retained={i for i in retained if pairs[i]==omit or (i in must and selected[i]==pairs[i])}
    result['removed']=all_answers.tolist()+[false,unavoidable,forced]
    result['stable']=aggregate({i:pairs[i] for i in retained},retained,key,shift,truth)[:3]
    return result


def profiles():
    archive,audit=load()
    require(audit['distinct_pcm']==N==40 and audit['points']==14349,'source checks')
    sounds,normal,late=read_clips(archive)
    old=read(RESULTS/'tournament.json')['rows']
    p={name:[] for name in CONDITIONS}
    for i,(case,s) in enumerate(zip(archive,sounds,strict=True)):
        pts=s['points']
        require(old[i]['frames']==len(pts) and old[i]['block']==case.block,'input changed')
        table=None
        if len(pts)>=24:
            raw,rate=pcm(case.wave)
            y=center_pcm(canonical_pcm(raw,rate))
            table=Comparisons.from_clip(y,np.asarray([j for j,_ in pts]))
        for name in CONDITIONS:
            p[name].append(measurements(late if name=='late' else normal,pts,table,name=='reverse'))
        if (i+1)%5==0:print('Checked signals',i+1,'of',N,flush=True)
    return p,old


def matrix(data,prior,name,starts,rows,cols):
    values=np.zeros((len(RULES),N,N),dtype=np.int64)
    shifts=np.zeros_like(values)
    mask=np.zeros((N,N),bool)
    for r,i in enumerate(rows):
        s=int(starts[i])
        q=choose(data[name][i][:,:,s:s+H])
        prev=prior[i][name][s]
        valid=q['support'][0]>0
        mask[r]=valid[cols]
        require(int(mask[r].sum())==prev['pool'] and int(valid[i])==prev['own'],'support differs')
        for m,rule in enumerate(RULES):
            v,t=q[rule]
            hit=abs(int(t[i])-(TRUTH-s))<=2 and bool(valid[i])
            require(int(hit)==prev['r'][METHODS.index(rule)][1],'clock differs')
            values[m,r]=np.rint(np.where(valid,v,0)[cols]*1e6).astype(np.int64)
            shifts[m,r]=t[cols]
    return values,shifts,mask


def run(candidate=False):
    pins={p:filehash(ROOT/p) for p in FILES}
    data,prior=profiles()
    rng=np.random.default_rng(20261230)
    starts=rng.permutation(H)[:N]
    records=[]
    for t in range(H):
        rows,cols=rng.permutation(N),rng.permutation(N)
        order=(starts+t)%H
        key=np.argsort(cols)[rows]
        truth=TRUTH-order[rows]
        record={}
        for label in CONDITIONS:
            values,shifts,mask=matrix(data,prior,label,order,rows,cols)
            record[label]={rule:exercise(values[i],mask,shifts[i],truth,key,label=='main')
                           for i,rule in enumerate(RULES)}
        records.append(record)
        print('Completed round',t+1,'of',H,flush=True)
    require(pins=={p:filehash(ROOT/p) for p in FILES},'inputs changed during execution')
    result={'files':pins,'rounds':records}
    if candidate:
        print('Aggregate digest',lock(PRIVATE/'roster-candidate.json',result))
    else:
        require(canonical(result)==canonical(read(RESULTS/'roster.json')),'assignment counts changed')
        print('Reproduced all 61 rounds and all 40 missing-flight controls in each round.')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--candidate',action='store_true',help='Create a new local aggregate once.')
    opt=cli.parse_args()
    os.umask(0o077)
    with offline():run(opt.candidate)
