"""Offline numerical controls, including both axes of each training fold."""
import unittest

import numpy as np

from sky.study import learning as l


class LearningTests(unittest.TestCase):
    def test_slant_and_amplitude(self):
        t=np.arange(-90.,101.,2.)
        track=np.stack([t,t*120,np.full_like(t,300),np.full_like(t,400)],axis=1)
        emission=np.linspace(-30,30,61)
        r=np.hypot(120*emission,500)
        ratio=340/(340+120**2*emission/r)
        actual=l.distance(track,emission+r/340,ratio)
        self.assertTrue(np.allclose(actual,r,rtol=1e-9))
        profiles=np.stack([ratio,actual])[None]
        points=[[i,210*ratio[i],180*ratio[i],3/r[i],2/r[i]] for i in range(61)]
        grid=np.tile(np.arange(61),(61,1))
        a=l.losses(profiles,grid,points)
        self.assertLess(a.max(),1e-7)
        profiles[0,0,58]=np.nan
        self.assertTrue(np.isnan(l.losses(profiles,grid,points)).all())
        profiles[0,0,58]=ratio[58]
        self.assertTrue(np.isfinite(l.losses(profiles,grid,[[*p[:3],0.,0.] for p in points])).all())

    def test_reverse_preserves_pairs(self):
        sample=np.linspace(.55,1.5,94)
        profiles=np.stack([sample,np.ones(94)])[None]
        points=[[i,200*sample[93-i],200*sample[93-i],1.,1.] for i in range(4,75,2)]
        grid=np.tile(np.arange(94),(61,1))
        self.assertLess(l.losses(profiles,grid,points,True).max(),1e-7)
        self.assertGreater(l.losses(profiles,grid,points).max(),.5)

    def test_folds_gradient_and_support(self):
        rng=np.random.default_rng(3416)
        x=rng.random((8,8,61,6))
        x[0,1,0]=np.nan
        x[1,1,5]=np.nan
        cols=np.full(8,5,dtype=int)
        ids=np.arange(6)
        for used in ((),(0,),(0,1,2,3,4,5)):
            a=l.training(x,ids,cols,used)
            self.assertEqual(a[0].shape,(5,6,61,len(used)))
            damaged=x.copy()
            damaged[:,6:]=np.inf
            damaged[6:]=np.nan
            b=l.training(damaged,ids,cols,used)
            for left,right in zip(a,b,strict=True):self.assertTrue(np.array_equal(left,right))
            for paired in (True,False):
                p=rng.uniform(.1,1,1+len(used))
                delta=1e-5*np.eye(len(p))
                value=lambda q:l.objective(q,*a,paired)[0]
                numeric=np.array([(value(p+d)-value(p-d))/2e-5 for d in delta])
                self.assertTrue(np.allclose(numeric,l.objective(p,*a,paired)[1],rtol=1e-6,atol=1e-8))
                params=l.fit(a,paired)
                self.assertTrue(np.all(params[1:]>=0))
                prediction=l.logits(x,np.tile(params,(8,1)),used)
                self.assertTrue(np.array_equal(np.isfinite(prediction),np.isfinite(x[...,0])))
        x[2,2,2,1]=np.nan
        with self.assertRaises(ValueError):l.training(x,ids,cols,(0,))

    def test_rejection_ties_and_high_scores(self):
        w=np.full((3,3,61),-np.inf)
        w[0,0,6]=12
        w[0,0,15]=12
        w[1,2,4]=12
        groups=np.ones((1,3,3),bool)
        ties=np.array([[[.1,.2,.3],[.2,.4,.8],[.1,.2,.05]]])
        cols=np.array([6,4,4])
        result=l.predict(w,groups,ties,cols,np.ones(3,bool))
        self.assertEqual(result['first'].tolist(),[[True,False,True]])
        self.assertEqual(result['joint'].tolist(),[[True,False,False]])
        self.assertEqual(result['wrong_high'].tolist(),[[False,True,False]])
        self.assertEqual(result['answer'].tolist(),[[False,True,False]])
        self.assertEqual(result['none'][0,2],1.)
        self.assertEqual(result['confidence'][0,2],0.)
        self.assertFalse(l.predict(w,groups,ties,cols,np.zeros(3,bool))['answer'].any())
