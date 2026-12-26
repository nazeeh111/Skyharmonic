"""Verify the reproducible simulation ledger, including hard negative cases."""
from pathlib import Path
import json
import unittest
from tools.check_scenes import ROOT, summarize, verify


class SceneResults(unittest.TestCase):
    def setUp(self):
        self.rows=json.loads((ROOT/'results/simulated.json').read_bytes())['rows']

    def test_summary(self):
        v=verify()
        self.assertEqual(v['first']['answers'],12)
        self.assertEqual(v['both']['covered'],12)
        self.assertEqual(v['drift']['answers'],0)
        self.assertEqual(v['missing']['false_omissions'],0)

    def test_truth_survives_required(self):
        self.rows[1]['both']['survived'][1]=False
        self.assertEqual(summarize(self.rows)['both']['covered'],11)

    def test_missing_has_no_source(self):
        self.rows[0]['missing']['survived'][1]=True
        with self.assertRaises(ValueError):
            summarize(self.rows)

    def test_refusal_and_counts(self):
        with self.assertRaises(ValueError):
            summarize(self.rows[:-1])
        self.rows[0]['drift']['area']=0
        with self.assertRaises(ValueError):
            summarize(self.rows)
