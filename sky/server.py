"""Local-only UI. No study file serving, arbitrary URLs, uploads or remote binding."""
from __future__ import annotations

import argparse
import errno
from contextlib import closing
from functools import lru_cache
import gzip
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import math
import mimetypes
import os
from pathlib import Path
import sqlite3
import threading
from urllib.parse import parse_qs,urlsplit
from urllib.error import HTTPError,URLError
import time

from . import archive as db, demo
from .traffic import AIRLINERS,AIRLINES,MODES
from .live import ROOT, AIRPORTS, LIMIT, live_url, fetch, snapshot

WEB=ROOT/"web"
DATA=ROOT/".local/data"
STATIC={"/":"index.html","/explorer.html":"index.html","/app.js":"app.js","/sound.js":"sound.js",
        "/choice.js":"choice.js","/replies.js":"replies.js","/bench.js":"bench.js","/lineup.js":"lineup.js","/research.js":"research.js","/arrival.js":"arrival.js","/library.js":"library.js","/map.js":"map.js","/style.css":"style.css",
        "/assets/atlas.json":"assets/atlas.json","/assets/airports.json":"assets/airports.json",
        "/assets/PublicSans.ttf":"assets/PublicSans.ttf","/assets/mark.svg":"assets/mark.svg"}
SAFE_REPORTS=("/results/study.json","/results/source-checks.json","/results/trials.json","/output/pdf/Skyharmonic.pdf")
LIVE_GUARD=threading.Lock()


def rectangle(value):
    w,s,e,n=map(float,value.split(","))
    if not (-90<=s<n<=90 and -180<=w<=180 and -180<=e<=180):
        raise ValueError("Invalid viewport")
    return w,s,e,n


def val(x):
    n=float(x)
    if not math.isfinite(n):
        raise ValueError("Expected a finite value")
    return n


def selected(path):
    with closing(db.connect(path)) as con:
        info=db.summary(con)
        frames=info['source'].get('frames')
        if frames:
            info['t0']=min(info['t0'],frames[0][0])
            info['t1']=max(info['t1'],frames[-1][0])
        counts=[list(r) for r in con.execute("SELECT slot*300,n,flights FROM counts ORDER BY slot")]
        return {"key":path.stem,**info,"histogram":counts}


class Library:
    def __init__(self,paths):
        self.paths={p.stem:p for p in paths}
        if len(self.paths)!=len(paths):raise ValueError("Local archive names must be unique")
        if not self.paths:
            raise ValueError("No local index")
        self.catalog=[selected(p) for p in self.paths.values()]
        self.captured={i['key'] for i in self.catalog if i['source'].get('frames')}
        self.latest=-math.inf
        self.cache={}
        self.clock=time.monotonic

    def api(self,path,params):
        if path=="/api/index":
            return self.catalog
        if path=="/api/eligibility":
            return dict(pattern=AIRLINERS.pattern,operators=sorted(AIRLINES),modes=MODES)
        if path=="/api/hub":
            return {"url":live_url(params["code"])}
        if path=="/api/live":
            code=params["code"]
            live_url(code)
            with LIVE_GUARD:
                if self.clock()-self.latest<15:
                    raise ValueError("Wait at least 15 seconds between provider requests.")
                self.latest=self.clock()
            blob=fetch(code)
            return self.live(blob)
        key=params["index"]
        with closing(db.connect(self.paths[key])) as con:
            if path=="/api/find":
                return db.search(con,params["q"],val(params.get("start","0")),val(params.get("end","4102444800")))
            if path=="/api/track":
                f,obs=db.get_track(con,int(params["id"]))
                return dict(f,points=obs)
            if path=="/api/window":
                t=val(params["at"])
                if not 0<=t<4102444800:
                    raise ValueError("UTC clock out of range")
                w,s,e,n=rectangle(params["box"])
                # Include both interpolation neighbours at viewport boundaries.
                pad=0.27/math.cos(math.radians(min(89,max(abs(s),abs(n)))))
                if (e-w)%360+2*pad>=360 or w==-180 and e==180:
                    w,e=-180,180
                else:
                    w,e=(w-pad+180)%360-180,(e+pad+180)%360-180
                t0=t//60*60
                # Last reported positions in a saved reply can predate its
                # feed time by up to 90 s. This does not relax interpolation.
                before=90 if key in self.captured else db.MAX_GAP
                blocks,cut=db.candidates(con,t0-before,t0+60+db.MAX_GAP,
                                          (w,max(-90,s-.27),e,min(90,n+.27)),1100)
                return dict(start=t0,end=t0+60,capped=cut,
                            flights=[dict(f,points=blocks[f["id"]]) for f in db.aircraft(con,blocks.keys())])
        raise KeyError("No such view")

    def live(self,blob):
        stats,rows=snapshot(blob)
        flights=[]
        for air,call,p in rows:
            flights.append(dict(id=air.hex+"-"+call,hex=air.hex,reg=air.reg,call=call,model=air.model,
                                name=air.name,points=[p],t0=p.t,t1=p.t,n=1,gaps=0,covered=0,max_gap=0))
        return dict(stats=stats,flights=flights)


