"""Negative tests for anonymous Sound match summaries. No audio or network."""
from copy import deepcopy
import unittest

from tools.verify import read, window_summary, control_summary


class MatchReports(unittest.TestCase):
    def setUp(self):
        self.rows = read('transfer-check.json')['transfer']
        self.audit = read('traffic-audit.json')['transfer']

    def test_marginals_do_not_prove_joint_support(self):
        baseline = window_summary(self.rows, 'transfer')
        changed = deepcopy(self.rows)
        row = next(r for r in changed if r['retained'] and r['joint'] and r['spatial'] and r['temporal'])
        row['joint'] = False
        after = window_summary(changed, 'transfer')
        self.assertEqual(after['spatial'], baseline['spatial'])
        self.assertEqual(after['temporal'], baseline['temporal'])
        self.assertEqual(after['paired_coverage'] + 1, baseline['paired_coverage'])

    def test_abstentions_and_omissions(self):
        row = next(r for r in self.rows if not r['generated'])
        self.assertFalse(row['answered'])
        self.assertIsNone(row['missing'])
        row['missing'] = False
        with self.assertRaises(ValueError):
            window_summary(self.rows, 'transfer')
        row['missing'] = None
        row['area'] = 0
        with self.assertRaises(ValueError):
            window_summary(self.rows, 'transfer')

    def test_skipped_controls_do_not_count_as_rejections(self):
        groups = control_summary(self.rows, self.audit)
        self.assertEqual(sum(groups['primary'].values()), len(self.rows))
        i = next(i for i, r in enumerate(self.rows) if not r['proposed'])
        self.assertEqual(self.audit[i]['wrong'], 'signal')
        self.audit[i]['wrong'] = 'compared'
        with self.assertRaises(ValueError):
            control_summary(self.rows, self.audit)

    def test_every_window_has_one_row(self):
        with self.assertRaises(ValueError):
            window_summary(self.rows[1:], 'transfer')
        self.rows[0] = self.rows[1]
        with self.assertRaises(ValueError):
            window_summary(self.rows, 'transfer')
