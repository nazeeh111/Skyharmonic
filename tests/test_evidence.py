"""Independent checks on both published studies, without numerical libraries."""
from pathlib import Path
import json
from tempfile import TemporaryDirectory
import unittest

from tools.check_evidence import ROOT,check_arm,learning,limits


class PublicEvidenceTests(unittest.TestCase):
    def test_counts(self):
        a=learning()
        self.assertEqual(a['total']['queries'],40*512)
        self.assertEqual(a['total']['admitted'],0)
        self.assertEqual(a['total']['accepted'],2939)
        for k,s in a['total']['methods'].items():
            for column in ('first','joint','answer','correct','high','wrong_high'):
                self.assertEqual(s[column],sum(d['methods'][k][column] for d in a['days'].values()))
            self.assertEqual(s['brier'],s['conditional'])
        self.assertEqual(a['total']['methods']['positive']['controls']['omitted'],[1576,1])
        self.assertEqual(a['total']['methods']['full']['answer'],0)

    def test_narrow_wrong_answers_and_discretization(self):
        a=limits()
        self.assertEqual(a['total']['swapped']['levels'][3]['seeds'],[701,702])
        self.assertEqual(a['total']['both']['levels'][1]['lost'],6)
        for key in ('both','first','omitted','late','swapped','drift'):
            for pair in zip(*(a[g][key]['levels'] for g in ('total','earlier','later')),strict=True):
                total,start,end=pair
                for measure in total:self.assertEqual(total[measure],start[measure]+end[measure])

    def test_ledger_guards(self):
        with TemporaryDirectory() as temp:
            dest=Path(temp)/'copy.json'
            for name,fn in [('learning',learning),('limits',limits)]:
                data=json.loads((ROOT/'results'/(name+'.json')).read_bytes())
                dest.write_bytes(json.dumps(data).encode())
                with self.assertRaises(ValueError):fn(dest)
        arm={'screen':True,'min':50,'clock':100,'place':100,'levels':
             [[0,0,0,0,0],[1,1,1,0,0]]+[[3,2,2,4,6]]*3}
        check_arm(arm,False)
        with self.assertRaises(ValueError):check_arm({**arm,'clock':50},False)
        with self.assertRaises(ValueError):check_arm({**arm,'place':None},False)
        arm['levels'][3]=[2,3,1,4,0]
        with self.assertRaises(ValueError):check_arm(arm,False)
