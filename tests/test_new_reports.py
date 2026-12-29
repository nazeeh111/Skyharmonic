"""Reader-side audits, including failures that would misstate precision."""
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from copy import deepcopy
from math import factorial

from tools import check_choice as choice,check_continuous as continuous,check_enclosure as cells
from tools import check_spectrum as spectrum,check_allocation as allocation,check_radius as radius

BASE=Path(__file__).resolve().parents[1]/'results'


def load(k):
    return json.loads((BASE/(k+'.json')).read_bytes())


class PlaceTime(unittest.TestCase):
    def test_full_grid(self):
        data=cells.verify()
        self.assertEqual(data['total']['both']['levels'][1]['restored'],3)
        self.assertEqual(data['total']['both']['levels'][1]['unresolved_true'],3)
        self.assertEqual(data['total']['both']['levels'][3]['narrow'],0)

    def test_positive_witness_must_survive_outer_bound(self):
        cell=load("enclosure")["rows"][1]['both']
        main=load("limits")["rows"][1]['both']
        cells.arm(cell,main,True)
        cell['truth']['outer']=501
        with self.assertRaises(ValueError):cells.arm(cell,main,True)

    def test_continuous(self):
        d=continuous.verify()
        self.assertEqual(d['primary']['near'],6)
        self.assertEqual(d['primary']['apart'],3)
        self.assertEqual(d['total']['swapped']['200']['bounded_ids'],[104,111,705])
        self.assertEqual(d['n'],480)
        for key,g in d['total'].items():
            for scale,p in g.items():
                self.assertEqual(sum(p[k] for k in continuous.STATES),24)
                self.assertEqual(p['open'],p['budget']+p['depth'])

    def test_exact_radii(self):
        data=radius.verify()['total']
        self.assertEqual(data['n'],480)
        self.assertEqual(data['states']['empty'],sum(r['state']=='empty' for r in load('continuous')['rows']))
        self.assertEqual(sum(data['inner'].values()),480-data['states']['empty'])
        self.assertEqual((data['resolved'],data['triple'],data['clock']),(0,0,91))
        self.assertEqual(data['inner'],{'0':8,'1':0,'2':125,'3':7})
        opened=radius.verify()['unresolved_dm']
        self.assertEqual(len(opened),12)
        self.assertEqual(sum(v['lower'] is None for v in opened),8)
        self.assertEqual(sum(v['lower'] is None and v['upper']<2500 for v in opened),2)
        self.assertTrue(all(v['lower']<2500<v['upper'] for v in opened if v['found']))
        self.assertEqual(radius.decimetres(['65536','25',2],up=True),2500)
        self.assertEqual(radius.decimetres(['65537','25',2],up=True),2501)
        self.assertEqual(radius.decimetres(['65534','25',2],up=False),2499)
        ledger=load('radius')
        candidate=next(r for r in ledger['rows'] if r.get('inner') and r['inner'][2]>1)
        candidate['inner']=['0','1',2]
        with self.assertRaises(ValueError):radius.recount(ledger)

    def test_empty_and_bounded(self):
        data=load('continuous')
        r=next(v for v in data['rows'] if v['state']=='bounded')
        r['witnesses']=0
        with self.assertRaises(ValueError):continuous.recount(data)
        data=load('continuous')
        r=next(v for v in data['rows'] if v['state']=='empty')
        r['witnesses']=1
        with self.assertRaises(ValueError):continuous.recount(data)


class HeldDays(unittest.TestCase):
    def test_control_counts_and_pairing(self):
        g=spectrum.verify()
        self.assertEqual(g['total']['methods']['combined']['joint'],11322)
        self.assertEqual(g['total']['methods']['direction']['joint'],11725)
        self.assertEqual(sum(v['n'] for v in g['days'].values()),40)
        data=load('spectrum')
        data['rows'][2]['methods']['combined']['gained']+=1
        with self.assertRaises(ValueError):spectrum.recount(data)

    def test_fake_display_cannot_change_digests(self):
        fake=load('spectrum')
        fake['rows'][0]['id']='Z99'
        with TemporaryDirectory() as tmp:
            p=Path(tmp)/'fake.json'
            p.write_text(json.dumps(fake))
            with self.assertRaises(ValueError):spectrum.verify(p)


class Hindsight(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ledger=load('choice')

    def test_exhaustive(self):
        d=choice.verify()
        self.assertEqual(d['total']['6']['forecast']['bound']['tested'],526)
        self.assertEqual(d['total']['6']['updated']['bound']['tested'],752)
        self.assertEqual(d['total']['6']['forecast']['bound']['possible'],4)
        self.assertEqual(d['total']['6']['updated']['bound']['possible'],2)
        self.assertEqual(d['n'],1536)
        for g in choice.GEOMETRIES:
            self.assertEqual(d['matched'][g]['all']['max_k'],0)
            self.assertFalse(d['matched'][g]['all']['levels'])
            self.assertEqual(d['matched'][g]['primary']['max_k'],0)

    def test_subset_accounting(self):
        cap=deepcopy(self.ledger['ceilings'][0])
        cap['forecast']['tested']+=1
        with self.assertRaises(ValueError):choice.validate_ceiling(cap)
        data=dict(self.ledger,rows=self.ledger['rows'][1:])
        with self.assertRaises(ValueError):choice.recount(data)

    def test_invalid_retained(self):
        r=deepcopy(next(r for r in self.ledger['rows'] if r['policy']=='next' and r['control']=='primary'
                        and any(e['invalid'] for e in r['events'])))
        cap=next(q for q in self.ledger['ceilings'] if q['id']==r['id'] and q['delay']==r['delay'])
        choice.validate_row(r,cap)
        next(e for e in r['events'] if e['invalid'])['discard']=False
        with self.assertRaises(ValueError):choice.validate_row(r,cap)

    def test_area_recount(self):
        result=self.ledger['matched']['forecast']['all']['ranked_only']['levels'][0]['next']
        profile=load('choice-profiles')['groups']['background/next/forecast']
        keep=[{'id':k} for k in result['windows']]
        choice.area_check(profile,keep,result)
        with self.assertRaises(ValueError):
            choice.area_check(profile,keep,dict(result,mean_area_km2=result['mean_area_km2']+.001))


class CrossedSchedule(unittest.TestCase):
    def test_independent_integer_counts(self):
        table=[[1,0,0,0] for _ in range(32)]
        hist=allocation.simple_histogram(table)
        self.assertEqual(hist[8],factorial(32)//factorial(8)**4)
        self.assertEqual(sum(hist),hist[8])

    def test_crossed_input(self):
        a=allocation.verify()
        self.assertEqual(a['total']['n'],128)
        self.assertEqual(a['histograms']['answers']['observed'],4)
        self.assertEqual(a['histograms']['near']['observed'],0)
        data=load('allocation')
        data['rows'][0]['site']=data['rows'][1]['site']
        with self.assertRaises(ValueError):allocation.recount(data)
        data=load('allocation')
        data['allocation']['answers']['counts'][0]='-1'
        with self.assertRaises(ValueError):allocation.recount(data)
