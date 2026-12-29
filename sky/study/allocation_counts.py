"""Exact finite assignment counts for binary window-by-site outcomes.

No numerical packages. This is a sensitivity analysis for a finite collection
of simulated positions using fixed observations, not a randomization test.
"""
from collections import defaultdict
from math import factorial

MEASURES=('usable','answers','km','near')


def check(ok):
    if not ok:raise ValueError('Inconsistent window allocation.')


def histogram(table):
    n=len(table)
    check(n>0)
    m=len(table[0])
    check(m>0 and n%m==0 and all(len(row)==m and all(v in (0,1) for v in row) for row in table))
    k=n//m
    size=factorial(n)//(factorial(k)**m)
    # Store each histogram as the nonnegative coefficients of a polynomial.
    # A digit of bit_length(size)+1 bits cannot carry into a higher score:
    # every partial assignment has at least one distinct full extension.
    digit=size.bit_length()+1
    state={(0,)*m:1}
    for row in table:
        nxt=defaultdict(int)
        for counts,poly in state.items():
            for j,value in enumerate(row):
                if counts[j]==k:continue
                dest=counts[:j]+(counts[j]+1,)+counts[j+1:]
                nxt[dest]+=poly<<(digit*int(value))
        state=nxt
    check(list(state)==[(k,)*m])
    word=state[(k,)*m]
    hist=[(word>>(digit*v))&((1<<digit)-1) for v in range(n+1)]
    check(not word>>(digit*(n+1)))
    check(sum(hist)==size)
    check(m*sum(i*x for i,x in enumerate(hist))==sum(map(sum,table))*size)
    # Verify the second factorial moment, counting pairs of distinct windows.
    pair_sum=0
    for i,a in enumerate(table):
        for j,b in enumerate(table):
            if i==j:continue
            pair_sum+=sum(u*v*k*(k-int(r==s)) for r,u in enumerate(a) for s,v in enumerate(b))
    check(n*(n-1)*sum(i*(i-1)*x for i,x in enumerate(hist))==pair_sum*size)
    return hist


def summarize(table):
    a=histogram(table)
    total=sum(a)
    first=next(j for j,x in enumerate(a) if x)
    last=max(j for j,x in enumerate(a) if x)
    def at(rank):
        for j,count in enumerate(a):
            if count>rank:return j
            rank-=count
        raise ValueError('Missing assignment')
    middle=.5*(at((total-1)//2)+at(total//2))
    return dict(counts=list(map(str,a)),n=str(total),low=first,high=last,median=middle,
                mean=sum(map(sum,table))/len(table[0]),
                observed=sum(row[i%len(row)] for i,row in enumerate(table)))


def distributions(rows):
    lookup={(r['id'],r['site']):r['ceiling'] for r in rows}
    check(len(lookup)==len(rows)==128)
    return {k:summarize([[int(lookup[f'G{i+1:02d}','S'+str(j+1)][k]>0) for j in range(4)]
                         for i in range(32)]) for k in MEASURES}
