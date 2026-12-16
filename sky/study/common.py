"""Private numerical work, canonical records and statistical summaries.

Canonical JSON and shape guards adapted from Second Lab evaluator.py (MIT).
"""
from collections import defaultdict
from pathlib import Path
import contextlib
import datetime as dt
import hashlib
import json
import math
import os
import socket
import statistics
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[2]
PRIVATE=ROOT/'.local'
SOURCES=PRIVATE/'sources'
RESULTS=ROOT/'results'
DAY=86400


def require(cond,reason):
    if not cond:
        raise ValueError(reason)


def unique(pairs):
    require(len(dict(pairs))==len(pairs),'duplicate JSON key')
    return dict(pairs)


def read(path):
    return json.loads(Path(path).read_bytes(),object_pairs_hook=unique,
                      parse_constant=lambda v:require(False,'invalid number'))


def canonical(x):
    return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()


def digest(x):
    return hashlib.sha256(canonical(x)).hexdigest()


def filehash(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def lock(path,x):
    p=Path(path)
    p.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
    fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    with os.fdopen(fd,'wb') as f:
        f.write(canonical(x)+b'\n')
        f.flush()
        os.fsync(f.fileno())
    require(read(p)==x,"readback failure")
    return filehash(p)


def store(path,x):
    path=Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    encoded=json.dumps(x,allow_nan=False,sort_keys=True,indent=2)+'\n'
    temp=path.with_suffix(path.suffix+f'.{os.getpid()}.part')
    temp.write_text(encoded)
    temp.replace(path)


def keys(obj,expected):
    require(isinstance(obj,dict) and set(obj)==set(expected),f'expected keys {list(expected)}')


def stamp(s):
    v=dt.datetime.fromisoformat(s)
    require(v.tzinfo is not None and v.utcoffset()==dt.timedelta(0),'a UTC offset is required')
    return v.timestamp()


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def num(x,a,b):
    return type(x) in (int,float) and math.isfinite(x) and a<=x<=b


def group(seq,key):
    by=defaultdict(list)
    for item in seq:
        by[key(item)].append(item)
    return by


def med(xs):
    a=list(xs)
    return round(statistics.median(a),4) if a else None


def quantile(xs,q):
    """Empirical nearest rank. The ordinary median is reported separately."""
    a=sorted(xs)
    if not a:
        return None
    return round(a[max(0,math.ceil(len(a)*q)-1)],4)


def wilson(k,n):
    """Marginal 95% interval for a proportion. No cluster-independence claim."""
    if not n:return None
    z=1.95996398454
    p=k/n
    mid=p+z*z/(2*n)
    radius=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))
    return [round(max(0,(mid-radius)/(1+z*z/n)),5),round(min(1,(mid+radius)/(1+z*z/n)),5)]


def binomial_tail(n,k,p):
    if k<=0:return 1.0
    # Sum from the first requested term to avoid subtraction near zero.
    logp=math.lgamma(n+1)-math.lgamma(k+1)-math.lgamma(n-k+1)+k*math.log(p)+(n-k)*math.log1p(-p)
    prob=term=math.exp(logp)
    for i in range(k+1,n+1):
        term*=(n-i+1)*p/((1-p)*i)
        prob+=term
    return min(1.,prob)


@contextlib.contextmanager
def offline():
    """Block accidental Python socket creation and DNS in study code.

    Use an offline user account or an air-gapped machine for independent isolation.
    These guards defend against mistakes in this trusted numerical process.
    """
    def deny(*_a,**_kw):
        raise PermissionError("Network disabled in offline analysis")
    with patch.object(socket,"socket",deny),patch.object(socket,"getaddrinfo",deny),patch.object(socket,"create_connection",deny):
        yield
