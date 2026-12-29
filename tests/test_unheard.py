import copy
import json
import unittest
from tools import check_unheard as u


class Unheard(unittest.TestCase):
    def test_totals(self):
        data=u.verify()
        self.assertEqual(list(data),['stable','perturbed','turning'])
        for k,good,bad in [('stable',23,22),('perturbed',22,21),('turning',21,21)]:
            r=data[k]
            self.assertEqual(r['intact']['paired'][0],good)
            self.assertEqual(r['swapped']['paired'][0],bad)
            for v in r.values():
                self.assertEqual(sum(v['observed'].values()),24)
                self.assertEqual(sum(v['paired']),v['observed']['graded'])
        self.assertEqual(data['turning']['intact']['band']['both'],166)
        self.assertEqual(data['turning']['intact']['pairs'],391)
        q=data['turning']['slip']
        self.assertEqual((q['answered'],q['stronger_answers'],q['checks'],q['zero'],q['target'],q['exact'],q['opposite'],q['flagged_answers']),(8,8,16,6,15,5,3,2))
        for k in ('stable','perturbed'):
            self.assertEqual(data[k]['late']['observed']['graded'],0)
            self.assertIsNone(data[k]['late']['mean_gain'])

    def test_bad_ledgers(self):
        def read(name):
            return json.loads((u.ROOT/'results'/name).read_bytes())
        original=read('unheard-turning.json')
        reference=read('turning.json')
        for bad in [
            lambda r:r.pop(),lambda r:r[0].update(seed=8202),
            lambda r:r[0]['grades']['intact'].update(status='paths'),
            lambda r:r[0]['grades']['slip'].update(inside=[100]*4),
            lambda r:r[0]['grades']['intact']['clocks'].update(count=0),
            lambda r:r[0]['grades']['swapped'].update(kept=[1]*4),
            lambda r:r[0]['grades']['swapped'].update(decision='answer'),
            lambda r:r[0]['grades'].pop('removed')]:
            obj=copy.deepcopy(original);bad(obj['rows'])
            with self.assertRaises(ValueError):u.recount(obj,reference,'turning')
