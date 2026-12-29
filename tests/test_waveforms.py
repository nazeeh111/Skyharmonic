"""Tests use only analytic or generated data and local memory streams."""
import io
import unittest
import wave
import zipfile

import numpy as np

from sky.study import listening as lab
from sky.study.audio import spectrum,retarded
from sky.study.passages import members,wave_info
from sky.study.refit import predict


class DirectEvidence(unittest.TestCase):
    def test_read_only_reproduction_guard(self):
        from unittest.mock import patch
        from pathlib import Path
        from sky.study import waveforms
        from sky.study.common import filehash
        shape={'n':40,'by_day':{},'cases':[]}
        expected=dict(n=40,shape=shape,raw={},input_audit={},pins=filehash(waveforms.PINFILE),
            design=filehash(Path(__file__).resolve().parents[1]/'docs/waveform-design.md'),
            source='Zenodo 23424278, four original bundles, checked against 24075029 and AircraftWitness')
        with (patch.object(waveforms,'load',return_value=([None]*40,{})),
              patch.object(waveforms,'compare_original',return_value=shape),
              patch.object(waveforms,'listen',return_value={}),
              patch.object(waveforms,'store') as save,
              patch.object(waveforms,'read',return_value=expected),
              patch('builtins.print')):
            waveforms.analyze(check=True)
            expected['n']=39
            with self.assertRaisesRegex(ValueError,'waveform comparison changed'):
                waveforms.analyze(check=True)
            save.assert_not_called()

    def test_wave_bounds_and_unique_triples(self):
        stream=io.BytesIO()
        with wave.open(stream,'wb') as w:
            w.setparams((1,2,4096,0,'NONE','NONE'))
            w.writeframes(b'\0\0'*4096*24)
        raw=stream.getvalue()
        self.assertEqual(wave_info(raw)[0],24.)
        with self.assertRaises(ValueError):wave_info(raw[:-1])
        for invalid in (False,True):
            stream=io.BytesIO()
            with zipfile.ZipFile(stream,'w') as z:
                z.writestr('fake/frequency_vs_time_used.csv',b'series')
                z.writestr('fake/path.kml',b'track')
                z.writestr('fake/sound.wav',raw)
                if invalid:z.writestr('fake/other.wav',raw)
            with zipfile.ZipFile(stream) as z:
                if invalid:
                    with self.assertRaises(ValueError):list(members(z))
                else:self.assertEqual(list(members(z)),[(b'track',b'series',raw)])

    def test_range_profiling_and_clock_shift(self):
        rate=lab.HZ
        t=np.arange(rate*24)/rate-12
        tone=predict(t,340.,100.,1200.,1200./340)
        y=np.sin(np.cumsum(tone)*(2*np.pi/rate))
        sp=spectrum(y)
        sound=lab.bands(sp)
        self.assertTrue(np.allclose(lab.center_pcm(np.pad(y,400)),y))
        drift=np.arange(-80.,81.,.5)
        pos=np.column_stack((drift,drift*100,drift*0,np.full_like(drift,1200.)))
        times=sp.t[::2]-12
        ratios=retarded(pos,times[None,:]+np.array([0,7,7200])[:,None])
        bins,ok=lab.profile_indices(ratios,sound.shape[0]-1)
        self.assertEqual(ok.tolist(),[True,True,False])
        eager=lab.direct(sound,bins[:1],ok[:1])
        self.assertGreater(eager,lab.direct(sound,bins[1:],ok[1:])+.3)
        self.assertEqual(eager,lab.direct(sound,bins,ok))
        self.assertEqual(lab.direct(sound,bins[2:],ok[2:]),lab.NO_SCORE)
        level=np.zeros_like(t);level[15*rate:16*rate]=1
        self.assertEqual(lab.peak_clock(level),3.5)
        with self.assertRaises(ValueError):lab.center_pcm(y[1:])

    def test_partial_tone_cannot_win_on_truncated_spectral_support(self):
        # Both shifts have all the required flight reports. The only tone
        # has most of its samples above the top bin in the second shift.
        band=np.ones((1267,10))
        band[-1,:]=0
        ratios=np.ones((2,10));ratios[1,6:]=1.4
        bins,valid=lab.profile_indices(ratios,1266)
        self.assertTrue(valid.all())
        self.assertEqual(lab.direct(band,bins[:1,-1:],valid[:1]),1.)
        self.assertEqual(lab.direct(band,bins[1:,-1:],valid[1:]),lab.NO_SCORE)

    def test_day_exclusion_and_all_missing(self):
        scores=np.full((4,4),.1)
        np.fill_diagonal(scores,5)
        scores[0,1]=10
        cutoff=lab.boundaries(scores,['P','P','Q','Q'])
        self.assertTrue(np.array_equal(cutoff,[.1,.1,10,10]))
        self.assertEqual(lab.verdict(scores,cutoff).tolist(),[True,True,False,False])
        self.assertFalse(lab.verdict(np.array([[3.,3.,2.]]),np.array([2.]))[0])
        self.assertFalse(lab.verdict(np.full((1,5),lab.NO_SCORE),np.array([lab.NO_SCORE-5]))[0])

    def test_swaps_return_to_the_signal_day_and_clock_ties_match(self):
        n=10
        rows=[dict(id=str(i),block='P' if i<5 else 'Q',short_candidate=False) for i in range(n)]
        scores={k:np.zeros((n,n)) for k in lab.METHODS}
        scores['spectrum'][0,8]=7
        scores['wrong']=np.full((n,n),lab.NO_SCORE)
        report=lab.contest(scores,rows)
        groups,donor,_,ties=lab.contests(n,lab.DRAWS,lab.SEED)
        expected=np.sum(~groups[:,0,8])
        self.assertGreater(expected,0)
        self.assertEqual(report['summary']['swapped'],expected)
        self.assertEqual(report['days']['P']['swapped'],expected)
        self.assertEqual(report['days']['Q']['swapped'],0)
        self.assertEqual(report['rows'][0]['swapped'],expected)
        equal_ties=np.argmin(np.where(groups,ties,np.inf),axis=-1)
        for i,row in enumerate(report['rows']):
            self.assertEqual(row['hits']['clock'],int(np.sum(equal_ties[:,i]==i)))

    def test_strict_correctness_is_independent_of_dither(self):
        # A unique 1e-12 gap passes the strict boundary, independent of
        # the random sort order used by forced rankings.
        n=10
        rows=[dict(id=str(i),block='P' if i<5 else 'Q',short_candidate=True) for i in range(n)]
        scores={k:np.zeros((n,n)) for k in lab.METHODS}
        scores['spectrum']=np.eye(n)
        scores['spectrum'][0,1:]=1.-1e-12
        scores['wrong']=np.full((n,n),lab.NO_SCORE)
        row=lab.contest(scores,rows)['rows'][0]
        self.assertEqual(row['correct'],lab.DRAWS)
        self.assertEqual(row['answers'],lab.DRAWS)

    def test_synthetic_control_endpoints(self):
        n=10
        ledger=[dict(id='Z%02d'%(i+1),block=str(i%2),short_candidate=False) for i in range(n)]
        fixed={k:np.zeros((n,n)) for k in lab.METHODS}
        fixed['spectrum']=np.eye(n)
        fixed['wrong']=np.full((n,n),lab.NO_SCORE)
        result=lab.contest(fixed,ledger)
        main=result['summary']
        self.assertEqual(main['answers'],n*lab.DRAWS)
        self.assertEqual(main['answers'],main['correct'])
        self.assertEqual(main['omitted']+main['swapped']+main['late'],0)
        self.assertIsNone(main['detector_time'])
        self.assertEqual(main['hits']['event'],main['hits']['clock'])
        self.assertEqual(main['late_supported'],0)
        fixed['wrong']=np.eye(n)
        shifted=lab.contest(fixed,ledger)['summary']
        self.assertEqual(shifted['late_supported'],shifted['queries'])
        self.assertEqual(shifted['late'],shifted['queries'])
        fixed['spectrum']=np.zeros((n,n))
        self.assertEqual(lab.contest(fixed,ledger)['summary']['answers'],0)
