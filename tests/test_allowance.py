"""Geometry, conditioning and exact counts on small anonymous fixtures."""
import json
import unittest
from copy import deepcopy

import numpy as np

from sky.study import allowance as a
from tools.check_allowance import ROOT,checked_rows,verify


class PitchTest(unittest.TestCase):
    def test_extrema_are_sharp(self):
        rng=np.random.default_rng(3217)
        values=np.exp(rng.normal(size=(127,55)))
        b=a.band(values)
        m=(values.max(axis=1)+values.min(axis=1))/2
        self.assertTrue(np.allclose(np.abs(values/m[:,None]-1).max(axis=1),b))
        for rate in (.999,1.001):
            self.assertTrue(np.all(np.abs(values/(rate*m[:,None])-1).max(axis=1)>b))
        self.assertTrue(np.allclose(a.band(values),a.band(values*321.)))

    def test_common_sequence(self):
        rng=np.random.default_rng(912)
        x,y=np.exp(rng.uniform(-2,2,size=(2,205,60)))
        r=a.overlap(x,y)
        # Direct intersection condition on the allowable carrier ratio.
        mx,mn=(x/y).max(axis=1),(x/y).min(axis=1)
        self.assertTrue(np.allclose(mx*(1-r)/(1+r),mn*(1+r)/(1-r)))
        smaller=r*.999
        self.assertTrue(np.all(mx*(1-smaller)/(1+smaller)>mn*(1+smaller)/(1-smaller)))
        self.assertTrue(np.allclose(a.overlap(y,x),r))
        self.assertTrue(np.allclose(a.overlap(x,3*x),0))

    def test_shifts_and_missing_samples(self):
        shifts=np.arange(-30,31)
        y=np.ones((61,a.FRAMES))
        self.assertEqual(a.clocks(y,shifts),{'8':0,'16':0,'24':0,'alternatives':52})
        y[np.abs(shifts)>=5,0]=np.nan
        self.assertIsNone(a.clocks(y,shifts))
        points=[[i,224.] for i in range(24)]
        y=np.ones((2,61,a.FRAMES))
        y[0,:,20]=np.nan
        y[1,:,91]=np.nan
        y[1,0,0]=.5
        y[1,1,0]=1.55
        cost,rms=a.compare(y,points)
        self.assertFalse(np.isfinite(cost[0]).any())
        self.assertFalse(np.isfinite(rms[1,:2]).any())
        self.assertTrue(np.all(cost[1,2:]==0))
        self.assertFalse(np.isfinite(a.compare(y,points[1:])[0]).any())
        with self.assertRaises(ValueError):a.compare(y,points[::-1])

    def test_fold_exclusion_and_ties(self):
        days=['D']*4+['E']*11
        v=[None,None,5,50000]+list(range(11))
        use=[True]*len(days)
        use[3]=False
        cuts=a.thresholds(v,days,use)
        self.assertEqual(list(cuts),[9]*4+[5]*11)
        self.assertEqual(list(a.thresholds([7],['A'],[True])),[-1])
        cost=np.array([[.5,.5+1e-13,np.inf],[np.inf,np.inf,np.inf]])
        groups=np.array([[[True,True,True],[False,True,True]]])
        ties=np.array([[[.8,.2,.9],[.1,.3,.2]]])
        self.assertEqual(a.winners(cost,groups,ties).tolist(),[[0,2]])

    def test_no_answer_and_hole(self):
        z=np.full((4,4,61),np.inf)
        z[0,0,[0,4]]=.01
        z[1,1,[2,7]]=.01
        z[2,:2,3]=.01
        flags=a.decisions(z,np.array([10000]*4),np.ones((1,4,4),bool),
                          np.array([1,2,3,4]),np.array([True]*4))
        for k in ('edge','unseen_midpoint','answer','correct'):
            self.assertEqual(flags[k].tolist(),[[True,False,False,False]])
        self.assertEqual(flags['wide'].tolist(),[[False,True,True,False]])
        self.assertEqual(flags['empty'].tolist(),[[False,False,False,True]])

    def test_release_counts_and_tampering(self):
        report=verify()
        self.assertEqual(report['total']['settings']['10000']['shared'],5)
        self.assertEqual(report['total']['settings']['10000']['24'],23)
        self.assertEqual(sum(r['n'] for r in report['days'].values()),40)
        rows=json.loads((ROOT/'results/allowance.json').read_bytes())['rows']
        prior=json.loads((ROOT/'results/prediction.json').read_bytes())['cohorts']['30']
        for key,value in [('budget',1),('high',3),('included',None),('wide',-1)]:
            bad=deepcopy(rows)
            bad[0]['fits']['learned'][key]=value
            with self.assertRaises(ValueError):checked_rows(bad,prior)
