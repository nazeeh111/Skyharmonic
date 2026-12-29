"""Try to break a public projection proof without using private data."""
from copy import deepcopy
from fractions import Fraction
import json
import unittest

from tools import check_projection as proof,check_covers


class Certification(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data=json.loads((proof.RESULTS/proof.BUNDLE).read_bytes())
        cls.rows=list(proof.decoded(data))
        cls.ledger=json.loads((proof.RESULTS/proof.LEDGER).read_bytes())['rows']

    def example(self,seed,key,budget):
        j=next(i for i,r in enumerate(self.rows)
               if (r['seed'],r['key'],r['budget'])==(seed,key,budget))
        return deepcopy(self.rows[j]),self.ledger[j]['input_hash']

    def test_cohort(self):
        result=proof.verify()
        self.assertEqual(result['n'],480)
        self.assertEqual(result['original']['open'],12)
        self.assertEqual(result['was_open'],dict(empty=8,apart=0,bounded=4,open=0))
        self.assertEqual(result['total'],dict(empty=348,apart=115,bounded=17,open=0))
        self.assertEqual(result['methods']['timing'],72)
        self.assertEqual({r['seed'] for r in self.ledger if r['key']=='swapped'
                          and r['state']=='bounded' and r['budget']==200},{104,111,705})
        self.assertEqual(len(set(r['input_hash'] for r in self.ledger)),480)

    def test_simulated_keys(self):
        rows=check_covers.verify()
        active=[r for r in rows if r['common']]
        self.assertEqual((len(rows),len(active),len(set(q['seed'] for q in active))),(17,14,10))
        self.assertTrue(all(r['inside'] for r in active))
        self.assertEqual(max(v['metres'] for v in active),167)
        self.assertEqual(max(v['milliseconds'] for v in active),653)
        self.assertEqual(sum(v['planted_fit'] for v in active),7)
        for row in rows:
            if not row['common']:
                self.assertEqual(row['key'],'swapped')
                self.assertNotIn('metres',row)
        self.assertEqual(check_covers.ceil_root(Fraction(62500)),250)
        self.assertEqual(check_covers.ceil_root(Fraction(62500001,1000)),251)

    def test_signal_and_case_binding(self):
        row,h=self.example(104,'first',50)
        self.assertEqual(proof.accept(row,h)['method'],'projection')
        for k,v in (('seed',101),('key','both'),('budget',500)):
            with self.assertRaisesRegex(ValueError,'condition or signal'):
                proof.accept({**row,k:v},h)
        row['passes'][0]['points'][0]['hz']+=.01
        with self.assertRaisesRegex(ValueError,'condition or signal'):proof.accept(row,h)
        with self.assertRaises(ValueError):proof.bind(self.rows[0],self.rows[1])
        with self.assertRaises(ValueError):proof.analyze([],[],[self.ledger[0]])

    def test_global_exclusion(self):
        row,h=self.example(104,'both',50)
        self.assertEqual(proof.accept(row,h)['state'],'empty')
        # Discard an entire speed, a leaf or a specific frequency check.
        for change in ('speed','leaf','pair','extra','axis','coverage'):
            other=deepcopy(row)
            trees=other['proof']['planes'][0]
            if change=='speed':trees.pop()
            elif change=='leaf':trees[0].pop()
            elif change=='pair':
                i=next(i for i,v in enumerate(trees[0]) if v>0)
                trees[0][i]=1+500*512+500
            elif change=='extra':trees[0].append(1)
            elif change=='axis':trees[0][0]=-3
            else:trees[0]=None
            with self.assertRaises(ValueError,msg=change):proof.accept(other,h)

    def test_joint_proof_and_wrong_contrast(self):
        row,h=self.example(705,'both',25)
        summary=proof.accept(row,h)
        self.assertEqual(summary['state'],'empty')
        self.assertEqual(summary['method'],'joint')
        self.assertGreater(summary['volume'],1000)
        # The root cannot be silently replaced with a 'covered' box.
        other=deepcopy(row)
        other['proof']['tree'][0]=0
        with self.assertRaises(ValueError):proof.accept(other,h)
        model=proof.models(row['passes'],row['proof']['lines'])[0][0]
        with self.assertRaisesRegex(ValueError,'Insufficient pitch contrast'):
            model.reject(model.path.project(proof.WORLD),2,25)
        with self.assertRaisesRegex(ValueError,'Invalid frequency screen'):
            model.reject(model.path.project(proof.WORLD),1,25)

    def test_witness_and_coverage(self):
        row,h=self.example(104,'drift',200)
        detail=proof.accept(row,h)
        self.assertTrue(detail['frames'] and detail['contained'])
        for reason in ('centre','missing','wrong speed','outside','nominal','tree'):
            other=deepcopy(row)
            d=other['proof']
            if reason=='centre':d['centre'][1]+=501*proof.L
            elif reason=='missing':d['examples'].clear()
            elif reason=='wrong speed':d['examples'][0]['hypotheses'][1]=6
            elif reason=='outside':d['examples'][0]['point'][2]=31*proof.L
            elif reason=='nominal':d['lines'][0][0][3]+=proof.G
            else:d['tree'].pop()
            with self.assertRaises(ValueError,msg=reason):proof.accept(other,h)
        # The checker still has to verify actual arrival support even
        # for a perfectly narrow position and clock interval.
        p=proof.models(row['passes'],row['proof']['lines'])[0][0]
        with self.assertRaisesRegex(ValueError,'Before first supported arrival'):
            p.path.supported([0,0,-200*proof.L],p.c)
        with self.assertRaisesRegex(ValueError,'After last supported arrival'):
            p.path.supported([0,0,200*proof.L],p.c)

    def test_two_clocks_and_missing_track(self):
        row,h=self.example(111,'both',200)
        detail=proof.accept(row,h)
        self.assertEqual((detail['state'],detail['witnesses']),('apart',2))
        row['proof']['examples'][1]=row['proof']['examples'][0]
        with self.assertRaisesRegex(ValueError,'allow a common'):proof.accept(row,h)
        row,h=self.example(111,'omitted',50)
        self.assertEqual(len(row['passes'][1]['tracks']),1)
        self.assertEqual(proof.accept(row,h)['state'],'empty')
        row,h=self.example(111,'late',200)
        self.assertEqual(proof.accept(row,h)['method'],'timing')
        row['passes'][1]['tracks'][0][-1][0]=0
        with self.assertRaises(ValueError):proof.accept(row,proof.signed_input(row))

    def test_sharp_boundaries(self):
        l=proof.L
        self.assertFalse(proof.separated([(0,0,0),(500*l,0,4*l)]))
        self.assertTrue(proof.separated([(0,0,0),(500*l+1,0,0)]))
        self.assertTrue(proof.separated([(0,0,0),(0,0,4*l+1)]))
        self.assertTrue(proof.separated([(0,0,0),(450*l,0,0),(225*l,390*l,0)]))
        self.assertFalse(proof.separated([(0,0,0),(500*l,0,0),(250*l,80*l,0)]))
        self.assertFalse(proof.separated([(0,0,0),(500*l,0,0),(250*l,250*l,0)]))
        self.assertTrue(proof.inside((0,0,0,150*l,200*l,2*l),(0,0,0)))
        self.assertFalse(proof.inside((0,0,0,150*l,200*l,2*l+1),(0,0,0)))
        with self.assertRaises(ValueError):proof.split((0,0,0,1,2,15),2)

    def test_exact_factor_interval(self):
        sample,h=self.example(104,'drift',200)
        m=proof.models(sample['passes'],sample['proof']['lines'])[0]
        for model in m:
            for x in (-10**32,-2,0,2,10**32):
                for q in (0,5,10**30):
                    lo=Fraction(model.factor(x,q,False)+proof.GUARD,proof.F)
                    hi=Fraction(model.factor(x,q,True)-proof.GUARD,proof.F)
                    delta=Fraction(model.d,model.c2)
                    low,high=1-hi*delta,1-lo*delta
                    actual=Fraction(model.path.m*x*x,model.c2*x*x+model.d*(q*q+model.path.height_term))
                    self.assertLessEqual(low*abs(low),actual if x>=0 else -actual)
                    self.assertGreaterEqual(high*abs(high),actual if x>=0 else -actual)


if __name__=='__main__':
    unittest.main()
