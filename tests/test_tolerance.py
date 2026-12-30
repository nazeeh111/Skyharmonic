"""The numerical audit covers the teaching arrays and the synthetic ledger."""
import copy
import json
import unittest

from tools import check_tolerance as check
from tools import tolerance_exact


class Tolerance(unittest.TestCase):
    def test_exact_landmarks(self):
        data=json.loads((check.ROOT/'web/assets/tolerance.json').read_bytes())
        self.assertEqual(data,tolerance_exact.teaching())
        self.assertEqual(data['3'][1][4:6],[565833031,56131166])
        self.assertEqual(data['2'][1][0],30416964)
        self.assertEqual(data['3'][1][0],671472082)

    def test_control_and_session_denominators(self):
        q=check.verify()
        self.assertEqual(q['scheduled'],320)
        for k in check.ARMS:
            arm=q['arms'][k]
            self.assertEqual(sum(arm['counts'].values()),64)
            self.assertLessEqual(arm['both'][3],arm['common'])
            self.assertLessEqual(arm['common'],arm['tests'])
            if k in ('two','three'):
                self.assertEqual(sum(arm['pairs'].values()),arm['common'])
                for nominal,worst in arm['hits']:
                    self.assertLessEqual(worst,nominal)
                    self.assertLessEqual(nominal,arm['common'])

    def test_mutations(self):
        data=json.loads((check.ROOT/'results/tolerance.json').read_bytes())
        clean=next(r['arms']['three'] for r in data['rows'] if r['arms']['three']['decision']=='answer')
        def fail(edit):
            row=copy.deepcopy(clean)
            edit(row)
            with self.assertRaises(ValueError):check.check_row('three',row)
        fail(lambda r:r['weights'].pop())
        fail(lambda r:r['weights'][1][0].__setitem__(2,1))
        fail(lambda r:r['weights'][5][1].__setitem__(0,check.SCALE))
        fail(lambda r:r['weights'][4][1].__setitem__(1,4))
        fail(lambda r:r['retained'].__setitem__(0,check.SCALE+1))
        fail(lambda r:r['errors'][0].__setitem__(3,not r['errors'][0][3]))
        with self.assertRaises(ValueError):check.check_row('exchange',clean)
        truncated=copy.deepcopy(data)
        truncated['rows'].pop()
        with self.assertRaises(ValueError):check.recount(truncated)
        data['entries'][0][1]='0'*64
        with self.assertRaises(ValueError):check.recount(data)
