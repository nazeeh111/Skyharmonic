"""Test summary arithmetic without requiring a private copy of the day."""
import json
from unittest import TestCase
from tools import check_performance as bench


class Performance(TestCase):
    def test_repeat_and_cost(self):
        a,b=bench.verify()
        for r in (a,b):
            self.assertEqual(r['measurements'],320)
            self.assertEqual(r['unique'],132)
            for metric in ('elapsed','cpu'):
                raw=r['queries']['scan'][metric][2]
                new=r['queries']['indexed'][metric][2]
                setup=r['build'][metric][2]
                self.assertAlmostEqual(raw/new,r['speed'][metric][0],places=3)
                self.assertAlmostEqual(raw/(new+setup),r['speed'][metric][1],places=3)

    def test_nearest_rank_and_blind_mutation(self):
        d=bench.measure([[1000000*n,n*1000] for n in range(1,11)])
        self.assertEqual(d['cpu'],[5.5,9,55])
        self.assertEqual(d['elapsed'],d['cpu'])
        raw=json.loads((bench.ROOT/'results/performance.json').read_bytes())[0]
        sample=raw['archive']['lookups']['observations'][0]
        sample['hits']=0
        with self.assertRaises(ValueError):bench.inspect(raw)
