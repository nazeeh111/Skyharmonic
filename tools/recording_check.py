"""Check the public signal-only comparison or replay the pinned archive offline.

No receiver search, real-time network, private filenames or file timestamps
enter the test. Only anonymous scores and detector decisions are exported.
"""
from __future__ import annotations
from collections import Counter
import argparse
import hashlib
import json
import os
from pathlib import Path
import struct
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
REPORT=ROOT/'results'/'recording-check.json'
METHODS=('clip_1_3','clip_2','scan_2')
FIELDS=('proposed','shape','absolute','reverse','phase')
FILES=('web/scan.js','web/inference.js','tools/recording_check.cjs','tools/recording_check.py',
       'tools/ridge_v13.js','docs/waveform-sources.json','docs/recording-check.md')


def require(test):
    if not test:
        raise ValueError('Inconsistent recording check or changed numerical sources.')


def summarize(rows):
    require(len(rows)==40)
    require([r['id'] for r in rows]==[f'Z{i:02d}' for i in range(1,41)])
    require(Counter(r['block'] for r in rows)=={1:3,2:2,3:3,4:3,5:11,6:18})
    for r in rows:
        require(set(r)=={'id','block',*METHODS})
        for method in METHODS:
            cell=r[method]
            require(set(cell)==set(FIELDS))
            require(all(type(v)==int and v in (0,1) for v in cell.values()))
            require(cell['shape']<=cell['proposed'] and cell['absolute']<=cell['proposed'])
    groups={'development':rows[:22],'reserved':rows[22:],'all':rows}
    groups.update({f'B{i}':[r for r in rows if r['block']==i] for i in range(1,7)})
    require(all(r['block']<=5 for r in groups['development']))
    return {k:{m:dict(n=len(group),**{f:sum(r[m][f] for r in group) for f in FIELDS})
               for m in METHODS} for k,group in groups.items()}


def report(rows):
    return dict(comparison='fixed-reference pitch only',sources={f:hashlib.sha256((ROOT/f).read_bytes()).hexdigest()
                for f in FILES},counts=summarize(rows),trials=rows)


def verify():
    saved=json.loads(REPORT.read_bytes())
    require(saved==report(saved['trials']))
    return saved['counts']


def replay():
    sys.path.insert(0,str(ROOT))
    from sky.study.common import offline
    from sky.study.passages import load
    from sky.study.audio import pcm, canonical_pcm
    from sky.study.anonymous import phase_null
    import numpy as np
    rows=[]
    with offline():
        cases,audit=load()
        require(audit['distinct_pcm']==40 and audit['points']==14349)
        rng=np.random.default_rng(196401)
        for i,case in enumerate(cases):
            x,hz=pcm(case.wave)
            y=canonical_pcm(x,hz)
            noise=phase_null(y,rng)
            table=np.column_stack((case.elapsed,case.hz)).astype('<f4')
            data=(struct.pack('<II',len(y),len(table))+y.astype('<f4').tobytes()+
                  noise.astype('<f4').tobytes()+table.tobytes())
            done=subprocess.run(['node','tools/recording_check.cjs'],cwd=ROOT,
                                input=data,capture_output=True,check=True)
            result=json.loads(done.stdout)
            require(set(result)==set(METHODS))
            rows.append(dict(id=f'Z{i+1:02d}',block=int(case.block[1:]),**result))
            print('Checked',i+1,'of 40',flush=True)
    return report(rows)


if __name__=='__main__':
    os.umask(0o077)
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--replay',action='store_true',help='Recompute from the verified local research inputs and compare all 40 rows.')
    args=cli.parse_args()
    counts=verify()
    if args.replay:
        require(replay()==json.loads(REPORT.read_bytes()))
    print(json.dumps({k:counts[k] for k in ('development','reserved','all')},indent=2))
