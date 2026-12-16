"""Compare a resumed import with an uninterrupted import across part seams."""
import gzip
import hashlib
import io
import json
import tarfile
import unittest
from contextlib import closing
from unittest.mock import patch
from sky import archive,checkpoint,server
from tests.test_traffic import temp,archive_object
from pathlib import Path


class Checkpoint(unittest.TestCase):
    def setUp(self):
        (server.ROOT/'.local').mkdir(mode=0o700,exist_ok=True)
        self.temp=temp()
        self.folder=Path(self.temp.name)
        buf=io.BytesIO()
        with tarfile.open(fileobj=buf,mode='w') as tar:
            for i in range(6):
                raw=archive_object()
                raw['icao']=f'abcd{i:02x}'
                raw['timestamp']+=i*75
                if i==2:raw['dbFlags']=1
                if i==3:raw['trace'][3][8]={"flight":"UAL83"}
                b=json.dumps(raw).encode()
                if i%2==0:b=gzip.compress(b)
                item=tarfile.TarInfo('traces/trace_full_'+str(i))
                item.size=len(b)
                tar.addfile(item,io.BytesIO(b))
        self.raw=buf.getvalue()
        self.parts=[]
        manifest={'tag_name':'synthetic','assets':[]}
        ends=[0,715,3001,3866,len(self.raw)]
        for i,(a,b) in enumerate(zip(ends,ends[1:])):
            path=self.folder/('day.tar.'+str(i))
            payload=self.raw[a:b]
            path.write_bytes(payload)
            self.parts.append(path)
            manifest['assets'].append(dict(name=path.name,size=len(payload),digest='sha256:'+hashlib.sha256(payload).hexdigest()))
        self.manifest=self.folder/'listing.json'
        self.manifest.write_text(json.dumps(manifest))

    def tearDown(self):self.temp.cleanup()

    def test_arbitrary_part_seams(self):
        with io.BufferedReader(checkpoint.Joined(self.parts),512) as stream:
            for a,n in [(711,19),(3855,32),(2800,2100),(0,1438),(10000,1000),(0,len(self.raw))]:
                stream.seek(a);self.assertEqual(stream.read(n),self.raw[a:a+n])
            stream.seek(-16,2);self.assertEqual(stream.read(),self.raw[-16:])

    def test_failure_pin_and_resume(self):
        paths,meta=archive.verified_inputs(self.parts,self.manifest)
        one=self.folder/'one.sqlite'
        two=self.folder/'two.sqlite'
        uninterrupted=archive.bulk(paths,self.manifest,one)
        actual=archive.trace_member
        calls=[]
        def interrupted(tar,member):
            calls.append(member.offset)
            if len(calls)==4:raise InterruptedError('intentional test interruption')
            return actual(tar,member)
        with patch.object(archive,'trace_member',side_effect=interrupted):
            with self.assertRaises(InterruptedError):checkpoint.import_day(paths,meta,two,every=2)
        self.assertFalse(two.exists())
        self.assertTrue(two.with_name(two.name+'.partial-sky').exists())
        self.assertEqual([p['key'] for p in server.Library([one]).catalog],['one'])
        with self.assertRaisesRegex(ValueError,'Inputs'):
            archive.bulk(paths,self.manifest,two,limit=2,resume=True)
        part=paths[1]
        old=part.read_bytes();part.write_bytes(bytes(len(old)))
        with self.assertRaisesRegex(ValueError,'SHA-256'):archive.bulk(paths,self.manifest,two,resume=True)
        part.write_bytes(old)
        with patch.object(archive,'trace_member',wraps=actual) as spy:
            continued=archive.bulk(paths,self.manifest,two,resume=True)
            self.assertEqual(spy.call_count,4)
        self.assertEqual({k:v for k,v in uninterrupted.items() if k!='index_seconds'},continued)
        self.assertEqual(continued['members'],6)
        self.assertEqual(continued['flights'],6)
        self.assertEqual(continued['positions'],30)
        with closing(archive.connect(one)) as a, closing(archive.connect(two)) as b:
            for tab in ('flights','slices','counts'):
                self.assertEqual(list(a.execute('SELECT * FROM '+tab+' ORDER BY 1')),list(b.execute('SELECT * FROM '+tab+' ORDER BY 1')))
        with self.assertRaises(FileExistsError):archive.bulk(paths,self.manifest,two,resume=True)

    def test_partial_limit(self):
        meta=archive.bulk(self.parts,self.manifest,self.folder/'small.sqlite',limit=3,resume=True)
        self.assertEqual(meta['members'],3)
        self.assertEqual(meta['source']['member_limit'],3)
        self.assertEqual(meta['flights'],2)
        self.assertEqual(meta['positions'],12)
        with self.assertRaises(ValueError):archive.verified_inputs(self.parts,self.manifest,limit=0)
