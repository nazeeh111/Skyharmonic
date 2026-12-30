from __future__ import annotations
import contextlib
import errno
from unittest.mock import patch
import hashlib
import io
import http.client
import socket
import tempfile
import threading
import unittest
import gzip
import tarfile
from pathlib import Path
from types import SimpleNamespace
import json
from sky import traffic as ta
from sky import archive as db
from sky import server
from sky import bundle
from sky.live import snapshot,live_url,write_snapshots,import_snapshots
from sky.demo import EPOCH


def service():
    return dict(hex="a12345",type="adsb_icao",flight="UAL42   ",r="DEMO",t="B738",
                lat=20.1,lon=179.95,alt_baro=32000,seen_pos=.25,gs=400,track=359,alt_geom=32150)


def archive_object():
    rows=[]
    for i in [0,5,10,60,65,70]:
        rows.append([i,20.1,179.950+i*.002 if i<60 else -179.928+(i-60)*.002,32000,404,88,0,0,
                     {"flight":"UAL42"} if i==0 else None,"adsb_icao",32150,None,None,None])
    return dict(icao="a12345",r="DEMO",t="B738",dbFlags=0,timestamp=EPOCH+298,trace=rows)


def temp():
    return tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parents[1]/'.local',ignore_cleanup_errors=True)


def request(lib,url,body=None,host='127.0.0.1:8181',origin=None,live=False):
    """Exercise the real HTTP handler on a connected local socket pair."""
    srv=SimpleNamespace(library=lib,server_port=8181)
    a,b=socket.socketpair()
    def run():
        with b:server.Handler(b,("127.0.0.1",5051),srv)
    thread=threading.Thread(target=run)
    thread.start()
    try:
        with a:
            method='POST' if body is not None else 'GET'
            headers=[method+" "+url+" HTTP/1.0","Host: "+host,"Accept-Encoding: gzip"]
            if live:headers.append('X-Skyharmonic: live')
            if origin:headers.append("Origin: "+origin)
            if body is not None:
                headers+=['Content-Type: application/json','X-Skyharmonic: live','Content-Length: '+str(len(body))]
            a.sendall(("\r\n".join(headers)+"\r\n\r\n").encode()+(body or b''))
            resp=http.client.HTTPResponse(a)
            resp.begin();payload=resp.read()
            if resp.getheader("Content-Encoding")=="gzip":payload=gzip.decompress(payload)
            return resp.status,dict(resp.getheaders()),payload
    finally:
        thread.join(15)


