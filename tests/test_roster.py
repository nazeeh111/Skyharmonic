"""Independent finite checks, including ties, no feasible answers and holes."""
import itertools
import unittest
try:
    import numpy as np
    from sky.study.roster import solve,exercise,cardinality,exchange_cost
except ModuleNotFoundError as exc:
    if exc.name not in ("numpy","scipy"):raise
    np=None


@unittest.skipUnless(np is not None,'needs NumPy and SciPy')
class Assign(unittest.TestCase):
    def check_table(self,weights,mask):
        h,w=mask.shape
        feasible=0
        for k in range(1+min(h,w)):
            choices=[]
            for r in itertools.combinations(range(h),k):
                for c in itertools.permutations(range(w),k):
                    edges=set(zip(r,c,strict=True))
                    if all(mask[p] for p in edges):
                        choices.append((sum(int(weights[p]) for p in edges),edges))
            if not choices: break
            feasible=k
            best=max(s for s,_ in choices)
            winners=[a for s,a in choices if s==best]
            forced=set.intersection(*winners)
            must=set.intersection(*({i for i,j in v} for v in winners))
            pairs,required,fixed=solve(weights,mask,k)
            self.assertIn(set(pairs.items()),winners)
            self.assertEqual({(i,pairs[i]) for i in required},forced)
            self.assertEqual(must,fixed)
        self.assertEqual(cardinality(mask),feasible)

    def test_all_2_by_2(self):
        for v in itertools.product(range(-1,3),repeat=4):
            a=np.array(v,dtype=np.int64).reshape(2,2)
            self.check_table(a,a>=0)

    def test_sparse_ties_and_biases(self):
        rng=np.random.default_rng(971)
        for h,w in [(4,3),(3,5),(4,4),(5,5)]:
            for _ in range(12):
                weights=rng.integers(-2,3,(h,w))
                self.check_table(weights,rng.random((h,w))>.3)

    def test_control_observes_only_after_solve(self):
        m=np.eye(4,dtype=bool)
        z=np.zeros((4,4),dtype=np.int64)
        q=exercise(z,m,z,np.zeros(4,dtype=int),np.arange(4),True)
        self.assertEqual(q['maximum'],[4]*8)
        self.assertEqual(q['limited'][:3],[3]*3)
        self.assertEqual(q['removed'][-3:],[0,0,0])
        q=exercise(z,np.zeros_like(m),z,np.zeros(4,dtype=int),np.arange(4),True)
        self.assertEqual(q['removed'],[0]*9)

    def test_nonoptimal_permutation(self):
        with self.assertRaises(Exception):
            exchange_cost(np.eye(3,dtype=np.int64),np.arange(3))
