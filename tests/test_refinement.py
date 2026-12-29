"""Test error denominators, scoring and falsified records independently."""
from copy import deepcopy
import json
import unittest
from tools import check_refinement as analysis


class Refinement(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=json.loads((analysis.ROOT/'results/refinement.json').read_bytes())

    def test_two_conditions(self):
        groups=analysis.verify()
        for stress,(name,result) in enumerate(groups.items()):
            rows=[q for q in self.data['rows'] if q['stress']==bool(stress)]
            self.assertEqual(result['total'],24)
            self.assertEqual(result['answered'],22 if not stress else 20)
            self.assertEqual(sum(result['decisions'].values()),24)
            for key,c in result['controls'].items():
                self.assertEqual(sum(c[k] for k in analysis.DECISIONS),24)
                self.assertEqual(c['answer'],5 if key=='swapped' else 0)
            for metric in analysis.ERRORS:
                for method in analysis.METHODS:
                    v=sorted(analysis.outcome(r,method)[metric] for r in rows if r['decision']=='answer')
                    n=len(v)
                    self.assertEqual(result['scores'][method][metric],
                        [(v[n//2]+v[(n-1)//2])/2,v[(9*n+9)//10-1]])
            self.assertEqual(result['support'],[21,21,20] if not stress else [19,19,17])

    def test_paired(self):
        d=analysis.verify()['perturbed']
        self.assertEqual(d['paired']['grid_phase']['centimetres'],[15,0,5])
        self.assertEqual(d['scores']['phase']['centimetres'],[3436.5,8841])
        self.assertEqual(d['scores']['grid']['centimetres'],[6688,14785])
        self.assertEqual(d['scores']['phase']['milliseconds'],[175,425])
        self.assertEqual(analysis.distribution([]),[None,None])
        self.assertEqual(analysis.distribution([40,30,10]),[30,40])

    def test_damaged(self):
        def alter(f):
            data=deepcopy(self.data)
            f(data['rows'])
            with self.assertRaises(ValueError):analysis.recount(data)
        alter(lambda a:a.pop())
        alter(lambda a:a[0].update(seed=4102))
        alter(lambda a:a[0]['grid'].update(inside=False,centimetres=0,milliseconds=0))
        alter(lambda a:a[0]['phase'].update(shift_ms=2100))
        alter(lambda a:a[0]['phase'].update(kept=False))
        alter(lambda a:a[0]['phase'].update(checks=[]))
        alter(lambda a:a[0]['controls']['late'].update(adjusted=True))
        alter(lambda a:a[0].update(donor=4101))
        alter(lambda a:a[0].update(filename='private'))
        alter(lambda a:a[2].update(area=1))
