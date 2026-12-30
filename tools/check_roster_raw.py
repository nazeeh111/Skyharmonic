"""Rebuild fixed-reference ranks and test each exclusion by a fresh solve.

Run only with the original verified archive on disk. This command never
prints, exports or persists observations or individual assignments.
"""
import os
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
from scipy.optimize import linear_sum_assignment

from sky.study import roster
from sky.study.common import offline,require
from tools.check_roster import verify


def crosscheck():
    verify()
    original=roster.solve
    examined=0
    calls=0

    def independent(scores,mask,k):
        nonlocal examined,calls
        pairs,must,fixed=original(scores,mask,k)
        if not pairs:return pairs,must,fixed
        n,m=scores.shape
        # Maximize reward directly. Transpose the matrix, use -infinity
        # for exclusions and let the solver flag infeasibility explicitly.
        size=n+m-k
        reward=np.zeros((size,size),dtype=float)
        reward[:m,:n]=np.where(mask.T,scores.T,-np.inf)
        reward[m:,n:]=-np.inf
        high=sum(int(scores[i,j]) for i,j in pairs.items())
        def best():
            nonlocal calls
            calls+=1
            try:r,c=linear_sum_assignment(reward,maximize=True)
            except ValueError as exc:
                if 'infeasible' in str(exc):return -np.inf
                raise
            return int(reward[r,c].sum())
        require(best()==high,'alternative solver disagrees')
        for i,j in pairs.items():
            value=reward[j,i]
            reward[j,i]=-np.inf
            require((best()<high)==(i in must),'edge exclusion disagrees')
            reward[j,i]=value
            # A mandatory link always makes its row mandatory. Every
            # other case needs an independent row deletion.
            if i in must:
                require(i in fixed,'mandatory pair without its row')
            else:
                saved=reward[:m,i].copy()
                reward[:m,i]=-np.inf
                require((best()<high)==(i in fixed),'row exclusion disagrees')
                reward[:m,i]=saved
            examined+=1
        return pairs,must,fixed

    roster.solve=independent
    try:
        with offline():roster.run(False)
    finally:roster.solve=original
    print('PASS ·',examined,'edge exclusions and',calls,'independent optimization calls')


if __name__=='__main__':
    os.umask(0o077)
    crosscheck()
