"""Build a seekable local .sky file for double-click and air-gapped playback.

The file is PRIVATE. This is a traffic database under ODbL, never included
in a software release. It contains no listening sites or acoustic information.
"""
import argparse
from collections import defaultdict
from contextlib import closing
from hashlib import sha256
import json
import os
from pathlib import Path
import struct
import time
import zlib

from .archive import connect,BUCKET,PACK
from .server import ROOT,selected,DATA

MAGIC=b"SKYTRK01"
# flight id, compressed payload offset, compressed size, and geographic bounds
# in integer microdegrees. No precision loss at a viewport boundary.
ENTRY=struct.Struct("<IQI4i")
U32=struct.Struct("<I")


def make_bundle(source,path,*,report=True):
    source=Path(source); path=Path(path)
    if not path.resolve().is_relative_to((ROOT/'.local').resolve()):
        raise ValueError("Choose a local, private output inside .local/")
    if path.exists() or path.suffix!='.sky':
        raise ValueError("Choose an unused .sky name.")
    meta=selected(source)
    start=time.monotonic()
    path.parent.mkdir(parents=True,exist_ok=True)
    temp=path.with_suffix('.partial-'+str(os.getpid()))
    slots=defaultdict(bytearray)
    flights=[]
    with closing(connect(source)) as db, temp.open('xb') as fp:
        os.fchmod(fp.fileno(),0o600)
        fp.write(MAGIC)
        # Process in flight order, preserving individual zlib streams exactly.
        aircraft=iter(db.execute("SELECT * FROM flights ORDER BY id"))
        last=None
        count=points=0
        for row in db.execute("SELECT flight,slot,n,west,south,east,north,observations FROM slices ORDER BY id"):
            fid,slot,n,w,s,e,north,blob=row
            if fid!=last:
                f=list(next(aircraft))
                if f[0]!=fid:raise ValueError("Non-canonical flight order")
                if last is not None:flights[-1].append(fp.tell()-flights[-1][-1])
                flights.append(f+[fp.tell()])
                last=fid
            fp.write(U32.pack(len(blob)))
            slots[slot].extend(ENTRY.pack(fid,fp.tell(),len(blob),round(w*1e6),round(s*1e6),round(e*1e6),round(north*1e6)))
            fp.write(blob)
            count+=1;points+=n
            if count%100000==0:print(count,'slices',flush=True)
        flights[-1].append(fp.tell()-flights[-1][-1])
        if len(flights)!=meta['flights'] or count!=meta['slices'] or points!=meta['positions']:
            raise ValueError("The three indexes disagree")
        blocks={}
        for slot,b in sorted(slots.items()):
            blocks[slot]=[fp.tell(),len(b)]
            fp.write(b)
        manifest=dict(version=1,slot_seconds=BUCKET,point_bytes=PACK.size,summary=meta,
                      flights=flights,blocks=blocks)
        header=zlib.compress(json.dumps(manifest,ensure_ascii=True,allow_nan=False,separators=(',',':')).encode(),1)
        fp.write(header)
        fp.write(sha256(header).digest())
        fp.write(U32.pack(len(header)));fp.write(MAGIC)
        fp.flush();os.fsync(fp.fileno())
    os.link(temp,path)
    temp.unlink()
    if report:
        print(json.dumps(dict(bytes=path.stat().st_size,positions=points,flights=len(flights),
                              slots=len(slots),seconds=round(time.monotonic()-start,3))))
    return path


if __name__=='__main__':
    p=argparse.ArgumentParser(description="Convert a Skyharmonic SQLite index to a local standalone .sky file")
    p.add_argument("index",type=Path)
    p.add_argument("-o","--output",type=Path)
    args=p.parse_args()
    make_bundle(args.index,args.output or DATA/(args.index.stem+".sky"))
