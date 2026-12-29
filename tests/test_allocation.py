import unittest
from collections import Counter
from itertools import product
from unittest.mock import patch
from sky.study.allocation_counts import histogram,summarize


class AssignmentCounts(unittest.TestCase):
    def test_moments_and_relabeling(self):
        for n,m in [(2,1),(4,2),(6,3),(8,4)]:
            schedules=[s for s in product(range(m),repeat=n) if all(s.count(i)==n//m for i in range(m))]
            for rows in (
                    [[0]*m for _ in range(n)],
                    [[1]*m for _ in range(n)],
                    [[int(j==m-1) for j in range(m)] for _ in range(n)],
                    [[int(i%2==0)]*m for i in range(n)],
                    [[int((i+3*j+i*j)%5>=2) for j in range(m)] for i in range(n)]):
                counts=Counter(sum(rows[i][j] for i,j in enumerate(order)) for order in schedules)
                h=histogram(rows)
                self.assertEqual(h,[counts[i] for i in range(n+1)])
                self.assertEqual(h,histogram(rows[::-1]))
                self.assertEqual(h,histogram([r[::-1] for r in rows]))
                self.assertEqual(h[::-1],histogram([[1-v for v in r] for r in rows]))
                from statistics import median
                self.assertEqual(summarize(rows)['median'],median(counts.elements()))

    def test_station_only_is_a_flat_distribution(self):
        v=summarize([[0,0,0,1] for _ in range(32)])
        self.assertEqual(v['low'],8)
        self.assertEqual(v['high'],8)
        self.assertEqual(v['mean'],8)
        self.assertGreater(int(v['n']),2**53)

    def test_validation(self):
        for table in ([],[[0,1]],[[2]],[[1,0],[0]]):
            with self.assertRaises(ValueError):histogram(table)


class CrossedSites(unittest.TestCase):
    def test_four_positions_one_window_clock(self):
        from sky.study.allocation import crossed
        from sky.study.choice import generated
        demo=generated()
        def substitute(data,j,delay,records,listener,shift,mode):
            self.assertEqual((delay,mode),(6,'short'))
            return dict(id=f'G{j+1:02d}',site=f'S{j%4+1}',truth=listener,shift=shift,obs=(listener,shift))
        with patch('sky.study.background.data_for',side_effect=substitute):
            for j in range(32):
                for i in range(4):
                    v=crossed([],j,i,demo,[])
                    self.assertEqual(v['site'],'S'+str(i+1))
                    self.assertEqual(v['obs'],(demo[i][0],demo[j][1]))
                    self.assertNotIn('truth',v)
                    self.assertNotIn('shift',v)

    def test_primary_forecast_only(self):
        from sky.study.estimator import Forecast,Reading
        from sky.study.allocation import packets,evaluate_row
        from sky.study.common import canonical
        import json
        f=Forecast(0,6.,0.,22.,142.,82.,1.,0.,0.,1200.,120.)
        obs={0:{'curve':Reading(86.,120.,1200.)}}
        for forecast in ([],[f]):
            data=packets({'packets':forecast,'obs':obs})
            self.assertEqual(json.loads(canonical(data)),data)
            self.assertEqual(data['opportunities'],len(forecast))
            self.assertEqual(data['ceiling']['tested'],len(forecast))
            for result in data['policies'].values():
                evaluate_row(result,(0.,0.),0.)
                self.assertNotIn('point',result)
                self.assertNotIn('mask',result)
                self.assertEqual(result['used'],len(forecast))
