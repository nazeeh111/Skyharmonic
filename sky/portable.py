"""Build a self-contained offline HTML viewer. Public edition = simulations only."""
import argparse
from base64 import b64encode
from contextlib import closing
import json,os,zlib
from pathlib import Path
import secrets
from collections import Counter
from .archive import connect, get_track, candidates, summary, gaps, write_index
from .traffic import Airframe, AIRLINES, AIRLINERS, MODES
from .server import WEB,DATA,ROOT,selected
from .demo import build


def preview(index,out,at,*,minutes=45,box=(-180,-90,180,90)):
    """Export a local time interval from indexed storage. Never used for public builds."""
    if not out.resolve().is_relative_to((ROOT/'.local').resolve()):
        raise ValueError("Private excerpts must stay under .local")
    if not 1<=minutes<=90:
        raise ValueError("Choose an interval of 1–90 minutes")
    with closing(connect(index)) as con:
        start=at-minutes*30
        end=at+minutes*30
        info=summary(con)
        # A viewport filter is optional. Keep the full segment inside the time interval.
        if box==(-180,-90,180,90):
            ids=[r[0] for r in con.execute('SELECT id FROM flights WHERE t0<=? AND t1>=? ORDER BY id',(end,start))]
        else:
            w,s,e,n=box
            ids=[r[0] for r in con.execute("""SELECT DISTINCT flight FROM slices
                WHERE slot BETWEEN ? AND ? AND west<=? AND east>=? AND south<=? AND north>=?
                ORDER BY flight""",(int(start//300),int(end//300),e,w,n,s))]
        if len(ids)>3000:
            raise ValueError("Narrow the excerpt using --box west south east north; the full archive remains searchable on the server.")
        def rows():
            for key in ids:
                f,pts=get_track(con,key,start,end)
                if pts:
                    yield Airframe(f['hex'],f['reg'],f['model'],f['name']),f['call'],pts
        src={**info['source'],"member_limit":info["source"].get("member_limit") or True}
        # Excerpts renumber segments. A partial cut must not point at a
        # provider frame from the uncut source after that renumbering.
        src.pop('frames',None)
        write_index(out,rows(),src)


def payload(index,at=None,box=None):
    info=selected(index)
    if info['source']['kind']=='demo':
        info['key']='simulation'
        info.pop('index_seconds',None)
    if at:info["preferred"]=at
    if box:
        w,s,e,n=box
        info["start"]=[(w+e)/2,(s+n)/2,e-w,"Archive excerpt"]
    with closing(connect(index)) as con:
        flights=[]
        for row in con.execute('SELECT id FROM flights ORDER BY id'):
            f,points=get_track(con,row[0])
            flights.append(dict(f,points=points))
    reportfile=ROOT/'results/study.json'
    report=json.loads(reportfile.read_text()) if reportfile.exists() else None
    return dict(atlas=json.loads((WEB/'assets/atlas.json').read_bytes()),
                airports=json.loads((WEB/'assets/airports.json').read_bytes()),
                eligibility={"pattern":AIRLINERS.pattern,"operators":sorted(AIRLINES),"modes":MODES},
                report=report,data=dict(summary=info,flights=flights))


def render(file,data,private=False):
    if not private and data['data']['summary']['source']['kind']!='demo':
        raise ValueError("This build accepts simulated data only.")
    if private and not file.resolve().is_relative_to((ROOT/'.local').resolve()):
        raise ValueError("Private playback must stay in .local")
    html=(WEB/'index.html').read_text()
    css=(WEB/'style.css').read_text()
    for f,mime in [('PublicSans.ttf','font/ttf'),('mark.svg','image/svg+xml')]:
        ref='/assets/'+f
        inline="data:"+mime+";base64,"+b64encode((WEB/'assets'/f).read_bytes()).decode()
        css=css.replace(ref,inline)
        html=html.replace(ref,inline)
    html=html.replace('<link rel="stylesheet" href="/style.css">','<style>'+css+'</style>')
    # A single bounded data stream works on file URLs and static hosts
    # without adding an external script, worker, network request or service.
    raw=json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()
    if len(raw)>128*1024*1024:raise ValueError("Use a smaller excerpt or open a .sky file")
    seed=json.dumps(b64encode(zlib.compress(raw,6)).decode('ascii'))
    html=html.replace('<script src="/map.js"></script>','<script>window.SKY_START='+seed+'</script>\n<script>'+(WEB/'map.js').read_text()+'</script>')
    html=html.replace('<script src="/library.js"></script>','<script>'+(WEB/'library.js').read_text()+'</script>')
    html=html.replace('<script src="/sound.js"></script>','<script>'+(WEB/'sound.js').read_text()+'</script>')
    html=html.replace('<script src="/arrival.js"></script>','<script>'+(WEB/'arrival.js').read_text()+'</script>')
    html=html.replace('<script src="/choice.js"></script>','<script>'+(WEB/'choice.js').read_text()+'</script>')
    html=html.replace('<script src="/lineup.js"></script>','<script>'+(WEB/'lineup.js').read_text()+'</script>')
    html=html.replace('<script src="/replies.js"></script>','<script>'+(WEB/'replies.js').read_text()+'</script>')
    html=html.replace('<script src="/bench.js"></script>','<script>'+(WEB/'bench.js').read_text()+'</script>')
    html=html.replace('<script src="/research.js"></script>','<script>'+(WEB/'research.js').read_text()+'</script>')
    html=html.replace('<script src="/app.js"></script>','<script>'+(WEB/'app.js').read_text()+'</script>')
    html=html.replace('<meta charset="utf-8">','''<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; font-src data:; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src https://api.adsb.lol; base-uri 'none'; form-action 'none'">''')
    licenses=sorted((ROOT/'docs'/'attribution').glob('*.txt'))
    if not any(p.name=='PublicSans-OFL.txt' for p in licenses):
        raise ValueError('Missing font license')
    notices='\n\n'.join(p.name+'\n'+p.read_text() for p in licenses)
    if '-->' in notices:raise ValueError('Invalid notice')
    html=html.replace('</html>','<!--\n'+notices+'\n-->\n</html>')
    file.parent.mkdir(exist_ok=True,parents=True)
    file.write_text(html)
    if private:file.chmod(0o600)
    print("Local excerpt" if private else "Simulated offline viewer",file.name,len(html))


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--index",type=Path)
    p.add_argument("--at",type=float,help="UTC Unix seconds at center of excerpt")
    p.add_argument("--minutes",type=int,default=45)
    p.add_argument("--box",nargs=4,type=float,metavar=("WEST","SOUTH","EAST","NORTH"))
    o=p.parse_args()
    os.umask(0o077)
    DATA.mkdir(parents=True,exist_ok=True)
    db=DATA/("excerpt-"+secrets.token_hex(8)+".sqlite")
    try:
        if o.index:
            if not o.at:p.error("Give --at UTC seconds")
            preview(o.index,db,o.at,minutes=o.minutes,box=tuple(o.box) if o.box else (-180,-90,180,90))
            render(ROOT/'.local/Skyharmonic-archive.html',payload(db,o.at,o.box),True)
        else:
            build(db)
            render(ROOT/'Skyharmonic.html',payload(db))
    finally:
        db.unlink(missing_ok=True)


if __name__=="__main__":
    main()
