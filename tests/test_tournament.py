"""Exact counting, physical scores and holdout-free clock slices."""
import itertools
from math import comb
import unittest

import numpy as np
from sky.study import tournament as t
from tools import check_tournament as counts


class Counts(unittest.TestCase):
    def test_dominance_combinatorics(self):
        rng=np.random.default_rng(77041)
        for n in (6,9,12):
            ids=np.arange(n)
            for z in range(14):
                own=int(z%n)
                tie=rng.permutation(n)
                raw=rng.normal(size=(3,n,61))
                # Include unsupported paths, repeated scores and edge clocks.
                raw[:,0]=raw[:,2]
                raw[:,1,5:45]=-np.inf
                raw[:,3,:]=-np.inf
                if z%3==0:
                    raw.fill(-np.inf)
                    raw[:,:,9]=rng.normal(size=(3,n))
                clock=int(rng.integers(61))
                q=t.query(raw,tie,True,own,clock)
                choices=t.choose(raw)
                for k in (2,5):
                    for tol in (0,2):
                        expected=[0,0,0,0]
                        ranks=dict.fromkeys(t.METHODS,0)
                        joint=dict.fromkeys(t.METHODS,0)
                        opponents=[i for i in ids if i!=own]
                        for kind,m in enumerate((k-1,k-1,k)):
                            for foes in itertools.combinations(opponents,m):
                                group=(*foes,own) if kind==0 else foes
                                lead={name:min(group,key=lambda j:(-x[j],tie[j]))
                                      for name,(x,_) in choices.items()}
                                if not kind:
                                    for name,winner in lead.items():
                                        ranks[name]+=int(winner==own)
                                        if (winner==own and np.isfinite(choices[name][0][winner])
                                            and np.any(np.isfinite(raw[0,winner]))
                                            and abs(choices[name][1][winner]-clock)<=2):
                                            joint[name]+=1
                                a=lead['pitch']
                                z=choices['interval'][1][a]
                                if (a==lead['direction']==lead['interval'] and
                                    np.isfinite(choices['interval'][0][a]) and
                                    all(abs(choices[name][1][a]-z)<=tol for name in ('pitch','direction'))):
                                    if kind==0:
                                        expected[0]+=1
                                        expected[1]+=int(a==own and abs(z-clock)<=2)
                                    else:expected[kind+1]+=1
                        self.assertEqual(counts.agreements(q,k,tol),expected)
                        for i,name in enumerate(t.METHODS):
                            rank,hit=q['r'][i]
                            self.assertEqual(ranks[name],comb(rank,k-1))
                            self.assertEqual(joint[name],hit*comb(rank,k-1))

    def test_perturbed_clock_edges_and_holes(self):
        values=np.full((3,4,121),-np.inf)
        values[:,0,29]=values[:,0,91]=1e6
        values[:,0,30]=1.
        values[:,1,[58,62]]=1.05
        values[:,2,88]=1.6
        data=values[:,:,30:91].copy()
        got=t.choose(data)
        self.assertEqual(got['interval'][1][:3].tolist(),[0,28,58])
        self.assertTrue(np.isneginf(got['interval'][0][-1]))
        self.assertEqual(got['interval'][0].argmax(),2)
        values[:,0,[29,91]]=0
        np.testing.assert_array_equal(t.choose(values[:,:,30:91])['interval'][0],got['interval'][0])
        self.assertTrue(np.isneginf(t.choose(np.full_like(data,-np.inf))['interval'][0]).all())

    def test_silent_tie(self):
        empty=np.full((3,40,61),-np.inf)
        q=t.query(empty,np.arange(40),True,0,30)
        r=counts.count([q])
        self.assertEqual(r['scores']['pitch'],[82251,0,0,0])
        self.assertEqual(r['empty'],82251)
        self.assertEqual(r['agree'],[0,0,0,0])
        self.assertEqual(r['possible'],0)

    def test_reverse_irregular_gaps(self):
        profile=np.empty((3,574))
        for i in range(3):profile[i]=1+np.arange(574)*(.0001+.0002*i)
        indices=(list(range(16))+[23,27,31,39,54,60,69,74,88,91])
        data=[[j,177+1.3*j] for j in indices]
        class Probes:
            def statistics(self,x):
                scale=2**x
                np.testing.assert_allclose(scale[0],profile[0,93-np.asarray(indices)])
                return np.zeros((len(x),3))
        a=t.measurements(profile,data,Probes(),True)
        self.assertEqual(a.shape,(3,3,121))

    def test_counts_and_checks(self):
        if not (counts.RESULTS/'tournament.json').exists():self.skipTest("No published table in this tree")
        a=counts.verify()
        self.assertEqual(sum(v['tests'] for v in a['days'].values()),200692440)
        self.assertEqual(a['sizes']['40']['tests'],2440)
        for field in ('gains','losses','same','empty','tests','support','possible'):
            for key in ('days','clocks','records'):
                b=a[key]
                self.assertEqual(sum(r[field] for r in (b.values() if key=='days' else b)),a['sizes']['5'][field])