class Handler(BaseHTTPRequestHandler):
    server_version="Skyharmonic"
    def log_message(self,*_):
        pass  # Never log searches, map centers, identifiers or request bodies.

    def send(self,status,payload,mime="application/json",static=False,matcher=False):
        if not isinstance(payload,bytes):
            payload=json.dumps(payload,separators=(",",":"),allow_nan=False).encode()
        compressed=len(payload)>4096 and "gzip" in self.headers.get("Accept-Encoding","") and mime not in ("font/ttf","application/pdf")
        if compressed:
            payload=gzip.compress(payload,1)
        self.send_response(status)
        for key,value in {"Content-Type":mime,"Content-Length":str(len(payload)),
                          "Cache-Control":"private, max-age=86400" if static else "no-store",
                          "X-Content-Type-Options":"nosniff","X-Frame-Options":"DENY",
                          "Referrer-Policy":"no-referrer","Cross-Origin-Resource-Policy":"same-origin",
                          "Permissions-Policy":"microphone=(), camera=(), geolocation=()" if matcher else "microphone=(self), camera=(), geolocation=()",
                          "Content-Security-Policy":"default-src 'none'; img-src data:; font-src data:; script-src 'unsafe-inline'; worker-src blob:; style-src 'unsafe-inline'; connect-src 'none'; form-action 'none'; base-uri 'none'; frame-ancestors 'none'" if matcher else "default-src 'self'; connect-src 'self' https://api.adsb.lol; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'; style-src 'self' 'unsafe-inline' "}.items():
            self.send_header(key,value)
        if compressed:
            self.send_header("Content-Encoding","gzip")
        self.end_headers()
        if self.command!="HEAD":
            self.wfile.write(payload)

    def allowed(self,mutating=False):
        port=self.server.server_port
        hosts={f"localhost:{port}",f"127.0.0.1:{port}"}
        if self.headers.get("Host") not in hosts:
            return False
        origin=self.headers.get("Origin")
        if (origin or mutating) and origin not in {"http://"+host for host in hosts}:
            return False
        return self.headers.get("Sec-Fetch-Site") in ("same-origin","none",None)

    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        try:
            if not self.allowed():
                return self.send(403,{"error":"Local access only"})
            req=urlsplit(self.path)
            if req.path=="/Skyharmonic-Match.html":
                file=ROOT/"Skyharmonic-Match.html"
                if not file.is_file() or file.is_symlink():return self.send(404,{"error":"Missing matcher."})
                return self.send(200,file.read_bytes(),"text/html; charset=utf-8",matcher=True)
            if req.path in STATIC or req.path in SAFE_REPORTS:
                file=(WEB/STATIC[req.path]) if req.path in STATIC else ROOT/req.path[1:]
                if not file.is_file() or file.is_symlink():
                    return self.send(404,{"error":"This release does not contain that report."})
                return self.send(200,file.read_bytes(),mimetypes.guess_type(file.name)[0] or "application/octet-stream",
                                 req.path.startswith("/assets/"))
            args={k:v[0] for k,v in parse_qs(req.query,max_num_fields=10).items()}
            if req.path=="/api/live" and self.headers.get("X-Skyharmonic")!="live":
                return self.send(403,{"error":"Open Live in the app to request a feed."})
            self.send(200,self.server.library.api(req.path,args))
        except (KeyError,FileNotFoundError):
            self.send(404,{"error":"This flight or archive is unavailable."})
        except (ValueError,OverflowError):
            self.send(400,{"error":"Check the search, time or viewport. Space live requests by 15 seconds."})
        except HTTPError as e:
            self.send(503,{"error":f"Provider response {e.code}. Try again later."})
        except (URLError,TimeoutError,sqlite3.Error):
            self.send(503,{"error":"Feed or index unavailable. You can still open a saved archive."})
        except (ConnectionError,BrokenPipeError):
            pass

    def do_POST(self):
        # Browser fallback for a public JSON response. The application never
        # accepts recordings or user-selected study files on this listener.
        if self.path!="/api/normalize" or not self.allowed(True) or self.headers.get("X-Skyharmonic")!="live":
            return self.send(403,{"error":"Unsupported request"})
        try:
            length=int(self.headers.get("Content-Length","-1"))
            if not 0<length<=LIMIT or self.headers.get_content_type()!="application/json":
                return self.send(413,{"error":"Expected a small traffic snapshot"})
            self.send(200,self.server.library.live(self.rfile.read(length)))
        except (ValueError,TypeError,OverflowError,RecursionError,AttributeError):
            self.send(422,{"error":"Unexpected provider format"})


