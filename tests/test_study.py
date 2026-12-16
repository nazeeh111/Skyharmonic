"""Numerical and custody tests. All session inputs here are invented."""
import csv
import hashlib
import io
import json
import math
import os
from pathlib import Path
import socket
import tempfile
import unittest
from unittest import mock
import wave

import numpy as np
from sky.study import audio,field,score,estimator as est
from sky.study.common import canonical,digest,filehash,lock,read,stamp,offline,store
from sky.study.replay import replay,trial
from sky.interpret import draft,approval,interpret


def forecast(tag,t,angle=0,b=1000,received=None):
    return est.Forecast(tag=tag,received=t-230 if received is None else received,
        sent=t-240,commit=t-210,complete=t+210,tc=t,ux=math.cos(angle),uy=math.sin(angle),
        b=b,height=1500.,speed=100.)


def reading(f,x=400,y=300,shift=8):
    t,r=est.terms(f,x,y)
    return est.Reading(float(t+r/340+shift),100.,float(r))


def wave_bytes(vals,rate=4096):
    b=io.BytesIO()
    with wave.open(b,'wb') as w:
        w.setparams((1,2,rate,0,'NONE','NONE'))
        w.writeframes((np.clip(vals,-1,1)*32767).astype('<i2').tobytes())
    return b.getvalue()


def tone():
    # Generate by integrating retarded phase using emission-time sampling.
    fs=4096
    times=np.arange(-45*fs,45*fs+1)/fs
    r=np.sqrt(1350.**2+(90.*times)**2)
    reception=times+r/340
    t=np.arange(-30*fs,30*fs)/fs
    emission=np.interp(t,reception,times)
    return .5*np.sin(2*np.pi*185*emission)+np.random.default_rng(99).normal(0,.02,len(t))


