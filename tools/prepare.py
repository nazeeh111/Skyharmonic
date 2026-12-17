"""Fetch public benchmarks before offline analysis. No local input leaves the host.

Run from the project root. Only named public research assets are staged.
This installer is separate from the offline scorer and the explorer.
"""
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.parse import quote
import argparse, os, hashlib, re, json, sys, shutil, io, zipfile, tempfile, subprocess

BASE=Path(__file__).resolve().parents[1]
CACHE=BASE/'.local/sources'
Z=CACHE/'zenodo'
ZENODO={
 "README.txt":"0b770c69a67d64c59ee1c62ee30a07ba",
 "final_results_40_cases.csv":"33e249ce500f678d533150a65ec67118",
 "raw_flight_data.zip":"3f41bfd6ebaaddb86bdc50ae306c4093",
 "frequency_vs_time_40_cases.pdf":"1de906bc1cfaad36c47e16d83088f5c8",
 "results_for_all40_flights.pdf":"450816d44c6019e709e2380662c1919f"
}
AW="9dacbaaa8363a267dd5674429410fb4904f21b1c"


def public_url(name):
    if name not in ZENODO:
        raise ValueError("Unexpected name")
    return "https://zenodo.org/api/records/24075029/files/"+name+"/content"


def present(name):
    dest=Z/name
    if dest.is_file():
        with dest.open("rb") as fh:
            if hashlib.file_digest(fh,"md5").hexdigest()!=ZENODO[name]:
                raise ValueError("Existing local file failed verification. Check it before continuing.")
        return True
    return False


def accept(stream,length,name):
    if not 0<length<=145_000_000:
        raise ValueError("Unexpected length")
    if present(name):
        return
    h=hashlib.md5()
    with tempfile.NamedTemporaryFile(dir=Z) as f:
        while length:
            b=stream.read(min(length,1048576))
            if not b:
                raise ValueError("Short file")
            f.write(b)
            h.update(b)
            length-=len(b)
        if h.hexdigest()!=ZENODO[name]:
            raise ValueError("Publisher checksum mismatch")
        f.flush()
        os.link(f.name,Z/name)
    print("Verified",name,flush=True)


def load_zenodo(directory,table_only=False,figures=False):
    for name in ZENODO:
        if figures!=name.endswith('.pdf'):continue
        if table_only and name.endswith(".zip"):continue
        if present(name):
            print("Already verified",name)
        elif directory:
            path=directory/name
            with path.open("rb") as f:
                accept(f,path.stat().st_size,name)
        else:
            with urlopen(Request(public_url(name),headers={"User-Agent":"Skyharmonic/1 (research)"}),timeout=180) as response:
                with tempfile.TemporaryFile(dir=Z) as f:
                    n=0
                    while block:=response.read(1048576):
                        n+=len(block)
                        if n>145000000:raise ValueError("Unexpected length")
                        f.write(block)
                    f.seek(0)
                    accept(f,n,name)


def get_aw(directory=None):
    folder=CACHE/'aircraftwitness-main'
    pins=json.loads((BASE/'docs/aircraftwitness-sha256.json').read_bytes())
    missing={}
    for name,pin in pins.items():
        path=Path(name)
        if path.is_absolute() or '..' in path.parts or not re.fullmatch(r'[a-zA-Z0-9._/-]+',name):
            raise ValueError("Unexpected benchmark path")
        dest=folder/path
        if dest.exists():
            if hashlib.sha256(dest.read_bytes()).hexdigest()!=pin:
                raise ValueError("Existing benchmark retained. Check its version.")
        else:missing[name]=pin
    payload={}
    if missing and directory:
        payload={name:(Path(directory)/name).read_bytes() for name in missing}
    elif missing:
        # Select data only. The experiment never runs code from a downloaded archive.
        with urlopen("https://codeload.github.com/nyu-kr/aircraftwitness/zip/"+AW,timeout=120) as r:
            data=r.read(12_000_000)
        with zipfile.ZipFile(io.BytesIO(data)) as source:
            if source.comment!=AW.encode():
                raise ValueError("Wrong AircraftWitness revision")
            roots={entry.split('/')[0] for entry in source.namelist()}
            if len(roots)!=1:raise ValueError("Ambiguous archive root")
            prefix=roots.pop()+'/'
            payload={name:source.read(prefix+name) for name in missing}
    for name,raw in payload.items():
        if hashlib.sha256(raw).hexdigest()!=missing[name]:raise ValueError("Unexpected published file")
    for name,raw in payload.items():
        dest=folder/name
        dest.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
        with dest.open('xb') as fp:fp.write(raw)
    print('Verified',len(pins),'pinned AircraftWitness inputs')