def serve(paths,port=8731):
    srv=ThreadingHTTPServer(("127.0.0.1",port),Handler)
    srv.library=Library(paths)
    return srv


def discover(directory):
    days=sorted(directory.glob("????-??-??.sqlite"),reverse=True)
    snapshots=[]
    for p in sorted(directory.glob("*.sqlite")):
        if p in days or p.is_symlink():continue
        try:
            with closing(db.connect(p)) as con:
                info=db.summary(con)
                if info['source']['kind']=="snapshot":snapshots.append((info['t1'],p))
        except (sqlite3.Error,ValueError,KeyError,TypeError,OSError):
            continue
    return [p for p in days if not p.is_symlink()]+[p for _,p in sorted(snapshots,reverse=True)]


def main():
    parser=argparse.ArgumentParser(description="Open the Skyharmonic civil traffic explorer locally.")
    parser.add_argument("indexes",type=Path,nargs="*")
    parser.add_argument("--port",type=int,default=8731)
    parser.add_argument("--open",action="store_true",help="Open the loopback viewer in your default browser.")
    parser.add_argument("--live",action="store_true",help="Open the airport picker without sending a request.")
    args=parser.parse_args()
    os.umask(0o077)
    DATA.mkdir(exist_ok=True,parents=True)
    paths=args.indexes or discover(DATA)
    if not paths:
        p=DATA/"lesson.sqlite"
        if not p.exists():
            demo.build(p)
        paths=[p]
    try:
        listener=serve(paths,args.port)
    except OSError as ex:
        if ex.errno not in (errno.EACCES,errno.EPERM,errno.EADDRINUSE):raise
        reason="Port already in use. Try --port 0." if ex.errno==errno.EADDRINUSE else "This device blocked the local server."
        print(reason,flush=True)
        offline=ROOT/"Skyharmonic.html"
        if offline.is_file():
            print("Open Skyharmonic.html for offline playback. Choose a .sky file with the folder button.",flush=True)
            if args.open:
                import webbrowser
                if webbrowser.open(offline.as_uri()):return
        raise SystemExit(1) from None
    with listener as srv:
        local_url=f"http://127.0.0.1:{srv.server_port}/"+("#live" if args.live else "")
        print(f"Skyharmonic · {local_url} · local only",flush=True)
        if args.open:
            import webbrowser
            webbrowser.open(local_url)
        try:
            srv.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__=="__main__":
    main()
