"""Fail closed if a private source or a live recording enters a release."""
from pathlib import Path
import csv,hashlib,json,subprocess,re,base64,zlib
ROOT=Path(__file__).resolve().parents[1]
FORBIDDEN={'.local','.venv','private','.git','.stackplus-review','.taste-skill','node_modules','tmp','__pycache__'}
REJECT={'.wav','.flac','.mp3','.aac','.mov','.kml','.geojson','.key','.npy','.npz','.pem','.log','.zip','.sky','.sqlite','.db','.env','.tar','.gz','.pyc','.bin'}
IDENTITY={'lat','lon','lng','gps','longitude','latitude','origin_lat','origin_lon','recording_id','site_id',
          'recording_start_utc','source_recording_id','archive_member','aircraft_id','alt_geom','callsign',
          'sample_id','reg','registration','audio_file','audio_url','source_url','observer_lat','observer_lon',
          'nonce','clock_start_unix','t_cpa','donor_packet','pass_id','samples_raw','intake','region_bits',
          'track_file','recording_path','commitment','uri','consent_reference','filename'}


def check(obj):
    if isinstance(obj,dict):
        bad=IDENTITY.intersection(k.lower() for k in obj)
        if bad:raise ValueError('Non-public fields: '+', '.join(sorted(bad)))
        for v in obj.values():check(v)
    if isinstance(obj,list):
        for v in obj:check(v)


def viewer_payload(content):
    encoded=json.loads(content.split('<script>window.SKY_START=',1)[1].split('</script>',1)[0])
    dec=zlib.decompressobj()
    data=dec.decompress(base64.b64decode(encoded,validate=True),128*1024*1024+1)
    if not dec.eof or dec.unused_data or len(data)>128*1024*1024:
        raise ValueError('Invalid or oversized viewer payload')
    return json.loads(data)


def verify(name,raw):
    p=Path(name)
    if p.is_absolute() or '..' in p.parts or FORBIDDEN.intersection(p.parts) or p.suffix.lower() in REJECT or p.name.startswith('.env'):
        raise ValueError('Local-only file: '+name)
    if len(raw)>22_000_000 or raw.startswith((b'RIFF',b'fLaC',b'SQLite format',b'PK\x03\x04')):
        raise ValueError("Unexpected asset: "+name)
    if any(v in raw for v in (b'/Users'+b'/',b'chatgpt.com'+b'/c/',b'/home/'+b'runner/')):
        raise ValueError('Local path or private link in '+name)
    if p.suffix.lower() in {'.jpg','.jpeg'}:
        if not name.startswith('docs/assets/') or not raw.startswith(b'\xff\xd8') or b'Exif\x00' in raw:
            raise ValueError('Only metadata-free display captures are allowed')
        return
    if p.suffix=='.pdf':
        if name!='output/pdf/Skyharmonic.pdf' or not raw.startswith(b'%PDF-') or b'/EmbeddedFiles' in raw:
            raise ValueError('Unexpected PDF')
        return
    if p.suffix in {'.png','.ttf'}:return
    content=raw.decode('utf8')
    if re.search(r'(?i)(?:sk-[a-z0-9_-]{35,}|gh[pousr]_[A-Za-z0-9]{28,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)',content):
        raise ValueError("Potential secret")
    if name.startswith("results/") and p.suffix==".json":
        check(json.loads(content))
    if name.startswith('results/') and p.suffix=='.csv':
        rows=list(csv.DictReader(content.splitlines()))
        check(rows)
        if not rows or not all(re.fullmatch(r'[ADVGCWZ]\d{2}',r['id']) for r in rows):
            raise ValueError('Only anonymous archive or generated codes in public CSVs')
        if any(str(x).startswith(('=','@','+')) for r in rows for x in r.values()):
            raise ValueError('Unexpected spreadsheet formula')
    if name=="Skyharmonic-Match.html":
        import runpy
        expected=runpy.run_path(str(ROOT/'sky/matcher.py'))['build']()
        if content!=expected or "connect-src 'none'" not in content or '<script src' in content:
            raise ValueError("The network-isolated matcher must match its public sources")
    if name=="Skyharmonic.html":
        seed=viewer_payload(content)
        verify('results/public-viewer.json',json.dumps(seed['report']).encode())
        for key in ('atlas','airports'):
            if seed[key]!=json.loads((ROOT/'web/assets'/(key+'.json')).read_bytes()):
                raise ValueError('Unexpected geography in viewer')
        if seed['report']!=json.loads((ROOT/'results/study.json').read_bytes()):
            raise ValueError('Study data mismatch')
        if seed['data']['summary']['source']['kind']!='demo':raise ValueError("Live data in public viewer")
        for row in seed['data']['flights']:
            if not (row['call'].startswith('SIM') and row['reg'].startswith('DEMO-') and row['hex'].startswith('X')):
                raise ValueError("Non-example flight")
        check(seed['report'])
        if 'api.adsb.lol' not in content or 'no-referrer' not in content:
            raise ValueError('Expected explicit flight-feed restrictions')


def check_index():
    listing=subprocess.check_output(['git','ls-files','-s','-z'],cwd=ROOT)
    names=[]
    for r in listing.decode().split('\0'):
        if not r:continue
        entry,name=r.split('\t',1)
        if entry.split()[0] not in ('100644','100755'):raise ValueError("Non-regular entry")
        raw=(ROOT/name).read_bytes()
        if hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()!=entry.split()[1]:
            raise ValueError('File differs from stage: '+name)
        verify(name,raw);names.append(name)
    return names


if __name__=='__main__':
    items=check_index()
    if 'Skyharmonic.html' not in items:raise ValueError('No viewer')
    print("Verified",len(items),"staged files. The public viewer contains simulation data only.")
