"""Custody rehearsal only. Every ID, position, receipt and sound is synthetic."""
import datetime as dt
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import wave
import json
import math
import numpy as np
from sky.study import field
from sky.study.common import digest,read,store,filehash,lock,ROOT
from tests.test_study import tone,forecast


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
        old_evidence=None
        prior_digest=None
        for phase,count in field.COUNTS.items():
            plan,key=prepare(root,phase)
            code=plan['sessions'][0]['id']
            f=root/'intake'/(code+'.json')
            row=read(f);row['status']='withdrawn'
            store(f,row);key[code]=None
            if phase=='blind':
                with self.assertRaisesRegex(ValueError,'development score digest'):
                    field.registration(root,phase,'0'*64)
            sealed=field.registration(root,phase,prior_digest)
            with self.assertRaises(FileExistsError):field.registration(root,phase,prior_digest)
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
            if old_evidence is not None:store(root/'reveal/development.json',old_evidence)
            outcome=field.score_field(root,phase,sealed,receipt)
            if phase=='development':
                old_evidence=key
                prior_digest=outcome
                gps.rename(root/'development-key-backup.json')
            score=read(root/(phase+'-score.json'))
            self.assertEqual(filehash(root/(phase+'-score.json')),outcome)
            self.assertEqual(score['summary']['n'],count)
            self.assertEqual(score['summary']['answers'],0)
            self.assertEqual(score['summary']['empty'],count)
            self.assertIsNone(score['summary']['p90_m'])
            self.assertEqual(len(score['rows']['uncertainty-curve-primary']),count)
            self.assertNotIn('nonce',str(score))
            self.assertNotIn('origin_lat',str(score))
            self.assertEqual(score['matched_methods']['max_k'],0)
            self.assertEqual(score['intake_counts']['withdrawn'],1)
            if phase=='blind':
                self.assertEqual(score['site_checks']['new_sites_verified'],2)
                self.assertTrue(score['site_checks']['site_requirements_met'])
                self.assertEqual(score['no_eligible_pass'],0)
                self.assertEqual(score['rows']['uncertainty-curve-swap'][0]['reason'],'withdrawn')

    def test_missing_uses_only_previously_visible_geometry(self):
        packets=[forecast(1,450,0),forecast(2,740,1.2),forecast(3,1100,2.)]
        corrupted=field.missing_tracks(packets[::-1])
        self.assertEqual([p.tag for p in corrupted],[2,3])
        for current,before,after in zip(packets[1:],packets,corrupted):
            self.assertLessEqual(before.received,after.received)
            self.assertEqual(current.tc,after.tc)
            self.assertEqual((before.ux,before.uy),(after.ux,after.uy))
        self.assertFalse(field.missing_tracks(packets[:1]))
        duplicates=[forecast(i,500+i*200,0) for i in range(3)]
        self.assertEqual(field.missing_tracks(duplicates),[])
        result=field.one_trial(duplicates,None,'uncertainty','curve','missing')
        self.assertFalse(result['control_evaluable'])
        self.assertEqual(result['no_substitute'],3)
        self.assertEqual(result['reason'],'no distinct substitute')
        same=forecast(4,1500,2.)
        self.assertEqual(field.missing_tracks([*packets,same])[-1].ux,packets[1].ux)
        with self.assertRaisesRegex(ValueError,'capture began'):
            field.audit_field([dict(sent=15,received=20,decision=110,latest_input=90,complete=220,quality_known=220)])
        field.audit_field([dict(sent=15,received=20,decision=100,latest_input=90,complete=220,quality_known=220)])

    def test_reference_and_surface_integrity(self):
        a,b=prepare(self.root,'development')
        plan,key=prepare(self.root,'blind')
        new=next(k for k in plan['sites'] if k not in a['sites'])
        previous=next(iter(a['sites']))
        old=plan['sites'][new]['receipt_sha256']
        plan['sites'][new]['receipt_sha256']=a['sites'][previous]['receipt_sha256']
        with self.assertRaisesRegex(ValueError,'duplicate site|renamed'):
            field.validate_plan(plan,'blind',a)
        plan['sites'][new]['receipt_sha256']=old
        store(self.root/'reveal/development.json',b)
        locations={s['site']:field.check_gps(key[s['id']],s,plan['region']) for s in plan['sessions']}
        history={k:dict(status='ready') for k in b}
        self.assertTrue(field.verify_sites(self.root,plan,'blind',locations,history)['site_requirements_met'])
        locations[new]=locations[previous]
        facts=field.verify_sites(self.root,plan,'blind',locations,history)
        self.assertFalse(facts['site_requirements_met'])
        self.assertEqual(facts['new_sites_verified'],1)
        for entry in a['sessions']:
            if entry['site']==previous:history[entry['id']]['status']='withdrawn'
        with patch.object(field,'check_gps',side_effect=AssertionError('withdrawal was opened')):
            with self.assertRaisesRegex(ValueError,'withdrawn development'):
                field.verify_sites(self.root,plan,'blind',locations,history)
        store(self.root/'reveal/development.json',{k:(v if history[k]['status']=='ready' else None) for k,v in b.items()})
        facts=field.verify_sites(self.root,plan,'blind',locations,history)
        self.assertIsNone(facts['new_sites_verified'])
        self.assertFalse(facts['site_requirements_met'])
        w=np.arange(1,field.GRID**2+1,dtype=float)
        w/=w.sum()
        self.assertTrue(np.array_equal(w,field.decode_surface(field.encode_surface(w))))
        with self.assertRaises(ValueError):field.decode_surface('AAAA')
        with self.assertRaises(ValueError):field.decode_surface(field.encode_surface(w*2))

    def test_complete_synthetic_recording_to_reveal(self):
        root=self.root
        plan,key=prepare(root,'development')
        case=plan['sessions'][0]
        trial=case['id']
        position=field.project(key[trial],plan['region'])
        values=tone()
        rate=4096
        events=[]
        wav=root/'intake'/(trial+'.wav')
        reports=root/'intake'/(trial+'.jsonl')
        times=[160,580,980]
        with wave.open(str(wav),'wb') as out:
            out.setparams((1,2,rate,0,'NONE','NONE'))
            completed=0
            for k,t in enumerate(times):
                u,v=math.cos(k*math.pi/3),math.sin(k*math.pi/3)
                along=u*position[0]+v*position[1]
                center=t+round(along/90.)
                out.writeframes(bytes(2*rate*(center-30-completed)))
                out.writeframes((values*32000).astype('<i2').tobytes())
                completed=center+30
                for at in (t-160,t-154):
                    d=90*(at-t)
                    b=-v*position[0]+u*position[1]
                    events.append(dict(track=digest(('sim track',k))[:16],t=at,received=at+6,
                        east=d*u-b*v,north=d*v+b*u,height=1350.))
            out.writeframes(bytes(2*rate*(2700-completed)))
        reports.write_text(''.join(json.dumps(r)+'\n' for r in events))
        info=root/'intake'/(trial+'.json')
        intake=dict(status='ready',utc=case['utc'],reviewed=True,clock_verified=True,
                    audio_sha256=filehash(wav),reports_sha256=filehash(reports))
        store(info,intake)
        # A duplicate recording must not serve as its own swap donor.
        quiet=plan['sessions'][1]
        f=root/'intake'/(quiet['id']+'.jsonl')
        f.write_text('')
        other=root/'intake'/(quiet['id']+'.wav')
        other.hardlink_to(wav)
        store(root/'intake'/(quiet['id']+'.json'),dict(intake,utc=quiet['utc'],reports_sha256=filehash(f)))
        third=plan['sessions'][2]
        quiet_wav=root/'intake'/(third['id']+'.wav')
        quiet_reports=root/'intake'/(third['id']+'.jsonl')
        quiet_reports.write_text('')
        with wave.open(str(quiet_wav),'wb') as out:
            out.setparams((1,1,4000,0,'NONE','NONE'))
            out.writeframes(bytes([128])*(4000*2700))
        store(root/'intake'/(third['id']+'.json'),dict(intake,utc=third['utc'],audio_sha256=filehash(quiet_wav),
                                                     reports_sha256=filehash(quiet_reports)))
        reg=field.registration(root,'development')
        with patch.object(field.time,'time',return_value=2250000000):
            pin=field.run_field(root,'development',reg)
        original=read(root/'development.answers')
        first=original['cases'][trial]['results']['uncertainty-curve-primary']
        self.assertEqual(first['inspections'],3)
        self.assertEqual(first['used'],3)
        self.assertTrue(first['answer'])
        self.assertNotIn('nonce',str(original))
        # A late intake change has to be detected before trying to read GPS.
        store(info,dict(intake,status='clock_violation'))
        with self.assertRaisesRegex(ValueError,'intake changed'):
            field.score_field(root,'development',reg,pin)
        store(info,intake)
        store(root/'reveal/development.json',key)
        field.score_field(root,'development',reg,pin)
        report=read(root/'development-score.json')
        self.assertEqual(report['summary']['answers'],1)
        self.assertEqual(report['no_eligible_pass'],1)
        self.assertEqual(report['intake_counts']['repeat_audio'],1)
        self.assertEqual(report['false_control_matches']['uncertainty-curve-swap'],0)
        self.assertFalse(report['rows']['uncertainty-curve-swap'][0]['control_evaluable'])
        self.assertGreater(report['unavailable_controls']['uncertainty-curve-swap'],0)
        self.assertNotIn('pcm_digest',str(report))
        self.assertLess(report['summary']['median_m'],500)
        self.assertEqual(report['matched_policies']['max_k'],1)
        self.assertEqual(report['false_control_matches']['uncertainty-curve-wrong'],0)
        self.assertNotIn('surface',str(report))
        self.assertNotIn('region_bits',str(report))
        self.assertNotIn('nonce',str(report))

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
        # Base64 may happen to contain any three-letter substring. Verify
        # its numerical schema separately and check the other fields directly.
        surface=field.decode_surface(row.pop('surface'))
        self.assertEqual(surface.size,field.GRID**2)
        self.assertNotIn('wav',str(row).lower())
        self.assertNotIn(path.name,str(row))
        self.assertNotIn('RIFF',str(row))
        other=field.replace(frozen[0],tag=7,ux=math.cos(2*math.pi/3),uy=math.sin(2*math.pi/3))
        repeated=field.one_trial([*frozen,other],path,'next','curve')
        self.assertEqual((repeated['inspections'],repeated['used'],repeated['discards']),(2,1,1))
        self.assertEqual(repeated['reason'],'competing tracks for one event')
        self.assertFalse(repeated['answer'])
        unchanged=field.one_trial(frozen,path,'next','curve','swap',path)
        self.assertFalse(unchanged['answer'])
        self.assertFalse(unchanged['control_evaluable'])
        self.assertEqual(unchanged['inspections'],0)

    def test_cannot_certify_stub_development(self):
        root=self.root
        dev,_=prepare(root,'development')
        prepare(root,'blind')
        path=root/'development-score.json'
        store(path,dict(phase='development',plan=digest(dev),summary=dict(n=12)))
        with self.assertRaisesRegex(ValueError,'incomplete or changed'):
            field.registration(root,'blind',filehash(path))

    def test_validate_container_even_without_traffic(self):
        root=self.root
        plan,_=prepare(root,'development')
        row=plan['sessions'][0]
        body=root/'intake'/(row['id']+'.wav')
        source=root/'intake'/(row['id']+'.jsonl')
        source.write_text('')
        def ready():
            store(root/'intake'/(row['id']+'.json'),dict(utc=row['utc'],status='ready',reviewed=True,
                clock_verified=True,audio_sha256=filehash(body),reports_sha256=filehash(source)))
        body.write_bytes(b'');ready()
        with self.assertRaisesRegex(ValueError,'container'):field.check_capture(root,row)
        with wave.open(str(body),'wb') as out:
            out.setparams((1,1,4000,0,'NONE','NONE'))
            out.writeframes(bytes([128])*(4000*2700))
        ready()
        finger=field.waveform_fingerprint(body)
        captured=field.capture_batch(root,plan,{'earlier':{'status':'ready','pcm_digest':finger}})
        self.assertEqual(captured[0][0],'repeat_audio')
        with body.open('rb+') as stream:stream.truncate(body.stat().st_size-50)
        ready()
        with self.assertRaisesRegex(ValueError,'truncated'):field.check_capture(root,row)


if __name__=='__main__':unittest.main()