class Numerical(unittest.TestCase):
    def test_tone_blind_extraction_and_riff_stripping(self):
        samples=tone()
        b=wave_bytes(samples)
        pad=b'JUNK'+(16).to_bytes(4,'little')+b'PRIVATE_TAG_0000'
        dirty=b[:4]+(len(b)+len(pad)-8).to_bytes(4,'little')+b[8:12]+pad+b[12:]
        clean=audio.strip_wave(dirty)
        self.assertNotIn(b'PRIVATE',clean)
        y,hz=audio.pcm(clean)
        z=audio.spectrum(y,hz)
        f=audio.detect(z)
        self.assertIsNotNone(f)
        self.assertLess(abs(f.velocity-90),6)
        self.assertLess(abs(f.distance-1350),120)
        self.assertIsNone(audio.detect(audio.spectrum(np.zeros(hz*12,dtype='f'))))
        with self.assertRaises((wave.Error,ValueError,EOFError)):audio.pcm(b[:-200])

    def test_gap_and_physics(self):
        t=np.array([39.58029263,70.,-1.])
        a=np.array([[0,100,0,1000],[40,4100,0,1000],[82,8300,0,1000]],float)
        b=a.copy();b[-1,1]=6200
        x=audio.retarded(a,t);y=audio.retarded(b,t)
        self.assertAlmostEqual(x[0],y[0],places=10)
        self.assertTrue(np.isnan(x[1:]).all())
        tr=np.array([(s,85*s,500,1200) for s in range(-90,91,2)])
        times=np.arange(-30.,35.,.5)
        d=audio.retarded(tr,times)
        self.assertGreater(d[0],1);self.assertLess(d[-1],1)
        fit=audio.curve_fit(tr,times-8,d*280)
        self.assertEqual(fit['clock'],8.)
        self.assertEqual(fit['c'],340.)
        self.assertLess(fit['rms'],1e-9)
        self.assertTrue(fit['matched'])
        self.assertIsNone(audio.curve_fit(tr,times+7200,d*280))

    def test_modes_and_abstention(self):
        f=forecast(1,500,b=3500)
        b=est.Belief()
        self.assertFalse(b.result()['answer'])
        self.assertTrue(b.add(f,reading(f)))
        out=b.result()
        self.assertFalse(out['answer'])
        self.assertGreaterEqual(len(out["alternatives"]),2)
        self.assertAlmostEqual(b.w.sum(),1)
        for k,a in enumerate([math.pi/2,-math.pi/4]):
            f=forecast(k+2,1300+800*k,a,b=-1550.)
            self.assertTrue(b.add(f,reading(f)))
        result=b.result()
        self.assertTrue(result["answer"])
        self.assertLess(math.dist(result['point'],[400,300]),300.)
        self.assertTrue(est.region(b.w)[est.cell(400,300)])
        self.assertAlmostEqual(result['clock_s'],8.,delta=2)
        self.assertFalse(est.Belief().add(f,est.Reading(f.tc+7200,100,1500)))

    def test_budget_receipt_and_discard(self):
        heard=[]
        def listen(f,t,method):
            self.assertEqual(t,f.complete);heard.append(f.tag)
            return None if f.tag in (0,1) else reading(f)
        events=[forecast(i,300+500*i,i*.4) for i in range(5)]
        events.append(forecast(6,450,received=260))
        x,_=replay(events,listen,'next')
        self.assertEqual(heard,[0,1,2])
        self.assertEqual((x['inspections'],x['discards'],x['eligible']),(3,2,5))
        est.availability_audit(x["log"])
        self.assertLessEqual(x["wait_s"],2700)
        full,_=replay(events,listen,'all')
        self.assertEqual((full["inspections"],full["wait_s"]),(5,2700))
        zero,_=replay([forecast(1,2550)],listen,'geometry')
        self.assertEqual((zero["eligible"],zero["wait_s"],zero['answer']),(0,2700,False))
        with self.assertRaises(ValueError):est.availability_audit([dict(x["log"][0],latest_input=99999)])

    def test_future_does_not_revise_earlier_choices(self):
        a=forecast(1,520,0)
        b=forecast(2,540,1.4)
        def listen(f,t,method):return reading(f)
        for policy in ('next','geometry','uncertainty'):
            before,_=replay([a,b],listen,policy)
            after,_=replay([a,b,forecast(3,1800,2)],listen,policy)
            self.assertEqual(before['log'],after['log'][:len(before['log'])])
            self.assertTrue(all(x['previous_features']==0 for x in before['log']))

    def test_matched_rates_and_ties(self):
        uniform=np.ones(16)/16
        a=score.rank_curve(uniform,0)
        self.assertEqual(score.standardize([a]*10)['coverage'],.9)
        self.assertEqual(score.standardize([a]*10)['mean_area_km2'],.225)
        self.assertEqual(score.conformal_calibration([a]*8),1.)
        self.assertEqual(score.conformal_calibration([a]*9),0.)
        r=dict(id='V',used=1,score=0.,reason='competing regions',answer=False,token='V',error_m=4,
               area_km2=1,covered=True,wait_s=2700,cpu_ms=1,inspections=1,work=1)
        result=score.compare({'curve':[r]},dict(V=a))
        self.assertEqual(result['max_k'],0)
        self.assertEqual(result['ranked_only']['max_k'],1)
        self.assertEqual(result['ranked_only']['levels'][0]['curve']['forced_by_reason'],{'competing regions':1})

    def test_null_rank_is_independent_of_row(self):
        # Four null guesses per group. Ranking by latitude would yield 93.75%
        # in the upper half, versus 50% for independent keys.
        high=0
        for j in range(2000):
            ids=[str(4*j+k) for k in range(4)]
            code=max(ids,key=lambda s:digest(('rank-null',s))[:13])
            ix=int(digest(('null',code))[:8],16)%len(est.X)
            high+=est.Y[ix]>0
        self.assertLess(abs(high/2000-.5),.05)

    def test_finite_and_strict_data(self):
        with self.assertRaises(ValueError):est.cell(10001,0)
        with self.assertRaises(ValueError):est.Reading(4.,98.,float("nan"))
        with self.assertRaises(PermissionError):
            with offline():socket.socket()
        with self.assertRaises(ValueError):canonical({"d":float("nan")})


class Redaction(unittest.TestCase):
    def test_exact_preview_and_no_network(self):
        data={"pathak":{"alignment":{"n":12,"association_hits":8,"missing_track_answers":10,
                 "location":"SECRET","audio":"UNAPPROVED"}},"free_text":"LEAK"}
        public=draft(data)
        self.assertFalse(public['store'])
        self.assertFalse(any(x in str(public) for x in ['SECRET','LEAK','UNAPPROVED']))
        class Client:
            def __init__(self,*a,**kw):self.host=a[0]
            def request(self,method,url,body,headers):
                assert self.host=='api.openai.com' and url=='/v1/responses' and method=='POST'
                assert json.loads(body)==public
            def getresponse(self):
                r=mock.Mock(status=200)
                r.read.return_value=b'{"status":"completed","output":[{"type":"message","content":[{"type":"output_text","text":"local test"}]}]}'
                return r
            def close(self):pass
        with mock.patch.dict(os.environ,{"OPENAI_API_KEY":"dummy-for-injected-client"}):
            with self.assertRaises(ValueError):interpret(data,"no",Client)
            self.assertEqual(interpret(data,approval(public),Client),"local test")
            data['pathak']['alignment']['association_hits']=6
            with self.assertRaises(ValueError):interpret(data,approval(public),Client)
            data['pathak']['alignment']['n']=9
            with self.assertRaises(ValueError):draft(data)