class Traffic(unittest.TestCase):
    def setUp(self):
        (server.ROOT/'.local').mkdir(mode=0o700,exist_ok=True)

    def test_blocked_local_port_suggests_standalone(self):
        output=io.StringIO()
        with (patch('sys.argv',['sky','--open','test.sqlite']),
              patch.object(server,'serve',side_effect=PermissionError(errno.EPERM,'denied')),
              patch('webbrowser.open',return_value=True) as open_file,
              contextlib.redirect_stdout(output)):
            server.main()
        self.assertIn("blocked",output.getvalue())
        open_file.assert_called_once_with((server.ROOT/'Skyharmonic.html').as_uri())

    def test_live_filter_clocks_and_units(self):
        row=service();received=EPOCH+1.
        stats,records=snapshot(json.dumps({"now":EPOCH*1000,"ac":[row]}).encode(),received)
        self.assertTrue(stats['fresh'])
        self.assertEqual(stats['median_position_age_s'],.25)
        p=records[0][-1]
        self.assertEqual((p.ft,p.kt,p.geo,p.t),(32000,400,32150,EPOCH-.25))
        for key,value in [('hex','~a12345'),('flight','BADFLIGHT'),('t','UNKNOWN'),('dbFlags',1),
                          ('dbFlags',8),('dbFlags',4),('lat',91.),('lon',-181.),('seen_pos',91.),('type','other')]:
            self.assertFalse(ta.parse_live({"now":EPOCH,"ac":[dict(row,**{key:value})]})[1],key)
        self.assertTrue(snapshot(json.dumps(dict(now=EPOCH,ac=[])).encode(),received)[0]['reported']==0)
        self.assertFalse(snapshot(json.dumps(dict(now=EPOCH,ac=[row])).encode(),received+62)[0]['fresh'])
        with self.assertRaises(ValueError):ta.parse_live({"now":0,"ac":[]})
        self.assertTrue(live_url("JFK").startswith("https://api.adsb.lol/v2/point/"))
        with self.assertRaises(ValueError):live_url("../../anything")

    def test_saved_frames_distinguish_report_clock_and_missing_flights(self):
        def feed(t,rows):
            return json.dumps(dict(now=t,ac=rows)).encode()
        with temp() as t:
            root=Path(t)
            # The last report precedes the provider clock by more than the
            # interpolation limit. An empty response must remain empty.
            a=service()
            b=dict(a,flight="DAL43",hex="a12346",seen_pos=87)
            base=EPOCH//60*60
            raw=[feed(base-100,[a]),feed(base-50,[]),feed(base,[b])]
            files=[]
            for i,v in enumerate(raw):
                f=root/(str(i)+".json");f.write_bytes(v);files.append(f)
            path=root/"example.sqlite"
            import_snapshots([files[2],files[1],files[0],files[2]],path)
            (root/"unrelated.sqlite").write_bytes(b"no index")
            self.assertEqual(server.discover(root),[path])
            lib=server.Library([path])
            item=lib.catalog[0]
            self.assertEqual(item['t1'],base)
            frames=item['source']['frames']
            self.assertEqual(len(frames),3)
            self.assertEqual(frames[1],[base-50,[]])
            self.assertEqual(frames[2],[base,[[2,base-87]]])
            resp=lib.api('/api/window',dict(index='example',at=str(base),box='179,19,-179,21'))
            self.assertEqual([p['id'] for p in resp['flights']],[2])
            self.assertEqual(resp['flights'][0]['points'][0].t,base-87)
            status,_,data=request(lib,"/api/eligibility")
            self.assertEqual(status,200)
            self.assertIn("UAL",json.loads(data)["operators"])
            self.assertEqual(request(lib,"/api/eligibility",origin="https://example.org")[0],403)
            with self.assertRaises(ValueError):server.Library([path,path])
            with self.assertRaises(ValueError):
                write_snapshots([snapshot(raw[2]),snapshot(feed(base,[a]))],root/'repeat.sqlite')
            with self.assertRaises(ValueError):
                write_snapshots([snapshot(raw[2]),snapshot(feed(base,[dict(b,lat=22)]))],root/'conflict.sqlite')
            with self.assertRaises(ValueError):
                write_snapshots([snapshot(raw[1])],root/'empty.sqlite')
            self.assertEqual(list(root.glob("*.build-*")),[])

    def test_portable_snapshots_keep_empty_frames_and_preserve_existing_files(self):
        def feed(t,rows):
            return snapshot(json.dumps(dict(now=t,ac=rows)).encode())
        base=EPOCH+.375
        ordered=[feed(base,[]),feed(base+2,[service()]),feed(base+22,[])]
        with temp() as t:
            root=Path(t)
            out=root/'timeline.sky'
            stats=write_snapshots(reversed(ordered),out)
            self.assertEqual((stats['t0'],stats['t1']),(base,base+22))
            self.assertEqual(stats['source']['responses'],3)
            original=out.read_bytes()
            self.assertTrue(original.startswith(bundle.MAGIC) and original.endswith(bundle.MAGIC))
            self.assertEqual(list(root.glob('*.sqlite')),[])
            self.assertEqual(list(root.rglob('*.sqlite')),[])
            with self.assertRaises(FileExistsError):
                write_snapshots(ordered,out)
            self.assertEqual(original,out.read_bytes())
            with self.assertRaises(ValueError):
                write_snapshots(ordered,Path(__file__).resolve().parent/'outside.sky')

    def test_live_cli_failure_recovery_and_one_aggregate(self):
        from sky import live
        from urllib.error import URLError,HTTPError
        with temp() as t:
            root=Path(t)
            out=root/'response.sky'
            files=['--airport','JFK','--output',str(out)]
            def fail(args):
                err=io.StringIO()
                with contextlib.redirect_stderr(err), self.assertRaises(SystemExit) as failure:
                    live.main(args)
                self.assertNotEqual(failure.exception.code,0)
                self.assertNotIn('PRIVATE',err.getvalue())
                self.assertNotIn(str(root),err.getvalue())
                self.assertNotIn('Traceback',err.getvalue())
                return err.getvalue()
            for problem in [TimeoutError(),URLError("PRIVATE"),HTTPError('PRIVATE',403,'PRIVATE',{},None)]:
                with patch.object(live,'fetch',side_effect=problem):
                    self.assertIn('Open saved traffic',fail(files))
                    self.assertFalse(out.exists())
            with patch.object(live,'fetch',return_value=json.dumps(dict(now=EPOCH,ac=[service()])).encode()),patch.object(live.time,'time',return_value=EPOCH+70):
                self.assertIn('stale',fail(files))
                self.assertFalse(out.exists())
            bad=root/'PRIVATE.json'
            bad.write_text('{"PRIVATE":')
            self.assertIn("entire JSON",fail([str(bad),'--output',str(out)]))
            with patch.object(live,"fetch",return_value=json.dumps(dict(now=EPOCH,ac=[service()])).encode()),patch.object(live.time,'time',return_value=EPOCH+1):
                log=io.StringIO()
                with contextlib.redirect_stdout(log):live.main(files)
                report=json.loads(log.getvalue())
                self.assertEqual(report['feed']['eligible'],1)
                self.assertTrue(report['feed']['fresh'])
                self.assertNotIn("frames",report['source'])
                self.assertNotIn('UAL42',log.getvalue())
            written=out.read_bytes()
            with patch.object(live,"fetch") as fetch:
                self.assertIn('fresh output',fail(files))
                fetch.assert_not_called()
            self.assertEqual(out.read_bytes(),written)

    def test_live_api_headers_throttle_and_local_sound(self):
        from sky import demo
        with temp() as t:
            p=Path(t)/'test.sqlite'
            demo.build(p)
            lib=server.Library([p])
            clock=[100.]
            lib.clock=lambda:clock[0]
            first=json.dumps(dict(now=EPOCH,ac=[service()])).encode()
            second=json.dumps(dict(now=EPOCH+20,ac=[])).encode()
            url='/api/live?code=JFK'
            with patch.object(server,'fetch',side_effect=[first,second]) as fetch:
                self.assertEqual(request(lib,url)[0],403)
                self.assertEqual(request(lib,url,origin='https://other.example',live=True)[0],403)
                self.assertEqual(request(lib,'/api/live?code=missing',live=True)[0],400)
                fetch.assert_not_called()
                status,headers,body=request(lib,url,live=True)
                self.assertEqual(status,200)
                self.assertEqual(json.loads(body)['stats']['eligible'],1)
                self.assertEqual(headers['Cache-Control'],'no-store')
                self.assertEqual(request(lib,url,live=True)[0],400)
                clock[0]+=20
                self.assertEqual(json.loads(request(lib,url,live=True)[2])['stats']['eligible'],0)
                self.assertEqual(fetch.call_count,2)
                self.assertTrue(all(args.args==('JFK',) for args in fetch.call_args_list))
            status,headers,script=request(lib,'/sound.js')
            self.assertEqual(status,200)
            self.assertIn('microphone=(self)',headers['Permissions-Policy'])
            self.assertIn('geolocation=()',headers['Permissions-Policy'])
            self.assertNotIn(b'MediaRecorder',script)
            self.assertNotIn(b'fetch(',script)

    def test_continuity_and_correct_wrapping(self):
        a=ta.Point(0,0,179.999,0,0,359,0,40,False)
        b=ta.Point(5,0,-179.999,10,20,1,0,None,False)
        mid=ta.sample([a,b],2.5)[0]
        self.assertAlmostEqual(abs(mid.lon),180)
        self.assertAlmostEqual(mid.deg,0)
        self.assertEqual(mid.kt,10)
        self.assertIsNone(mid.geo)
        self.assertIsNone(ta.sample([a,b],-1));self.assertIsNone(ta.sample([a,b],6))
        self.assertEqual(ta.sample([a,b],0),(a,(0,0)))
        for v in [b._replace(t=46),b._replace(ground=True),b._replace(lon=10)]:
            self.assertFalse(ta.continuous(a,v));self.assertIsNone(ta.sample([a,v],1))
        self.assertEqual(db.decode(db.encode([a,b])),[a,b])

    def test_origin_flags_and_nonmonotonic_reports(self):
        raw=archive_object()
        raw['trace'][0][8]=None
        raw['trace'][1][8]={"flight":"UAL42"}
        raw['trace'][3][8]={"flight":"DAL43"}
        raw['trace'].append(raw['trace'][-1])
        rows=list(ta.traces(raw))
        self.assertEqual([(r[1],len(r[2])) for r in rows],[("UAL42",2),("DAL43",3)])
        raw.pop("dbFlags")
        self.assertFalse(list(ta.traces(raw)))

    def test_split_bulk_utc_coverage_and_http(self):
        with temp() as t:
            tmp=Path(t)
            record=archive_object()
            data=io.BytesIO()
            with tarfile.open(mode="w",fileobj=data) as tf:
                for k,raw in enumerate([record,dict(record,dbFlags=1)]):
                    b=gzip.compress(json.dumps(raw).encode())
                    entry=tarfile.TarInfo("traces/00/trace_full_"+str(k)+'.json')
                    entry.size=len(b);tf.addfile(entry,io.BytesIO(b))
            b=data.getvalue()
            parts=[tmp/'test.tar.aa',tmp/'test.tar.ab']
            manifest={"tag_name":"test","assets":[]}
            for path,value in zip(parts,[b[:563],b[563:]]):
                path.write_bytes(value)
                manifest['assets'].append(dict(name=path.name,size=len(value),digest='sha256:'+hashlib.sha256(value).hexdigest()))
            file=tmp/'release.json';file.write_text(json.dumps(manifest))
            path=tmp/'day.sqlite'
            stats=db.bulk(parts,file,path)
            self.assertEqual((stats['members'],stats['positions'],stats['breaks']),(2,6,1))
            with self.assertRaises(FileExistsError):db.bulk(parts,file,path)
            self.assertEqual(db.PACK.size,30)
            with contextlib.closing(db.connect(path)) as conn:
                self.assertEqual(len(db.search(conn,"UA")),1)
                for q in ["A12345","DEMO","B738","UAL42"]:
                    self.assertEqual(db.search(conn,q)[0]["n"],6)
                self.assertFalse(db.search(conn,"UA",start=EPOCH+500))
                self.assertFalse(db.search(conn,"' OR 1"))
                row,pts=db.get_track(conn,1)
                self.assertEqual(row["covered"],20)
                self.assertIsNone(ta.sample(pts,EPOCH+330))
                self.assertEqual(len(db.candidates(conn,EPOCH,EPOCH+500,(179,19,-179,21))[0][1]),6)
                self.assertFalse(db.candidates(conn,EPOCH,EPOCH+500,(-2,19,2,21))[0])
                self.assertEqual(conn.execute('pragma integrity_check').fetchone()[0],"ok")
            bundle.make_bundle(path,tmp/'private.sky')
            self.assertTrue((tmp/'private.sky').read_bytes().endswith(bundle.MAGIC))
            parts[1].write_bytes(b'bad')
            with self.assertRaises(ValueError):db.bulk(parts,file,tmp/'bad.sqlite')
            self.assertFalse((tmp/'bad.sqlite').exists())
            app=server.Library([path])
            status,headers,matcher=request(app,"/Skyharmonic-Match.html")
            self.assertEqual(status,200)
            self.assertIn("connect-src 'none'",headers["Content-Security-Policy"])
            self.assertIn(b"Match a recording",matcher)
            self.assertEqual(request(app,"/explorer.html")[0],200)
            status,h,html=request(app,'/')
            self.assertEqual(status,200)
            self.assertIn("geolocation=()",h['Permissions-Policy'])
            self.assertIn(b'Skyharmonic',html)
            for target in ["/api/index","/api/find?index=day&q=UAL","/api/track?index=day&id=1",
                            "/api/window?index=day&at="+str(EPOCH+300)+"&box=179,19,-179,21"]:
                status,_,body=request(app,target)
                self.assertEqual(status,200);self.assertTrue(json.loads(body))
            for target in ["/.local/vault","/../README.md","/results/../../intake","/api/not-there"]:
                self.assertEqual(request(app,target)[0],404)
            self.assertEqual(request(app,"/api/window?index=day&at=nan&box=0,0,1,1")[0],400)
            self.assertEqual(request(app,'/',host="remote.example")[0],403)
            self.assertEqual(request(app,'/',origin="https://example.org")[0],403)
            blob=json.dumps(dict(now=EPOCH,ac=[service()])).encode()
            self.assertEqual(request(app,"/api/normalize",blob)[0],403)
            self.assertEqual(request(app,"/api/normalize",blob,origin='http://127.0.0.1:8181')[0],200)
