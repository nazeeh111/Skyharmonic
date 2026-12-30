"""Shared-clock bounds and aggregate integrity without any raw observations."""
import copy
import json
import unittest

from tools import check_reference as check
from tools.check_roster import verify as roster,recount as roster_counts


class Clock(unittest.TestCase):
    def test_each_trial_and_fault(self):
        v=check.verify()
        self.assertEqual(len(v['rows']),48)
        for group in v['groups'].values():
            for key,n in (('grid','answers'),('full','answers'),('safe','robust'),('subset','selected')):
                early,true,late=group[key]
                self.assertLessEqual(early+late,group[n])
                self.assertLessEqual(true,group[n])
            self.assertLessEqual(group['selected'],group['robust'])

    def test_bound(self):
        data=json.loads((check.ROOT/'results/reference.json').read_bytes())
        q=next(d for r in data['rows'] for d in r['rows'].values() if d['decision']=='answer')
        for delta in (0,1,2):
            x=copy.deepcopy(q)
            if delta==0:x['clock'][5]=[0,0,500_000_001]
            if delta==1:x['errors'][0][2]=x['errors'][0][4]=True
            if delta==2:x['clock'][2]=[10,1,7]
            with self.assertRaises(ValueError):check.valid(x,'plain3')

    def test_deleted_tracks(self):
        v=roster()
        t=v['main']['direction']
        self.assertEqual(t['removed'][-3:],[1187,1187,1187])
        self.assertEqual(t['stable'],[885,492,492])
        self.assertEqual(v['late']['pitch']['maximum'][2],0)
        data=json.loads((check.ROOT/'results/roster.json').read_bytes())
        data['rounds'][0]['main']['pitch']['removed'][-1]=41
        with self.assertRaises(ValueError):roster_counts(data)
