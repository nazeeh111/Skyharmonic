"""One immutable searchable SQLite file per UTC archive (stdlib only)."""
from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import itertools
import json
import math
import os
from pathlib import Path
import sqlite3
import struct
import tarfile
import time
import zlib
from collections import Counter, defaultdict

from .traffic import Point, Airframe, traces, continuous, MAX_GAP, MODE_LABEL

# A packed observation uses a UTC double, 1e-6 degree positions, integer feet,
# tenths of a knot/degree and two flags. Data is chunked on 5 minute boundaries.
PACK = struct.Struct("<diiiiHHBB")
BUCKET = 300
NONE = -2147483648
SCHEMA = """
PRAGMA application_id = 1397442637;
PRAGMA user_version = 1;
PRAGMA journal_mode = OFF;
PRAGMA synchronous = OFF;
PRAGMA temp_store = MEMORY;
PRAGMA cache_size = -65536;
CREATE TABLE metadata(k TEXT PRIMARY KEY,value TEXT) WITHOUT ROWID;
CREATE TABLE flights(id INTEGER PRIMARY KEY,hex TEXT,reg TEXT,model TEXT,name TEXT,
 call TEXT,t0 REAL,t1 REAL,n INTEGER,covered REAL,gaps INTEGER,max_gap REAL);
CREATE TABLE slices(id INTEGER PRIMARY KEY,flight INTEGER,slot INTEGER,n INTEGER,
 t0 REAL,t1 REAL,west REAL,south REAL,east REAL,north REAL,observations BLOB);
CREATE TABLE counts(slot INTEGER PRIMARY KEY,n INTEGER,flights INTEGER);
"""
INDICES = """
CREATE INDEX by_time ON slices(slot,south,north,west,east,t0,t1);
CREATE INDEX by_flight ON slices(flight,slot);
CREATE INDEX by_call ON flights(call,t0);
CREATE INDEX by_hex ON flights(hex,t0);
CREATE INDEX by_reg ON flights(reg,t0);
CREATE INDEX by_model ON flights(model,t0);
ANALYZE;
"""


def encode(points):
    def field(x):
        return 65535 if x is None else round(10*x)
    return zlib.compress(b"".join(
        PACK.pack(p.t, round(1e6*p.lat), round(1e6*p.lon),
                  NONE if p.ft is None else round(p.ft), NONE if p.geo is None else round(p.geo),
                  field(p.kt), field(p.deg), p.mode, p.ground) for p in points), 1)


def decode(blob):
    return [Point(t,y/1e6,x/1e6,None if h==NONE else h, None if k==65535 else k/10,
                  None if d==65535 else d/10,m,None if g==NONE else g,bool(q))
            for t,y,x,h,g,k,d,m,q in PACK.iter_unpack(zlib.decompress(blob))]


class Parts(io.RawIOBase):
    """Chain tar parts without extracting files or following tar links."""
    def __init__(self, paths):
        self.paths = iter(paths)
        self.current = None

    def readable(self):
        return True

    def readinto(self, b):
        while True:
            if self.current is None:
                path = next(self.paths,None)
                if path is None:
                    return 0
                self.current = open(path,"rb")
            n = self.current.readinto(b)
            if n:
                return n
            self.current.close()
            self.current = None

    def close(self):
        if self.current:
            self.current.close()
        super().close()


def trace_member(archive,member):
    if member.size > 16*1024*1024:
        raise ValueError("Unexpectedly large trace member")
    buf = archive.extractfile(member).read()
    if buf[:2] == b"\x1f\x8b":
        with gzip.GzipFile(fileobj=io.BytesIO(buf)) as gz:
            buf = gz.read(64*1024*1024+1)
            if len(buf) > 64*1024*1024:
                raise ValueError("Oversized expanded trace")
    return json.loads(buf)


def read_bulk(paths, audit, limit=None):
    with io.BufferedReader(Parts(paths), 2**20) as fh, tarfile.open(fileobj=fh,mode="r|*",bufsize=2**20) as archive:
        for member in archive:
            if not member.isfile() or "trace_full_" not in member.name:
                continue
            if limit and audit["members"] >= limit:
                break
            audit["members"] += 1
            raw=trace_member(archive,member)
            audit["positions_in"] += len(raw["trace"])
            kept = False
            for triple in traces(raw):
                kept = True
                yield triple
            audit["retained_airframes"] += int(kept)
            if audit["members"]%5000==0:
                print("Read",audit["members"],"airframe files",flush=True)