def get_day(day):
    import datetime
    clean=datetime.date.fromisoformat(day)
    tag="v"+clean.strftime("%Y.%m.%d")+"-planes-readsb-prod-0"
    source=f"https://api.github.com/repos/adsblol/globe_history_{clean.year}/releases/tags/{tag}"
    manifest=CACHE/(tag+".json")
    if not manifest.exists():
        with urlopen(source,timeout=45) as response:
            manifest.write_bytes(response.read())
    listing=json.loads(manifest.read_text())
    assert listing["tag_name"]==tag
    for a in listing["assets"]:
        if not re.fullmatch(re.escape(tag)+r"\.tar(\.[a-z]{2})?",a["name"]):
            continue
        dest=CACHE/a["name"]
        expected=f"https://github.com/adsblol/globe_history_{clean.year}/releases/download/{tag}/{dest.name}"
        if a["browser_download_url"]!=expected:
            raise ValueError("Unexpected release host")
        if not dest.is_file() or dest.stat().st_size<a["size"]:
            subprocess.run(["curl","-fsSL","--retry","2","--continue-at","-","--output",str(dest),expected],check=True)
        with dest.open("rb") as f:
            if "sha256:"+hashlib.file_digest(f,"sha256").hexdigest()!=a["digest"]:
                raise ValueError("Archive part checksum mismatch")
        print("Verified",dest.name)
    print(f"Index with python -m sky.archive --resume .local/sources/{tag}.json .local/sources/{tag}.tar* -o .local/data/{day}.sqlite")


def waveforms(directory=None,mirror=False):
    """Stage the four open version 1 bundles. Download data only, never code."""
    pins=json.loads((BASE/'docs/waveform-sources.json').read_bytes())['files']
    if len(pins)!=4:raise ValueError("Expected four archive pins")
    target=CACHE/'earlier'
    target.mkdir(mode=0o700,parents=True,exist_ok=True)
    for name,pin in pins.items():
        if not re.fullmatch(r'Raw data_V_(constant|varying)_H_(constant|varying)\.zip',name):
            raise ValueError('Expected a published archive name')
        output=target/name
        def validate(path):
            if path.stat().st_size!=pin['size']:raise ValueError('Truncated research archive')
            with path.open('rb') as fp:
                actual=hashlib.file_digest(fp,'sha256').hexdigest()
            with path.open('rb') as fp:
                md5=hashlib.file_digest(fp,'md5').hexdigest()
            if actual!=pin['sha256'] or md5!=pin['md5']:
                raise ValueError('Research archive checksum mismatch')
        if not output.exists():
            part=output.with_suffix('.download')
            if directory:
                validate(directory/name)
                with (directory/name).open('rb') as src,part.open('xb') as dst:
                    shutil.copyfileobj(src,dst)
            else:
                url=("https://raw.githubusercontent.com/Kumaryan12/soundleak/"
                    "92e0ee250453f28608a0a66b6e1dba2448d6e4eb/data/real/pathak/"+quote(name)
                    if mirror else "https://zenodo.org/api/records/23424278/files/"+quote(name)+"/content")
                # Fixed-size requests let a repeat command resume a large
                # download. Ignore a server ignoring Range only at offset 0.
                size=pin['size']
                while (offset:=part.stat().st_size if part.exists() else 0)<size:
                    last=min(offset+2*1024*1024,size)-1
                    request=Request(url,headers={"Range":f"bytes={offset}-{last}","User-Agent":"Skyharmonic/1 (research)"})
                    with urlopen(request,timeout=180) as response:
                        if response.status==206 and response.headers.get("Content-Range")==f"bytes {offset}-{last}/{size}":
                            length=last-offset+1
                        elif response.status==200 and not offset:
                            length=size
                        else:raise ValueError("Missing or inconsistent byte range")
                        block=response.read(length+1)
                        if len(block)!=length:raise ValueError("Short research archive response")
                    with part.open('ab') as dst:
                        if dst.tell()!=offset:raise ValueError("Another download is running")
                        dst.write(block)
            validate(part)
            os.link(part,output)
            part.unlink()
        validate(output)
        print('Verified',name,flush=True)


