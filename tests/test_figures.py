"""Analytic and synthetic unit tests. The original field sources are never needed."""
import unittest
import numpy as np
from sky.study.figures import calibration,frequency_plot,reconstruct
from sky.study.refit import predict,refit
from sky.study.figure_tracks import gate
from sky.study.event import closest,contests,time_loss,experiment


class PublishedFigures(unittest.TestCase):
    def test_signed_axis_and_vector_markers(self):
        x=calibration([30,40,50],[-2,0,2])
        self.assertAlmostEqual(x(45),1)
        with self.assertRaises(ValueError):calibration([0,10,20],[0,5,12])
        ops=[]
        for a in (0,20,40):ops.extend([([a,0],b'm'),([a,100],b'l')])
        ops.append(([],b'S'))
        for b in (0,50,100):ops.extend([([0,b],b'm'),([40,b],b'l')])
        ops.extend([([[str(k)]],b'TJ') for k in [0,5,10,900,950,1,'000']])
        for pt in ([0,100],[10,95],[40,50]):
            ops.extend([([],b'c'),([],b'h'),(pt,b'm'),([],b'B')])
        self.assertEqual(frequency_plot(ops),([0,2.5,10],[1000,995,950]))
        with self.assertRaises(ValueError):frequency_plot(ops[2:])

    def test_analytic_recovery_and_time_order(self):
        t=np.linspace(0,64,321)
        received=predict(t,236.,89.,1325.,31.)
        result=refit(t,received)
        self.assertTrue(np.allclose(result['par'],[236,89,1325,31],atol=1e-5))
        self.assertLess(result['rms_hz'],1e-6)
        self.assertGreater(refit(t,received,travel=False)['rms_hz'],.01)
        with self.assertRaises(ValueError):refit(t[::-1],received)
        self.assertIsNone(refit(t,received[::-1]))

    def test_profile_kinematics_and_rejections(self):
        q=np.arange(-10,11,2)
        times=q+np.hypot(q*100,1200)/340
        panel=dict(t=times,v=np.full(len(q),100.),h=np.full(len(q),1200.),
                   xy=[[100*u,0] for u in [-10,-8,-4,0,4,8,10]])
        path,_,_=reconstruct(panel)
        self.assertTrue(np.allclose([row[0] for row in path],[-10,-8,-4,0,4,8,10]))
        with self.assertRaises(ValueError):reconstruct(dict(panel,v=np.full(len(q),35.)))
        with self.assertRaises(ValueError):reconstruct(dict(panel,xy=[]))

    def test_arrival_time_and_clock_uncertainty(self):
        track=np.array([[0.,-1000.,0.,680.],[10.,1000.,0.,680.],[200.,0.,0.,340.]])
        self.assertAlmostEqual(closest(track),7.)
        with self.assertRaises(ValueError):closest(track[1:])
        delta=np.array([-35.,-8.,0.,8.,35.])
        for slack in (0,30):
            loss=time_loss(delta,slack)
            self.assertTrue(np.allclose(loss,loss[::-1]))
            self.assertLess(loss[2],loss[0])
        self.assertLess(time_loss(np.array(20.),30),.001)
        self.assertGreater(time_loss(np.array(20.),0),40)

    def test_disjoint_donors_and_shared_event(self):
        group,donor,offset,ties=contests(40,9,417)
        self.assertTrue((group.sum(axis=-1)==5).all())
        self.assertTrue(np.array_equal(np.sort(donor,axis=-1),np.tile(np.arange(40),(9,1))))
        self.assertFalse(group[np.arange(9)[:,None],np.arange(40),donor].any())
        self.assertTrue(np.all(np.abs(offset)<=1))
        self.assertEqual(ties.shape,group.shape)
        # Every synthetic arrival is identical. Only the speed can resolve it.
        t=np.zeros(40)
        ref=np.column_stack((np.linspace(80,280,40),np.full(40,1200.)))
        story=experiment(t,t,ref,ref,ref,[str(i%6) for i in range(40)])
        for cohort in story.values():
            methods=cohort['methods']
            self.assertEqual(methods['curve']['rate'],1.)
            self.assertEqual(methods['curve'],methods['speed'])
            self.assertEqual(methods['event'],methods['slant'])
            self.assertEqual(methods['event']['rate'],methods['clock']['rate'])
            self.assertLess(methods['swap']['rate'],.25)

    def test_hold_date_excludes_entire_day(self):
        days=['D1','D1','D2','D2']
        costs=np.array([[.002,.02,.03,.04],[.02,.002,.03,.04],[.03,.03,.002,.025],[.03,.03,.025,.002]])
        result=gate(costs,costs<.03,days)
        self.assertTrue(all(r['strict_hit'] for r in result))
        costs[2,3]=.001
        self.assertFalse(gate(costs,costs<.03,days)[0]['strict_answer'])