def gaps(points):
    coverage, missing, longest = 0., 0, 0.
    for a,b in itertools.pairwise(points):
        dt = b.t-a.t
        if continuous(a,b):
            coverage += dt
        else:
            missing += 1
        longest = max(longest,dt)
    return round(coverage,3), missing, round(longest,3)


def insert_segment(con,air,call,pts,modes,total):
    """Shared packed representation for single-run and checkpointed imports."""
    ok,ng,lg = gaps(pts)
    rec = (air.hex,air.reg,air.model,air.name,call,pts[0].t,pts[-1].t,len(pts),ok,ng,lg)
    key = con.execute("INSERT INTO flights VALUES(NULL,?,?,?,?,?,?,?,?,?,?,?)",rec).lastrowid
    modes.update(p.mode for p in pts)
    total.update(flights=1,positions=len(pts),breaks=ng)
    for slot, group in itertools.groupby(pts,lambda p:int(p.t//BUCKET)):
        rows = list(group)
        west,south,east,north = (min(p.lon for p in rows),min(p.lat for p in rows),
                                 max(p.lon for p in rows),max(p.lat for p in rows))
        if east-west>180:
            west,east = -180,180
        con.execute("INSERT INTO slices VALUES(NULL,?,?,?,?,?,?,?,?,?,?)",
                    (key,slot,len(rows),rows[0].t,rows[-1].t,west,south,east,north,encode(rows)))
        total["slices"]+=1
    return key


def write_index(path, records, metadata, audit=None):
    """Construct beside the destination and commit only after validation."""
    path = Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp = path.with_suffix(".build-"+str(os.getpid()))
    if tmp.exists() or path.exists():
        raise FileExistsError("Choose a fresh index name. Existing data is preserved.")
    start = time.monotonic()
    total = Counter()
    modes = Counter()
    con = sqlite3.connect(tmp)
    try:
        con.executescript(SCHEMA)
        for air,call,pts in records:
            if not pts:
                continue
            key=insert_segment(con,air,call,pts,modes,total)
            if key%5000==0:
                con.commit()
        if not total["positions"]:
            raise ValueError("No eligible civil positions found.")
        con.execute("INSERT INTO counts SELECT slot,sum(n),count(*) FROM slices GROUP BY slot")
        con.executescript(INDICES)
        stats = dict(total)
        stats.update(audit or {})
        stats["by_source"] = {MODE_LABEL[m]:n for m,n in modes.items()}
        stats["t0"],stats["t1"],stats["aircraft"] = con.execute(
            "SELECT min(t0),max(t1),count(distinct hex) FROM flights").fetchone()
        stats["index_seconds"] = round(time.monotonic()-start,3)
        stats["source"] = metadata
        con.execute("INSERT INTO metadata VALUES('summary',?)",(json.dumps(stats),))
        con.commit()
        if con.execute("PRAGMA quick_check").fetchone()[0] != "ok":
            raise ValueError("SQLite integrity check failed.")
        con.close()
        os.link(tmp,path)
        return stats
    finally:
        con.close()
        tmp.unlink(missing_ok=True)


def verified_inputs(paths, manifest, limit=None):
    listing=json.loads(Path(manifest).read_text())
    paths=[Path(p) for p in paths]
    wanted={a["name"]:a for a in listing["assets"] if ".tar." in a["name"] or a["name"].endswith(".tar")}
    if [p.name for p in paths]!=sorted(wanted) or not wanted:
        raise ValueError("Supply every release part once, in order.")
    checksums=[]
    for p in paths:
        info=wanted[p.name]
        if p.stat().st_size!=info["size"]:
            raise ValueError("Incomplete release part")
        with p.open("rb") as fp:
            h=hashlib.file_digest(fp,"sha256").hexdigest()
        if info["digest"]!="sha256:"+h:
            raise ValueError("Release SHA-256 mismatch")
        checksums.append(h)
    metadata={"provider":"adsb.lol","release":listing["tag_name"],"sha256":checksums,
              "license":"ODbL 1.0","member_limit":limit,"kind":"archive"}
    if limit is not None and limit<1:
        raise ValueError("The member limit must be positive.")
    return paths,metadata


def bulk(paths,manifest,path,limit=None,*,resume=False):
    paths,metadata=verified_inputs(paths,manifest,limit)
    if resume:
        from .checkpoint import import_day
        return import_day(paths,metadata,path)
    audit=Counter()
    return write_index(path,read_bulk(paths,audit,limit),metadata,audit)


def connect(path):
    con=sqlite3.connect(Path(path).resolve().as_uri()+"?mode=ro&immutable=1",uri=True)
    con.row_factory=sqlite3.Row
    if con.execute("PRAGMA application_id").fetchone()[0]!=1397442637:
        con.close()
        raise ValueError("Not a Skyharmonic archive.")
    return con


def summary(con):
    return json.loads(con.execute("SELECT value FROM metadata WHERE k='summary'").fetchone()[0])


def search(con, query, start=None, end=None, limit=40):
    value=query.upper().strip()
    if not value or len(value)>16:
        return []
    # Multiple prefix ranges allow SQLite to use each covering index.
    sql="SELECT * FROM flights WHERE ("+" OR ".join(
        f"({k} >= :lo AND {k} < :hi)" for k in ("call","hex","reg","model"))+")"
    return [dict(r) for r in con.execute(sql+"""
      AND t1 >= :a AND t0 <= :b
      ORDER BY call=:lo DESC, hex=:lo DESC, reg=:lo DESC, n DESC, t0, id LIMIT :lim""",
      dict(lo=value,hi=value+"\uffff",a=0 if start is None else start,
           b=4102444800 if end is None else end,lim=limit))]


def get_track(con,key,start=0,end=4102444800):
    f=con.execute("SELECT * FROM flights WHERE id=?",(key,)).fetchone()
    if not f:
        raise KeyError("Flight absent from this index")
    rows=con.execute("SELECT observations FROM slices WHERE flight=? AND slot BETWEEN ? AND ? ORDER BY slot",
                     (key,int(start//BUCKET),int(end//BUCKET)))
    return dict(f),[p for r in rows for p in decode(r[0]) if start<=p.t<=end]


def candidates(con,start,end,box,cap=None):
    """Coarse block intersection. Consumer checks actual points and gaps."""
    w,s,e,n=box
    west_expr="(east >= :w AND west <= :e)" if w<=e else "(east>=:w OR west<=:e)"
    sql=f"""SELECT flight,observations FROM slices INDEXED BY by_time
        WHERE slot BETWEEN :lo AND :hi AND south <= :n AND north >= :s AND {west_expr}
        AND t0 <= :end AND t1 >= :start ORDER BY slot,flight"""
    results=defaultdict(list)
    truncated=False
    for row in con.execute(sql,dict(lo=int(start//BUCKET),hi=int(end//BUCKET),
                                    w=w,e=e,s=s,n=n,start=start,end=end)):
        key=row[0]
        if cap and key not in results and len(results)>=cap:
            truncated=True
            continue
        part=[p for p in decode(row[1]) if start<=p.t<=end]
        # Dateline-spanning blocks use a deliberately broad coarse index.
        # Remove false hits after decoding. The consumer pads the viewport
        # by more than one maximum interpolation displacement.
        if part and any(s<=p.lat<=n and ((w<=p.lon<=e) if w<=e else (p.lon>=w or p.lon<=e)) for p in part):
            results[key].extend(part)
    return results,truncated


def aircraft(con,keys):
    keys=list(keys)
    for offset in range(0,len(keys),800):
        batch=keys[offset:offset+800]
        sql="SELECT * FROM flights WHERE id IN ("+",".join("?"*len(batch))+")"
        for row in con.execute(sql,batch):
            yield dict(row)


if __name__=="__main__":
    p=argparse.ArgumentParser(description="Verify adsb.lol release parts and build a private civil playback index.")
    p.add_argument("manifest",type=Path)
    p.add_argument("parts",nargs="+",type=Path)
    p.add_argument("-o","--output",type=Path,required=True)
    p.add_argument("--limit",type=int,help="Smoke test only. Retain this many source airframe files.")
    p.add_argument("--resume",action="store_true",help="Save and resume checkpoints for a split, uncompressed tar of compressed traces.")
    args=p.parse_args()
    os.umask(0o077)
    print(json.dumps(bulk(args.parts,args.manifest,args.output,args.limit,resume=args.resume),indent=2))
