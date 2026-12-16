"""Custody rehearsal only. Every ID, position, receipt and sound is synthetic."""
import datetime as dt
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import wave
import numpy as np
from sky.study import field
from sky.study.common import digest,read,store,filehash,lock,ROOT
from tests.test_study import tone


def prepare(root,phase):
    sites={}
    cases=[]
    key={}
    for d in ('consent','intake','reveal'):(root/d).mkdir(exist_ok=True)
    dev=phase=='development'
    for i in range(field.COUNTS[phase]):
        number=i%(2 if dev else 4)+1
        tag=digest(('fake site',number))[:16]
        receipt=root/'consent'/(tag+'.txt')
        if not receipt.exists():receipt.write_text('Simulated enrollment '+str(number))
        sites[tag]={**dict.fromkeys(field.REQUIRED,True),"receipt_sha256":filehash(receipt)}
        code=digest(('sim',phase,i))[:16]
        gps=dict(lat=number*.007,lon=number*.011,nonce=digest(('secret',code))[:32],horizontal_accuracy_m=2.)
        key[code]=gps
        d=1+i//4+(0 if dev else 5)
        t=f'2037-05-{d:02d}T{i%4+8:02d}:00:00Z'
        cases.append(dict(id=code,site=tag,utc=t,commitment=digest(gps)))
        store(root/'intake'/(code+'.json'),dict(status='no_data',utc=t,clock_verified=False,
                                                reviewed=False,audio_sha256=None,reports_sha256=None))
    area=dict(origin_lat=0.,origin_lon=0.,height_m=0.,start="2037-05-01T00:00:00Z",end="2037-05-20T00:00:00Z",side_m=20000)
    plan=dict(version=field.VERSION,phase=phase,feed="measured",region=area,sites=sites,sessions=cases)
    store(root/(phase+'.json'),plan)
    return plan,key


class Workflow(unittest.TestCase):
    def setUp(self):
        (ROOT/'.local').mkdir(mode=0o700,exist_ok=True)
        self.tmp=tempfile.TemporaryDirectory(dir=ROOT/'.local',ignore_cleanup_errors=True)
        self.root=Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_registration_omissions_and_eligibility(self):
        p,k=prepare(self.root,'development')
        a,b=prepare(self.root,'blind')
        field.validate_plan(a,'blind',p)
        first=next(iter(a['sites']))
        a['sites'][first]['consent']=False
        with self.assertRaises(ValueError):field.validate_plan(a,'blind',p)
        a['sites'][first]['consent']=True
        with self.assertRaises(ValueError):field.validate_plan(a,'blind',a)
        a["sessions"].pop()
        with self.assertRaises(ValueError):field.validate_plan(a,'blind',p)
        with self.assertRaises(ValueError):field.registration(self.root,'blind')
        next(iter((self.root/'consent').glob('*.txt'))).write_text("changed")
        with self.assertRaises(ValueError):field.validate_receipts(self.root,read(self.root/'blind.json'))
        with self.assertRaises(ValueError):field.safe_child(self.root,"../file")

    def test_all_scheduled_cases_even_when_none_can_answer(self):
        root=self.root
        for phase,count in field.COUNTS.items():
            plan,key=prepare(root,phase)
            code=plan['sessions'][0]['id']
            f=root/'intake'/(code+'.json')
            row=read(f);row['status']='withdrawn'
            store(f,row);key[code]=None
            sealed=field.registration(root,phase)
            with self.assertRaises(FileExistsError):field.registration(root,phase)
            with self.assertRaises(ValueError):field.run_field(root,phase,'0'*64)
            with self.assertRaises(ValueError):field.run_field(root,phase,sealed)
            gps=root/'reveal'/(phase+'.json')
            with patch.object(field.time,'time',return_value=2250000000):
                store(gps,key)
                with self.assertRaisesRegex(ValueError,'detach GPS'):field.run_field(root,phase,sealed)
                gps.rename(root/(phase+'.escrow'))
                receipt=field.run_field(root,phase,sealed)
                with self.assertRaisesRegex(ValueError,'already locked'):field.run_field(root,phase,sealed)
            with self.assertRaisesRegex(ValueError,'answer commitment'):field.score_field(root,phase,sealed,'f'*64)
            store(gps,key)
            who=plan['sessions'][1]['id']
            incorrect=read(gps);incorrect[who]['lat']+=.01;store(gps,incorrect)
            with self.assertRaisesRegex(ValueError,'GPS changed'):field.score_field(root,phase,sealed,receipt)
            store(gps,key)
            outcome=field.score_field(root,phase,sealed,receipt)
            score=read(root/(phase+'-score.json'))
            self.assertEqual(filehash(root/(phase+'-score.json')),outcome)
            self.assertEqual(score['summary']['n'],count)
            self.assertEqual(score['summary']['answers'],0)
            self.assertEqual(score['summary']['empty'],count)
            self.assertIsNone(score['summary']['p90_m'])
            self.assertEqual(len(score['rows']['uncertainty-curve-primary']),count)
            self.assertNotIn('nonce',str(score))
            self.assertNotIn('origin_lat',str(score))

    def test_forecast_only_from_available_reports_and_charge_audio(self):
        packets=[dict(track='a'*16,t=i,received=i+6,east=(i-160)*90,north=0,height=1350.) for i in [0,6,12,18]]
        frozen=field.forecasts(packets[:2],"injected-6s")
        self.assertEqual(len(frozen),1)
        self.assertEqual(frozen,field.forecasts(packets,"measured"))
        with self.assertRaises(ValueError):field.forecasts(packets[::-1],"measured")
        path=self.root/'sample.wav'
        s=tone(); hz=4096
        with wave.open(str(path),'wb') as out:
            out.setparams((1,2,hz,0,"NONE","NONE"))
            out.writeframes(bytes(2*130*hz));out.writeframes((s*32000).astype("<i2").tobytes())
            out.writeframes(bytes(2*(2700-190)*hz))
        y=field.decode_pass(path,160)
        self.assertEqual(len(y),120*4096)
        self.assertGreater(float(np.std(y)),.2)
        row=field.one_trial(frozen,path,'next','curve')
        self.assertEqual(row['inspections'],1)
        self.assertEqual(row['discards']+row['used'],1)
        self.assertFalse(row['answer'])
        self.assertNotIn('wav',str(row))


if __name__=='__main__':unittest.main()
