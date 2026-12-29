from copy import deepcopy
import json
from unittest import TestCase
from tools import check_turning as experiment


class TurningBenchmark(TestCase):

    def test_decisions(self):
        r=experiment.verify()
        self.assertEqual(r['answered'],16)
        self.assertEqual(r['decisions'],dict(first=1,second=7,conflict=0,answer=16))
        self.assertEqual(r['controls']['slip']['answer'],8)
        self.assertEqual(r['controls']['slip']['kept'],[8]*3)
        for k in ('removed','swapped'):self.assertEqual(r['controls'][k]['answer'],0)
        self.assertEqual(r['scores']['phase']['centimetres'],[7660.5,38989])
        self.assertEqual(r['scores']['curve']['centimetres'],[5415.5,16410])
        self.assertEqual(r['paired']['phase_curve']['milliseconds'],[8,0,8])
        self.assertTrue(r['paired']['phase_curve']['centimetres_positive'])
        self.assertFalse(r['paired']['phase_curve']['milliseconds_positive'])
        self.assertTrue(r['paired']['grid_phase']['centimetres_positive'])
        self.assertTrue(r['paired']['grid_phase']['milliseconds_positive'])

    def test_integrity(self):
        original=json.loads((experiment.ROOT/'results/turning.json').read_bytes())
        def alter(change):
            data=deepcopy(original)
            change(data['rows'])
            with self.assertRaises(ValueError):experiment.recount(data)
        alter(lambda r:r.pop(1))
        alter(lambda r:r[0].update(seed=8202))
        alter(lambda r:r[0].update(kept=[True,True,False]))
        alter(lambda r:r[0].update(movement=[0,0]))
        alter(lambda r:r[0]['errors']['curve'].update(inside=False))
        alter(lambda r:r[1].update(area=10))
        alter(lambda r:r[0]['controls']['swapped'].update(kept=[True]*3))
        alter(lambda r:r[0]['controls'].pop('slip'))
