from copy import deepcopy
from itertools import permutations
import json
import unittest
from statistics import mean,pstdev
from tools import check_specificity as study


class SoundAssignment(unittest.TestCase):
    def test_null_moments(self):
        for n in range(2,8):
            a=[[(i+2*j)**2%11-i+j for j in range(n)] for i in range(n)]
            sums=[sum(a[i][k] for i,k in enumerate(p)) for p in permutations(range(n))]
            v=study.permutation(a)
            self.assertAlmostEqual(v['mean_sum'],mean(sums))
            self.assertAlmostEqual(v['sd_sum'],pstdev(sums))

    def test_additive_cancellation(self):
        a=[[(i*j-1,i+j,100-i+j,i-j) for j in range(6)] for i in range(6)]
        b=[[[v+i**2+7*j for v in q] for j,q in enumerate(row)] for i,row in enumerate(a)]
        for i in range(6):
            for j in range(i+1,6):
                self.assertEqual(study.swaps(a,i,j),study.swaps(b,i,j))
                self.assertEqual(study.swaps(a,i,j)[1:], [0]*3)
        self.assertEqual(study.rank([4,5,6,6,3],2),[1,2])

    def test_frozen_rows(self):
        for name,values in study.verify().items():
            n=values['n']
            self.assertEqual(values['pairs'],n*(n-1)//2)
            for result in values['methods'].values():
                self.assertEqual(sum(result['all']),values['pairs'])
                self.assertEqual(sum(result['disjoint']),values['fixed'])
                self.assertTrue(all(sum(counts)==n-1 for counts in result['per_case']))
            base=json.loads((study.ROOT/f'results/specificity-{name}.json').read_bytes())
            i=next(i for i,r in enumerate(base['rows']) if r['status']=='graded')
            for alter in [lambda r:r.pop(),lambda r:r[i].update(peak=0),
                          lambda r:r[i].update(count=17),
                          lambda r:r[i]['forecast'].update(marginal='0'*64),
                          lambda r:r[i]['columns'].__setitem__(i,None)]:
                data=deepcopy(base)
                alter(data['rows'])
                with self.assertRaises(ValueError):study.recount(data,name)
