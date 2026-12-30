"""Live readsb ingestion. Coordinates must come from a public airport directory."""
from __future__ import annotations
from collections import defaultdict
from pathlib import Path
import argparse
import json
import time
from statistics import median
from urllib.error import HTTPError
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
    req=Request(url,headers={"Accept":"application/json","User-Agent":"Skyharmonic/4.1.0 (civil traffic research)"})
    with urlopen(req,timeout=12) as r:
        if r.status!=200:
            raise ValueError("No live response.")
        return r.read(LIMIT+1)


def combine(snapshots):
    by_air=defaultdict(dict)
    for _, rows in snapshots:
        for air,call,p in rows:
            seen=by_air[air,call]
            if p.t in seen and seen[p.t]!=p:
                raise ValueError("Conflicting reports for one service and position time")
            seen[p.t]=p
    return [(air,call,sorted(points.values())) for (air,call),points in by_air.items()]


def write_snapshots(feeds,out,release='Saved live capture'):
    """Remember which report actually appeared in each original reply.

    The UTC cursor alone is ambiguous because the report times differ from
    the feed clock, and because a subset can disappear between responses.
    Store only local numeric segment references and the original report times.
    """
    feeds=list(feeds)
    if not any(records for _,records in feeds):
        raise ValueError("No eligible aircraft.")
    ordered=sorted(feeds,key=lambda item:item[0]['utc'])
    segments=combine(ordered)
    lookup={(air,call):i+1 for i,(air,call,_) in enumerate(segments)}
    frames=[]
    for stats,rows in ordered:
        available={}
        for air,call,point in rows:
            k=lookup[air,call]
            available[k]=max(available.get(k,0.),point.t)
        frame=[stats['utc'],sorted(available.items())]
        if frames and frame[0]==frames[-1][0]:
            if frame!=frames[-1]:raise ValueError("Different captures share the same provider time")
            continue
        frames.append(frame)
    source={"kind":"snapshot","provider":"adsb.lol","release":release,
            "license":"ODbL 1.0","responses":len(frames),"frames":frames}
    target=Path(out)
    if target.suffix!=".sky":
        return write_index(target,segments,source)
    # Build the same private index used by the server, then stream it to
    # the portable format. Never put SQLite bytes under a .sky extension.
    from tempfile import TemporaryDirectory
    from .bundle import make_bundle
    if not target.resolve().is_relative_to((ROOT/".local").resolve()):
        raise ValueError("Choose a private .sky path under .local/")
    if target.exists() or target.is_symlink():
        raise FileExistsError("Choose a fresh .sky name. Existing data is preserved.")
    target.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
    with TemporaryDirectory(prefix=".replay-",dir=target.parent,ignore_cleanup_errors=True) as tmp:
        database=Path(tmp)/"capture.sqlite"
        stats=write_index(database,segments,source)
        make_bundle(database,target,report=False)
    stats['t0']=min(stats['t0'],frames[0][0])
    stats['t1']=max(stats['t1'],frames[-1][0])
    return stats


def import_snapshots(inputs,out):
    feeds=[]
    for path in inputs:
        file=Path(path)
        if file.stat().st_size>LIMIT:raise ValueError("Oversized provider snapshot")
        feeds.append(snapshot(file.read_bytes(),file.stat().st_mtime))
    return write_snapshots(feeds,out)


def main(args=None):
    cli=argparse.ArgumentParser(description="Check the public airport feed or index saved provider replies locally.")
    cli.add_argument("inputs",nargs="*",type=Path)
    cli.add_argument("--airport",help="Public airport IATA code. Sends one request.")
    cli.add_argument("--output",type=Path,required=True,
                     help="New .local/data/name.sky for portable replay or .sqlite for the local server")
    opt=cli.parse_args(args)
    if bool(opt.airport)==bool(opt.inputs):
        cli.error("Give one airport or one or more saved response files.")
    if opt.output.exists() or opt.output.is_symlink():
        cli.error("Choose a fresh output name. Existing data is preserved.")
    if opt.output.suffix==".sky" and not opt.output.resolve().is_relative_to((ROOT/".local").resolve()):
        cli.error("Choose a private .sky path under .local/")
    try:
        if opt.airport:
            code=opt.airport.upper()
            if code not in AIRPORTS:cli.error("Choose a listed public IATA airport.")
            try:
                blob=fetch(code)
            except OSError as exc:
                status=f" (HTTP {exc.code})" if isinstance(exc,HTTPError) else ""
                cli.exit(1,f"Cannot reach the airport feed{status}. In the map, choose Live, then Open saved traffic.\n")
            stats,rows=snapshot(blob)
            if not stats["fresh"]:
                cli.exit(1,"The feed time is stale or ahead of this clock. No live index was saved.\n")
            summary=write_snapshots([(stats,rows)],opt.output,"Captured live")
            summary["feed"]=stats
        else:
            summary=import_snapshots(opt.inputs,opt.output)
    except FileExistsError:
        cli.exit(1,"Choose a fresh output name. Existing data is preserved.\n")
    except OSError:
        cli.exit(1,"Cannot read the selected input or write the index. Check file access and space.\n")
    except (json.JSONDecodeError,UnicodeDecodeError,TypeError,OverflowError,RecursionError,AttributeError,KeyError):
        cli.exit(1,"The input is not a complete airport response. Copy the entire JSON reply.\n")
    except ValueError as exc:
        # Only controlled messages can be printed. Bad input may contain
        # a filename, position, callsign or other private text.
        text=str(exc)
        safe={"No eligible aircraft.","Oversized provider snapshot","Snapshot exceeds 12 MiB.",
              "Different captures share the same provider time",
              "Conflicting reports for one service and position time"}
        cli.exit(1,(text if text in safe else "Check the response format and timestamps.")+"\n")
    summary["source"].pop("frames",None)
    print(json.dumps(summary,indent=2))


if __name__=="__main__":
    import os
    os.umask(0o077)
    main()
