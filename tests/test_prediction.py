"""Tests of public ledgers only. Never opens a research bundle."""
from copy import deepcopy
import json
from pathlib import Path
import unittest
from tools.check_prediction import checked_rows, ordered, verify


ROOT=Path(__file__).resolve().parents[1]


class PredictionRows(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=json.loads((ROOT/'results/prediction.json').read_text())['cohorts']
        cls.prior=json.loads((ROOT/'results/waveforms.json').read_text())['raw']['cohorts']

    def check_current(self,rows):
        checked_rows(rows,self.prior['30']['rows'])

    def test_methods_and_days(self):
        report=verify()['30']
        self.assertEqual(report['queries'],40*512)
        self.assertEqual(report['ordered_range_pp'],[1.025,13.092])
        self.assertEqual(report['ordered']['within2'],27)
        self.assertEqual(report['ordered']['initial2'],4)
        self.assertEqual(report['ordered_by_day'][-1]['n'],18)
        self.assertEqual(report['ordered_by_day'][-1]['answered_files'],0)
        self.assertEqual(report['ordered']['answered_files'],3)
        self.assertEqual(report['ordered']['correct'],512)
        self.assertEqual(report['ordered']['answered'],608)
        self.assertEqual(report['ordered']['omitted'],96)
        self.assertEqual(report['ordered']['swapped'],121)

    def test_joint_requires_correct_clock_and_path(self):
        rows=deepcopy(self.data['30'])
        bad=next(r['ordered'] for r in rows if r['ordered']['hits'] and (r['ordered']['error'] or 0)>2)
        self.assertEqual(bad['joint2'],0)
        bad['joint2']=bad['hits']
        with self.assertRaisesRegex(ValueError,'joint clock'):self.check_current(rows)

    def test_reversal_and_support(self):
        for key in ('reverseAhead','otherAhead'):
            rows=deepcopy(self.data['30'])
            d=next(r['diagnostic'] for r in rows if r['diagnostic'].get('reverseAhead'))
            d[key]=not d[key]
            with self.assertRaisesRegex(ValueError,'lead'):self.check_current(rows)
        rows=deepcopy(self.data['30'])
        d=next(r['diagnostic'] for r in rows if r['diagnostic'].get('observed'))
        d['flightValid']=d['observed']-1
        with self.assertRaisesRegex(ValueError,'unsupported diagnostic'):self.check_current(rows)

    def test_all_files_and_controls(self):
        with self.assertRaisesRegex(ValueError,'40 signals'):self.check_current(self.data['30'][1:])
        rows=deepcopy(self.data['30'])
        negative=next(r['ordered'] for r in rows if not r['ordered']['qualified'])
        negative['swapped']=1
        with self.assertRaisesRegex(ValueError,'eligibility'):self.check_current(rows)
        rows=deepcopy(self.data['30'])
        rows[0]['ordered']['late_supported']=0
        rows[0]['ordered']['late']=1
        with self.assertRaisesRegex(ValueError,'unsupported control'):self.check_current(rows)

    def test_unsupported_source_and_removal(self):
        rows=deepcopy(self.data['30'])
        item=next(r['ordered'] for r in rows if r['ordered']['error'] is None)
        item['supported']=510
        item['omitted_supported']=511
        with self.assertRaisesRegex(ValueError,'removal created'):self.check_current(rows)
        item['supported']=512
        item['hits']=512
        with self.assertRaisesRegex(ValueError,'unsupported ordered source'):self.check_current(rows)

    def test_earlier_baselines(self):
        rows=deepcopy(self.data['30'])
        rows[0]['hits']['spectrum']+=1
        with self.assertRaisesRegex(ValueError,'baseline'):self.check_current(rows)
        self.assertEqual(ordered(self.data['30'])['supported_files'],36)
        self.assertEqual(ordered(self.data['0'])['supported_files'],35)
