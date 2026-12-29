"""Offline timing and geometry controls on fully artificial opportunities."""
import json
import unittest
from dataclasses import replace

import numpy as np

from sky.study import choice as c
from sky.study.estimator import Belief,Forecast,Reading


def flight(i,start,receipt=0,along=0.,speed=90.,height=1000.,cross=0.):
    return Forecast(i,receipt,receipt,start,start+120,start+60,
                    float(np.cos(along)),float(np.sin(along)),cross,height,float(speed))


def inspect(f,t):
    if t!=f.complete:raise AssertionError('early observation')
    return Reading(f.tc+3,90,1000,f.tag!=1)


class ChoiceTests(unittest.TestCase):
    def test_schedule_equivalence(self):
        options=[flight(0,5,5),flight(1,6,4,height=500),flight(2,125,125),
                 flight(3,125,125,height=500),flight(4,2580,2579),
                 flight(5,2581,1),flight(6,8,8.01)]
        for rule in c.replay.POLICIES:
            raw,w=c.replay.replay(options,lambda f,t,m:inspect(f,t),rule)
            data,score,_,_=c.schedule(options,inspect,rule)
            self.assertEqual(c.stable(raw),c.stable(data))
            self.assertEqual(data['eligible'],5)
            self.assertTrue(np.array_equal(w,score))
            if rule=='all':
                self.assertEqual(data['log'][-1]['complete'],2700)
                self.assertEqual(data['inspections'],5)
                self.assertEqual(data['log'][2]['previous_features'],1)
            if rule=='geometry':
                self.assertEqual(data['log'][0]['tag'],1)
                self.assertTrue(data['log'][0]['discard'])
                self.assertEqual(data['log'][0]['decision'],5)
                self.assertEqual(data['inspections'],3)
        empty=c.schedule([],inspect,'defer')[0]
        self.assertEqual(empty['reason'],'no eligible pass')
        self.assertEqual(empty['wait_s'],2700)

    def test_expired_does_not_pass(self):
        p=flight(0,5,3)
        log=c.schedule([p],inspect,'next')[0]['log']
        c.audit(log,[p])
        log[0]['decision']=6
        with self.assertRaises(ValueError):c.audit(log,[p])
        self.assertFalse(c.eligible([flight(1,5,5.000001)]))
        self.assertTrue(c.eligible([flight(1,5,5)]))

    def test_changed_future_does_not_leak(self):
        p=flight(3,60,20)
        local=[[i,(i-120)*110,70,1010] for i in (90,100,114,120,124,130)]
        a=c.refit(p,local,60)
        b=c.refit(p,local[:-2]+[[124,100,150,1600],[130,-300,2000,0]],60)
        self.assertEqual(a,b)
        self.assertAlmostEqual(a.speed,110)
        self.assertAlmostEqual(a.height,1010)
        self.assertAlmostEqual(a.tc,120)
        self.assertAlmostEqual(a.b,70)
        self.assertIs(c.refit(p,[],0),p)
        self.assertIs(c.refit(p,[local[0],local[-1][:1]+[0,0,0]],0),p)
        options=[p,flight(4,70,50),flight(5,75,69)]
        for policy in c.POLICIES:
            left=c.schedule(options,inspect,policy)[0]
            right=c.schedule(options,lambda f,t:Reading(f.tc,80,500,False),policy)[0]
            self.assertEqual([r['tag'] for r in left['log']],[r['tag'] for r in right['log']])

    def test_tie_and_defer(self):
        x,y=np.full((2,c.PAIRS),-1406.25),np.full((2,c.PAIRS),-1406.25)
        x[1]=1406.25;y[1]=1406.25
        # This replay adds its artificial clock error to arrival time.
        shift=np.full_like(x,18.)
        shift[1]=-18.
        for angle in (0.,np.pi/2):
            p=flight(1,0,speed=78.125,along=angle)
            self.assertEqual(c.separation(p,(x,y,shift)),(512,256,256,0))
        p=flight(1,0,speed=78.125*np.sqrt(2),along=3*np.pi/4)
        self.assertEqual(c.separation(p,(x,y,shift)),(512,256,256,256))
        options=[flight(j,50+j,height=8100.) for j in range(4)]
        self.assertEqual(c.schedule(options,inspect,'defer')[-1],4)
        self.assertEqual(c.schedule(options,inspect,'reach')[0]['inspections'],3)
        self.assertTrue(c.plan('defer',options,[],Belief(),options[0])[0] is None)

    def test_roundtrip_including_policy_diagnostics(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        packet=flight(0,70,8)
        value=inspect(packet,packet.complete)
        case=dict(id='G01',cohort='background',donor_missing=False,packets=[packet],
                  reports={0:[]},obs={0:dict(curve=value,swap_curve=value)},distractors=[])
        with TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            path=Path(tmp)
            data=c.run_case(case,6,path)
            self.assertEqual(json.loads(c.canonical(data)),data)
            self.assertEqual(len(data['rows']),32)
            c.lock(path/'case.json',data)

    def test_gates_recomputed(self):
        p=flight(4,60,speed=170.)
        pts=[[j,(j-120)*90,0,1000] for j in (100,115,120,130,140)]
        for tracks,expected in [({},0),({4:pts},1)]:
            result=c.ceiling([p],inspect,tracks,0)
            self.assertEqual(result['used'],expected)
            self.assertEqual(result['tested'],expected)
        self.assertEqual(c.ceiling([flight(j,2*j) for j in range(5)],inspect,{},0)['tested'],14)
