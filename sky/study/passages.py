"""Read only checksum-bound Pathak research passages at their fixed references.

Never unzip the archives onto disk. The local timing join uses AircraftWitness
track hashes, the publisher's UTC table and all markers in the newer edition.
The official ZIPs are never distributed with the public study.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
import hashlib
import io
from pathlib import Path
import wave
import zipfile

import numpy as np

from .common import ROOT,SOURCES,require,stamp,read,filehash
from .figures import curves,table
from .pathak import AW,Z,ZIP_MD5,read_cases,trajectory
from .witness import csv_rows

PINFILE=ROOT/'docs/waveform-sources.json'
FOLDER=SOURCES/'earlier'


@dataclass
class Passage:
    # This is a private, in-memory representation. No observer coordinates,
    # source names or absolute timestamps go to a signal extractor.
    block: str
    wave: bytes
    track: np.ndarray
    elapsed: np.ndarray
    hz: np.ndarray
    reference: np.ndarray


def identities():
    path='results/livermore/fit_passes.csv'
    require(filehash(AW/path)==read(ROOT/'docs/aircraftwitness-sha256.json')[path],
            'unexpected reference digests')
    pins={r['kml_sha256']:r['case'] for r in csv_rows(AW/path)}
    require(len(pins)==len(set(pins.values()))==40,'track names or digests repeated')
    return pins


def members(z):
    groups={}
    for member in z.infolist():
        path=Path(member.filename)
        if member.is_dir() or '__MACOSX' in path.parts or path.name.startswith('.'):continue
        k=path.suffix.lower()
        if k not in {'.wav','.kml','.csv'}:continue
        group=groups.setdefault(path.parent,{})
        require(k not in group and 0<member.file_size<90_000_000,'duplicate or oversized research file')
        if k=='.csv':require(path.name=='frequency_vs_time_used.csv','unexpected curve file')
        group[k]=member
    for group in groups.values():
        require(set(group)=={'.wav','.kml','.csv'},'incomplete passage folder')
        yield z.read(group['.kml']),z.read(group['.csv']),z.read(group['.wav'])


def archives():
    source=read(PINFILE)
    require(source['doi']=='10.5281/zenodo.23424278' and len(source['files'])==4,'unexpected edition')
    for name,pin in source['files'].items():
        file=FOLDER/name
        require(name==Path(name).name and file.stat().st_size==pin['size'] and
                filehash(file)==pin['sha256'],'raw archive failed SHA256')
        with file.open('rb') as fh:
            require(hashlib.file_digest(fh,'md5').hexdigest()==pin['md5'],'published ZIP checksum')
        with zipfile.ZipFile(file) as z:yield from members(z)


def wave_info(raw):
    with wave.open(io.BytesIO(raw),'rb') as fp:
        shape=fp.getparams()[:4]
        channels,width,rate,count=shape
        require(1<=channels<=8 and width in (1,2,3,4) and 4000<=rate<=192000
                and 24*rate<=count<=300*rate,'unsupported research WAV')
        body=fp.readframes(count)
        require(len(body)==count*width*channels,'truncated waveform')
        return count/rate,(shape,hashlib.sha256(body).digest())


def verify_second_edition(known):
    """Optional check if a complete publisher version 2 ZIP is also present."""
    path=Z/'raw_flight_data.zip'
    with path.open('rb') as fp:
        require(hashlib.file_digest(fp,'md5').hexdigest()==ZIP_MD5,'unexpected version 2 archive')
    checked=set()
    with zipfile.ZipFile(path) as z:
        for kml,curve,raw in members(z):
            key=hashlib.sha256(kml).hexdigest()
            require(key in known and key not in checked and known[key]==wave_info(raw)[1],
                    'PCM or track differs between published versions')
            checked.add(key)
    require(len(checked)==40,'incomplete second edition check')
    return len(checked)


def load(check_second=False):
    ordered=read_cases()
    rows={r['case']:r for r in ordered}
    blocks={day:f'B{i+1}' for i,day in enumerate(sorted({r['audio_start_utc'][:10] for r in ordered}))}
    graph_keys={row['case']:k for k,row in table().items()}
    pins=identities()
    require(set(rows)==set(pins.values())==set(graph_keys) and len(blocks)==6,'different research cohorts')
    points=curves()
    times=[];freq=[]
    paired={};fingerprints={}
    for kml,curve,raw in archives():
        key=hashlib.sha256(kml).hexdigest()
        require(key in pins and key not in fingerprints,'missing or duplicate original reference')
        name=pins[key]
        row=rows[name]
        duration,identity=wave_info(raw)
        require(identity not in fingerprints.values(),'duplicate recording')
        fingerprints[key]=identity
        data=list(csv.DictReader(io.StringIO(curve.decode('utf-8-sig'))))
        utc=np.array([stamp(x['time_utc']) for x in data])
        t=utc-row['t']
        hz=np.array([float(x['frequency_hz']) for x in data])
        require(np.all(np.diff(t)>0) and t[0]>=0 and t[-1]<=duration and
                len(t)==int(row['n_frequency_points']) and np.all(hz>0),'curve and WAV disagree')
        dt,dhz=points[graph_keys[name]]
        times.extend(abs((utc-stamp(row['received_start_utc']))-dt))
        freq.extend(abs(hz-dhz))
        path=trajectory(kml,row)
        require(len(path)>=3 and np.all(np.isfinite(path)) and np.all(np.diff(path[:,0])>0),
                'invalid track support')
        ref=np.array([float(row['V_ADSB_median_kmh'])/3.6,float(row['R_ADSB_m'])])
        paired[name]=Passage(blocks[row['audio_start_utc'][:10]],raw,path,t,hz,ref)
    require(len(paired)==40 and len(times)==len(freq)==14349,'incomplete waveform release')
    require(max(times)<.001 and max(freq)<.001,'measurement tables and version 2 plots disagree')
    added=verify_second_edition(fingerprints) if check_second else 0
    audit=dict(version1_archives=4,track_hashes=len(paired),distinct_pcm=len(fingerprints),
               version2_pcm_checked=added,points=len(times),max_marker_s=round(float(max(times)),9),
               max_marker_hz=round(float(max(freq)),9),in_bounds=len(paired))
    return [paired[r['case']] for r in ordered],audit


def compare_original(cases):
    """Use exactly the figure protocol on the original measurements and KMLs."""
    from .figure_tracks import comparison
    rows=read_cases()
    series={i:(case.elapsed,case.hz) for i,case in enumerate(cases)}
    tracks={i:case.track for i,case in enumerate(cases)}
    return comparison(dict(enumerate(rows)),series,tracks)
