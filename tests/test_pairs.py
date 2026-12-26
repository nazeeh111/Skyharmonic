"""These checks must also run from the offline scorer without a web server."""
import json
import unittest
from tools.check_pairs import ROOT, check_ledger, illustration, summarize, verify


class PairChecks(unittest.TestCase):
    def setUp(self):
        self.rows=json.loads((ROOT/'results/pairing.json').read_bytes())['rows']
        self.prior=json.loads((ROOT/'results/simulated.json').read_bytes())['rows']

    def test_repeated_cases_and_new_group(self):
        reports=verify()
        self.assertEqual(reports["101"]["both"]["answers"],12)
        self.assertEqual(reports["701"]["both"]["sessions"],12)
        for start in ("101","701"):
            self.assertEqual(reports[start]["shifted"]["qualified"],0)

    def test_chart_matches_the_fitted_demo(self):
        d=illustration()
        self.assertEqual((len(d['places']),len(d['times']),len(d['pairs'])),(86,57,238))
        self.assertAlmostEqual(sum(v for _,_,v in d['pairs']),d['share'])
        self.assertAlmostEqual(d['share'],.86080108)
        self.assertTrue(all(0<v<=min(d['times'][j],d['places'][i])+1e-12 for i,j,v in d['pairs']))

    def test_absent_and_mispaired_rows(self):
        with self.assertRaises(ValueError):
            summarize(self.rows[:-1],self.prior)
        self.rows[11]['donor']=701
        with self.assertRaises(ValueError):
            summarize(self.rows,self.prior)

    def test_changes_to_individual_decisions_fail_the_release_check(self):
        for seed,selection in ((103,('first','joint','hit')),(106,('swapped','answered'))):
            with self.subTest(seed=seed):
                data=json.loads((ROOT/'results/pairing.json').read_bytes())
                entry=next(r for r in data['rows'] if r['seed']==seed)
                for part in selection[:-1]:
                    entry=entry[part]
                key=selection[-1]
                entry[key]=not entry[key]
                with self.assertRaises(ValueError):
                    check_ledger(data)

    def test_bad_weights_or_counts(self):
        for key,value in [('share',.79),('share',float('nan')),('possible',True),('supported',0)]:
            with self.subTest(key=key):
                fit=self.rows[0]['first']
                before=fit[key]
                fit[key]=value
                with self.assertRaises(ValueError):
                    summarize(self.rows,self.prior)
                fit[key]=before
        fit['joint']['zero']=1
        with self.assertRaises(ValueError):
            summarize(self.rows,self.prior)

    def test_control_cannot_answer_without_fit(self):
        self.rows[0]['missing']={'qualified':False,'answered':True}
        with self.assertRaises(ValueError):
            summarize(self.rows,self.prior)

    def test_refusal_preserves_denominator(self):
        self.rows[-1]['both']={'answered':False}
        report=summarize(self.rows,self.prior)['701']['both']
        self.assertEqual(report['sessions'],12)
        self.assertLessEqual(report['answers'],11)