def get_subset():
    url="https://codeload.github.com/Legendile7/aircraft-sound-geolocation/zip/3da2387ca5512dcdf76e8271ba2e145b74c07da9"
    pin="add3685e3f123d1a2fb5772e8d25b92608412f2e65e7816b2f5178bad17e62a8"
    path=CACHE/'alt/pathak-alt.zip'
    path.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
    if not path.is_file():
        with urlopen(url,timeout=150) as r:payload=r.read(12_000_000)
        if hashlib.sha256(payload).hexdigest()!=pin:raise ValueError('Subset checksum mismatch')
        with path.open('xb') as f:f.write(payload)
    with path.open('rb') as src:
        if hashlib.file_digest(src,'sha256').hexdigest()!=pin:raise ValueError('Subset checksum mismatch')
    print("Verified the credited subset of 12 tracks and one waveform")


def import_anonymous(directory):
    signature=(BASE/'docs/anonymous.sha256').read_text().strip()
    if directory is None:raise ValueError('Pass the folder of twelve public recordings with --from-dir.')
    dest=CACHE/'anonymous'
    dest.mkdir(mode=0o700,exist_ok=True)
    files=[]; hashes=[]
    for n in range(1,13):
        file=directory/f"sample-{n}.wav"
        if not file.exists():file=directory/f"Sample-{n:02d}.wav"
        with file.open('rb') as f:
            hashes.append(hashlib.file_digest(f,'sha256').hexdigest())
        files.append(file)
    if hashlib.sha256(''.join(hashes).encode()).hexdigest()!=signature:
        raise ValueError('Unexpected example collection')
    for n,(file,pin) in enumerate(zip(files,hashes),1):
        out=dest/f"sample-{n}.wav"
        if not out.is_file():shutil.copyfile(file,out)
        with out.open('rb') as f:
            if hashlib.file_digest(f,'sha256').hexdigest()!=pin:raise ValueError('Existing local file mismatch')
    print("Verified 12 public signal examples")


if __name__=="__main__":
    os.umask(0o077)
    Z.mkdir(parents=True,exist_ok=True)
    parser=argparse.ArgumentParser()
    parser.add_argument("source",choices=("zenodo","figures","aircraftwitness","day","subset","anonymous","waveforms"))
    parser.add_argument("--from-dir",type=Path)
    parser.add_argument("--date",default="2026-12-15")
    parser.add_argument("--table-only",action="store_true")
    parser.add_argument("--mirror",action="store_true",help="For waveforms only, use the pinned GitHub copy of the four published ZIPs.")
    opt=parser.parse_args()
    if opt.mirror and (opt.from_dir or opt.source!="waveforms"):
        parser.error("--mirror is a remote source for waveforms only")
    if opt.source=="day":
        get_day(opt.date)
    elif opt.source=="zenodo":
        load_zenodo(opt.from_dir,opt.table_only)
    elif opt.source=="figures":
        load_zenodo(opt.from_dir,figures=True)
    elif opt.source=="aircraftwitness":
        get_aw(opt.from_dir)
    elif opt.source=="waveforms":
        waveforms(opt.from_dir,opt.mirror)
    elif opt.source=="subset":
        get_subset()
    else:
        import_anonymous(opt.from_dir)
