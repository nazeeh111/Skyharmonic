"""Independent arithmetic and transfer checks on generated signals."""
import unittest
import numpy as np
from sky.study import spectral_scale as s


class Spectrum(unittest.TestCase):
    def test_zero_padded_lags(self):
        rng=np.random.default_rng(108)
        for width in (3,6,13,256):
            x=rng.normal(size=(8,width))
            left=np.arange(7)
            right=left+1
            table=s.correlate(x,left,right)
            slow=np.stack([np.correlate(x[j],x[i],mode="full") for i,j in zip(left,right)])
            np.testing.assert_allclose(table,slow,rtol=1e-12,atol=1e-12)
            lags=np.linspace(-width-3,width+3,67)
            tested=s.at_lags(table,np.repeat(lags[:,None],len(left),axis=1))
            expected=np.column_stack([
                np.interp(lags,np.arange(-width,width+1),np.pad(row,(1,1)),left=0,right=0)
                for row in slow])
            np.testing.assert_allclose(tested,expected,atol=1e-11)
        x=np.eye(4)[[0,3]]
        impulse=s.correlate(x,[0],[1])
        self.assertAlmostEqual(s.at_lags(impulse,np.array([3.]))[0],1.)
        self.assertAlmostEqual(s.at_lags(impulse,np.array([-1.]))[0],0.)
        self.assertAlmostEqual(s.at_lags(impulse,np.array([3.4]))[0],.6)

    def test_autocorrelation(self):
        a=np.random.default_rng(45243).standard_normal(256)
        a/=np.linalg.norm(a)
        i,j=s.pairs(26)
        z=s.correlate(np.tile(a,(26,1)),i,j)
        t=s.Comparisons(i,j,z,z)
        values=t.statistics(np.random.default_rng(343).normal(size=(140,26))*.16)
        np.testing.assert_allclose(values[:,1:],0,atol=1e-13)
        self.assertTrue(np.all(s.whiten(np.zeros((s.FRAMES,256)))==0))
        self.assertTrue(np.all(s.frame_magnitudes(np.zeros(24*s.RATE))[0]==-240))

    def test_generated_chirp_in_noise(self):
        # Hertz(t) = f * (1.12 - .01 t), in both spectral bands.
        x=np.arange(24*s.RATE)/s.RATE
        phase=1.12*x-.005*x*x
        y=sum(np.sin(2*np.pi*hz*phase) for hz in (119,231,316,708,900,1084))
        y+=.13*np.random.default_rng(2281).normal(size=len(x))
        y/=10
        t=.375+np.arange(s.FRAMES)/4
        ids=np.flatnonzero(np.arange(len(t))%5!=2)
        comp=s.Comparisons.from_clip(y,ids)
        factor=np.log2(1.12-.01*t[ids])
        actual=comp.statistics(np.stack([factor,-factor,factor+.4,np.zeros_like(factor)]))
        self.assertGreater(actual[0,0],actual[1,0])
        self.assertTrue(np.all(actual[0,1:]>.1))
        np.testing.assert_allclose(actual[0,1:],-actual[1,1:],atol=1e-12)
        np.testing.assert_allclose(actual[0],actual[2],atol=1e-12)
        np.testing.assert_allclose(actual[3,1:],0,atol=1e-12)
        again=s.Comparisons.from_clip(.2*y,ids)
        np.testing.assert_allclose(again.statistics(factor[None,:]),actual[:1],atol=1e-9)
        ratio=np.exp2(factor)
        states=np.tile(ratio,(2,3,1))
        states[0,0,9]=np.nan
        states[1,1,-1]=.5
        states[0,1,4]=1.55
        feats=s.comparison(comp,states,ratio*222)
        self.assertTrue(np.isnan(feats[0,:2]).all() and np.isnan(feats[1,1]).all())
        self.assertAlmostEqual(feats[1,2,0],0.)
        self.assertTrue(np.array_equal(np.isfinite(feats),np.repeat(np.isfinite(feats[...,:1]),4,axis=2)))

    def test_higher_band_is_separate(self):
        d=np.random.default_rng(1154).normal(size=(94,1024))
        upper=s.whiten(d[:,768:])
        d[:,:768]=1e8
        np.testing.assert_array_equal(upper,s.whiten(d[:,768:]))
        self.assertEqual(s.FREQUENCIES[768],650)
        self.assertLess(s.FREQUENCIES[-1],1300)

    def test_sidelobes_and_silence(self):
        x=np.arange(24*s.RATE)/s.RATE
        y=np.sin(2*np.pi*(530*x-4.5*x*x))
        db,floor=s.frame_magnitudes(y)
        self.assertTrue(np.all(s.whiten(db[:,768:],floor)==0))
        y+=np.sin(2*np.pi*(1140*x-6*x*x))
        y[s.RATE*4:s.RATE*6]=0
        db,floor=s.frame_magnitudes(y)
        top=s.whiten(db[:,768:],floor)
        self.assertTrue((top[16:22]==0).all() and np.linalg.norm(top[7])>.99)

    def test_pair_indices_and_overlap(self):
        self.assertEqual(len(s.pairs(94)[0]),346)
        self.assertEqual(len(s.pairs(24)[0]),44)
        x=np.random.default_rng(427).normal(size=(24,256))
        x/=np.linalg.norm(x,axis=1,keepdims=True)
        i,j=s.pairs(24)
        table=s.correlate(x,i,j)
        self.assertTrue((s.at_lags(table,np.full(len(i),-333.))==0).all())
        # Missing four middle frames moves the end of the first pair by 1 second.
        ids=np.r_[0:2,6:28]
        self.assertEqual((ids[i[0]],ids[j[0]]),(0,8))

    def test_reject_invalid(self):
        y=np.zeros(24*s.RATE)
        for order in [np.arange(24)[::-1],np.arange(23),np.arange(24)+90,np.arange(25)*.5]:
            with self.assertRaises(ValueError):s.Comparisons.from_clip(y,order)
        with self.assertRaises(ValueError):s.frame_magnitudes(y[:-1])
        y[0]=np.nan
        with self.assertRaises(ValueError):s.frame_magnitudes(y)
