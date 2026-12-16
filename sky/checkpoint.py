"""Restartable ingestion of split adsb.lol tar parts.

A checkpoint commits at a member boundary. The next byte offset and all of
that member's segments are committed in the same SQLite transaction. Neither
the final index nor any separate working database is modified on resume.
"""
from __future__ import annotations
from bisect import bisect_right
from collections import Counter
from contextlib import closing
import hashlib
import io
import json
import os
from pathlib import Path
import sqlite3
import tarfile
import tempfile

from . import archive as db
from .traffic import traces,MODE_LABEL


class Joined(io.RawIOBase):
    """A seekable read-only view of verified parts without a concatenated copy."""
    def __init__(self,paths):
        self.files=[]
        self.starts=[0]
        self.index=0
        try:
            for path in paths:
                f=Path(path).open('rb')
                self.files.append(f)
                self.starts.append(self.starts[-1]+os.fstat(f.fileno()).st_size)
        except BaseException:
            self.close()
            raise

    def readable(self):return True
    def seekable(self):return True
    def tell(self):return self.index

    def seek(self,offset,whence=0):
        if whence not in (0,1,2):raise ValueError("Invalid seek")
        target=(0,self.index,self.starts[-1])[whence]+offset
        if target<0:raise ValueError("Negative offset")
        self.index=target
        return target

    def readinto(self,buf):
        if not buf or self.index>=self.starts[-1]:return 0
        part=bisect_right(self.starts,self.index)-1
        file=self.files[part]
        file.seek(self.index-self.starts[part])
        n=file.readinto(buf)
        if not n:raise OSError("Archive part changed during import")
        self.index+=n
        return n

    def close(self):
        for file in self.files:file.close()
        super().close()


def _revision():
    h=hashlib.sha256()
    for name in ('archive.py','traffic.py','checkpoint.py'):
        h.update(Path(__file__).with_name(name).read_bytes())
    return h.hexdigest()


REVISION=_revision()


def _save(con,meta,audit,total,modes,next_offset,done=False):
    receipt=dict(revision=REVISION,source=meta,audit=audit,total=total,modes=modes,
                 next_offset=next_offset,done=done)
    con.execute("INSERT OR REPLACE INTO metadata VALUES ('checkpoint',?)",(json.dumps(receipt),))
    con.commit()


def _new(work,meta):
    # Expose only a fully initialized checkpoint. Preserve any earlier file.
    fd,name=tempfile.mkstemp(dir=work.parent,prefix='.sky-start-',suffix='.partial-sky')
    os.close(fd)
    blank=Path(name)
    try:
        with closing(sqlite3.connect(blank)) as con:
            con.executescript(db.SCHEMA)
            _save(con,meta,{},{},{},0)
        blank.chmod(0o600)
        os.link(blank,work)
    finally:
        blank.unlink(missing_ok=True)


def _finish(con,meta,audit,total,modes):
    if not total['positions']:raise ValueError('No eligible civil positions found.')
    con.executescript(db.INDICES.replace("CREATE INDEX ","CREATE INDEX IF NOT EXISTS "))
    con.execute("INSERT OR REPLACE INTO counts SELECT slot,sum(n),count(*) FROM slices GROUP BY slot")
    count,n,gaps,t0,t1,fleet=con.execute("SELECT count(*),sum(n),sum(gaps),min(t0),max(t1),count(distinct hex) FROM flights").fetchone()
    blocks,observed=con.execute("SELECT count(*),sum(n) FROM slices").fetchone()
    if ((count,gaps,blocks)!=(total['flights'],total['breaks'],total['slices']) or
            not n==observed==total['positions']==sum(modes.values())):
        raise ValueError("Archive totals disagree")
    summary=dict(**audit,**total,aircraft=fleet,t0=t0,t1=t1,source=meta,
                 by_source={MODE_LABEL[k]:q for k,q in modes.items()})
    con.execute("INSERT OR REPLACE INTO metadata VALUES ('summary',?)",(json.dumps(summary),))
    con.commit()
    if con.execute('PRAGMA quick_check').fetchone()[0]!='ok':
        raise ValueError('Database integrity check failed')
    return summary


def import_day(paths,meta,target,*,every=500):
    """Called only after archive.verified_inputs has verified all supplied parts."""
    target=Path(target)
    target.parent.mkdir(parents=True,exist_ok=True)
    if target.exists():raise FileExistsError("Completed archive already exists. Choose a new output.")
    if every<=0:raise ValueError("Invalid checkpoint size")
    work=target.with_name(target.name+'.partial-sky')
    if work.is_symlink():raise ValueError('Invalid checkpoint location')
    if not work.exists():_new(work,meta)
    with closing(sqlite3.connect(work)) as con:
        con.execute("PRAGMA locking_mode=EXCLUSIVE")
        con.execute("PRAGMA journal_mode=DELETE")
        con.execute("PRAGMA synchronous=FULL")
        con.execute("PRAGMA temp_store=MEMORY")
        con.execute("PRAGMA cache_size=-98304")
        con.execute("BEGIN EXCLUSIVE")
        saved=con.execute("SELECT value FROM metadata WHERE k='checkpoint'").fetchone()
        if not saved:raise ValueError('Not a Skyharmonic checkpoint.')
        state=json.loads(saved[0])
        if state['source']!=meta or REVISION!=state['revision']:
            raise ValueError("Inputs, member limit or importer changed. Preserve this checkpoint and choose a fresh output.")
        if con.execute('PRAGMA quick_check').fetchone()[0]!='ok':
            raise ValueError("Checkpoint failed integrity validation.")
        audit=Counter(state['audit'])
        total=Counter(state['total'])
        modes=Counter({int(k):v for k,v in state['modes'].items()})
        offset=state['next_offset']
        limit=meta.get('member_limit')
        if not state['done'] and (limit is None or audit['members']<limit):
            with io.BufferedReader(Joined(paths),1024*1024) as source:
                if offset<0 or offset%512 or offset>=source.raw.starts[-1]:
                    raise ValueError("Invalid tar checkpoint")
                source.seek(offset)
                with tarfile.open(fileobj=source,mode='r:') as tf:
                    for m in tf:
                        if not m.isfile() or 'trace_full_' not in m.name:continue
                        raw=db.trace_member(tf,m)
                        audit['members']+=1
                        audit['positions_in']+=len(raw["trace"])
                        kept=False
                        for air,call,pts in traces(raw):
                            if pts:
                                kept=True
                                db.insert_segment(con,air,call,pts,modes,total)
                        audit['retained_airframes']+=int(kept)
                        offset=tf.offset
                        if audit['members']%every==0:
                            _save(con,meta,audit,total,modes,offset)
                            print("Checkpoint",audit['members'],"files,",total['positions'],"retained positions",flush=True)
                        if limit and audit['members']>=limit:break
        _save(con,meta,audit,total,modes,offset,done=True)
        summary=_finish(con,meta,audit,total,modes)
    # Publish without clobbering a parallel writer or exposing a half-built file.
    os.link(work,target)
    work.unlink()
    return summary
