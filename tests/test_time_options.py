"""Tamper checks for the exploratory conditioning of original trials."""
import copy
import json
import unittest
from tools import check_time_options as options

class TimeOptions(unittest.TestCase):
    def test_immutable_cases(self):
        q=options.verify()
        self.assertEqual(len(q['rows']),64)
        self.assertEqual(sum(v['answers'] for v in q['arms'].values()),48)
        self.assertEqual(q['arms']['three']['lost'],6)
        self.assertEqual(q['arms']['two']['lost'],13)

    def test_example_witness(self):
        rows=options.exhibit()['rows']
        self.assertEqual([sum(s['hits'][i] for s in rows) for i in (0,1)],[11,6])
        rescue=[s for s in rows if s['other']]
        self.assertEqual(len(rescue),1)
        self.assertEqual(rescue[0]['seed'],31214)
        self.assertEqual(rescue[0]['other'],[7233,346])
        self.assertTrue(all(q['weights'][1]>q['weights'][0] for q in rows))

    def test_timing_and_rejection(self):
        raw=json.loads((options.ROOT/'results/time-options.json').read_bytes())
        prior=options.original()
        for fail in ('omit','shift','control','timing','share','tied','invalid'):
            with self.subTest(fail=fail):
                data=copy.deepcopy(raw)
                active=next(row['answers']['three'] for row in data['rows'] if 'three' in row['answers'])
                if fail=='omit':data['rows'].pop()
                elif fail=='shift':active['steps']=121
                elif fail=='control':data['rows'][0]['answers']['exchange']=active
                elif fail=='timing':active['timing'][0]=not active['timing'][0]
                elif fail=='share':active['keep']=1_000_000_001
                elif fail=='tied':active['totalWidth']=121
                else:data['files']['web/time-options.js']='0'*64
                with self.assertRaises(ValueError):options.recount(data,prior)
