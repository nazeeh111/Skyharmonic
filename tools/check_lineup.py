"""Re-solve every simulated deletion and every link ban independently."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess

if __package__:
    from .check_specificity import verify as pairs,RULES
else:
    from check_specificity import verify as pairs,RULES

ROOT=Path(__file__).resolve().parents[1]


def certificates(groups=None):
    """Exact cost differences for a complete matrix, needing no optional packages."""
    raw=(ROOT/'results/lineup.json').read_bytes()
    if sha256(raw).hexdigest()!='32b340cfeff69549db9ce166c18d69508aef252a4acaef4698db23d575397f5b':
        raise ValueError('Changed simulated assignment decisions')
    result=json.loads(raw)
    groups=pairs() if groups is None else groups
    if set(groups)!=set(result):raise ValueError('Missing group')
    for key,q in groups.items():
        n=q['n']
        if len(result[key])!=len(RULES):raise ValueError('Missing comparison')
        for k,rows in enumerate(result[key]):
            c=[j for j,g,kept in rows]
            if sorted(c)!=list(range(n)):raise ValueError('Not a complete assignment')
            z=[[x[k] for x in r] for r in q['matrix']]
            d=[[z[i][j]-z[i][s] for s in c] for i,j in enumerate(c)]
            for pivot in range(n):
                d=[[min(v,d[i][pivot]+d[pivot][j]) for j,v in enumerate(row)] for i,row in enumerate(d)]
            for i,(_,gap,kept) in enumerate(rows):
                delta=min(d[i][j]+d[j][i] for j in range(n) if j!=i)
                if d[i][i] or gap!=delta or gap<=0:raise ValueError('Invalid or ambiguous assignment')
                must=sum(d[s][r]<d[s][i]+d[i][r] for r in range(n) if r!=i for s in range(n) if s!=i)
                if kept!=must:raise ValueError('Deletion count changed')
    return result


def verify():
    import numpy as np
    from scipy.optimize import linear_sum_assignment
    results=json.loads(subprocess.check_output(['node','tests/lineup.cjs','--scores'],cwd=ROOT))
    groups=pairs()
    if results!=certificates(groups):raise ValueError('Changed browser solution')
    count=0
    def solve(a):
        nonlocal count
        count+=1
        r,c=linear_sum_assignment(a,maximize=True)
        return c,int(a[r,c].sum())
    def exclude(a,i,j):
        save=a[i,j]
        try:
            a[i,j]=-10**12
            return solve(a)[1]
        finally:
            a[i,j]=save
    rows={}
    for cohort,q in groups.items():
        for k,rule in enumerate(RULES):
            a=np.asarray(q['matrix'],dtype=np.int64)[:,:,k].copy()
            n=len(a)
            if np.abs(a).max()>=10**9:raise ValueError('Unbounded margins')
            c,high=solve(a)
            gaps=[high-exclude(a,i,j) for i,j in enumerate(c)]
            if min(gaps)<=0:raise ValueError('These frozen matrices must have unique optimal assignments')
            necessary=[0]*n
            for r in range(n):
                for j in range(n):
                    sub=np.delete(np.delete(a,r,axis=0),j,axis=1)
                    cols,best=solve(sub)
                    for i,s in enumerate(c):
                        if i==r or j==s:continue
                        row=i-(i>r)
                        col=int(s)-int(s>j)
                        if cols[row]==col and exclude(sub,row,col)<best:necessary[i]+=1
            actual=[[int(j),gaps[i],necessary[i]] for i,j in enumerate(c)]
            if results[cohort][k]!=actual:raise ValueError('Independent assignment differs')
            stable=[i for i in range(n) if necessary[i]==(n-1)**2]
            rows[cohort,rule]=[int(sum(i==j for i,j in enumerate(c))),len(stable),
                              sum(int(i!=c[i]) for i in stable)]
    print('PASS ·',count,'independent assignments, all exclusions and all missing pairs')
    for (cohort,rule),v in rows.items():print(cohort,rule,*v)
    return rows


if __name__=='__main__':verify()
