"""Live readsb ingestion. Coordinates must come from a public airport directory."""
from __future__ import annotations
from collections import defaultdict
from pathlib import Path
import argparse
import hashlib
import json
import time
from statistics import median
from urllib.request import Request, urlopen

from .traffic import parse_live
from .archive import write_index

ROOT=Path(__file__).resolve().parent.parent
LIMIT=12*1024*1024
AIRPORTS={r[0]:r for r in json.loads((ROOT/"web/assets/airports.json").read_bytes())}


def live_url(code):
    if code not in AIRPORTS:
        raise ValueError("Choose a listed public IATA airport")
    row=AIRPORTS[code]
    return f"https://api.adsb.lol/v2/point/{row[6]:.2f}/{row[5]:.2f}/80"


def snapshot(blob, received=None):
    if len(blob)>LIMIT:
        raise ValueError("Snapshot exceeds 12 MiB.")
    raw=json.loads(blob)
    if not isinstance(raw,dict):
        raise ValueError("Snapshot object required.")
    now,records=parse_live(raw)
    received=time.time() if received is None else received
    age=received-now
    stats={"provider":"adsb.lol","utc":now,"age_s":round(age,3),
           "received":received,"fresh":-5<=age<=60,
           "reported":len(raw["ac"]),"eligible":len(records),
           "median_position_age_s":round(median(now-p.t for _,_,p in records),3) if records else None}
    return stats,records


def fetch(code):
    url=live_url(code)
    req=Request(url,headers={"Accept":"application/json","User-Agent":"Skyharmonic/1.0 (civil traffic research)"})
    with urlopen(req,timeout=12) as r:
        if r.status!=200:
            raise ValueError("No live response.")
        return r.read(LIMIT+1)


def combine(snapshots):
    by_air=defaultdict(dict)
    for _, rows in snapshots:
        for air,call,p in rows:
            by_air[air,call][p.t]=p
    return [(air,call,sorted(points.values())) for (air,call),points in by_air.items()]


def import_snapshots(inputs,out):
    feeds=[]
    for path in inputs:
        blob=Path(path).read_bytes()
        feeds.append(snapshot(blob,Path(path).stat().st_mtime))
    if not any(records for _,records in feeds):
        raise ValueError("No eligible aircraft.")
    source={"kind":"snapshot","provider":"adsb.lol","release":"Saved live capture",
            "license":"ODbL 1.0","responses":len(feeds)}
    return write_index(out,combine(feeds),source)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description="Check the public airport feed or index saved provider replies locally.")
    cli.add_argument("inputs",nargs="*",type=Path)
    cli.add_argument("--airport",help="Public airport IATA code. Sends one request.")
    cli.add_argument("--output",type=Path,required=True)
    opt=cli.parse_args()
    if opt.airport:
        if opt.inputs:
            cli.error("Use --airport or saved files.")
        blob=fetch(opt.airport.upper())
        stats,rows=snapshot(blob)
        print(json.dumps(stats))
        if not stats["fresh"]:
            raise SystemExit("Stale feed. Refusing to report live traffic.")
        summary=write_index(opt.output,combine([(stats,rows)]),{"kind":"snapshot","provider":"adsb.lol","release":"Captured live","license":"ODbL 1.0"})
    else:
        summary=import_snapshots(opt.inputs,opt.output)
    print(json.dumps(summary,indent=2))
