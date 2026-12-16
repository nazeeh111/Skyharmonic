"""Fetch public benchmarks before offline analysis. No local input leaves the host.

Run from the project root. Only named public research assets are staged.
This installer is separate from the offline scorer and the explorer.
"""
from pathlib import Path
from urllib.request import Request,urlopen
import argparse, os, hashlib, re, json, sys, shutil, io, zipfile, tempfile, subprocess

BASE=Path(__file__).resolve().parents[1]
CACHE=BASE/'.local/sources'
Z=CACHE/'zenodo'
ZENODO={
 "README.txt":"0b770c69a67d64c59ee1c62ee30a07ba",
 "final_results_40_cases.csv":"33e249ce500f678d533150a65ec67118",
 "raw_flight_data.zip":"3f41bfd6ebaaddb86bdc50ae306c4093"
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


def load_zenodo(directory,table_only=False):
    for name in ZENODO:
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
                    shutil.copyfileobj(response,f)
                    n=f.tell()
                    f.seek(0)
                    accept(f,n,name)


def get_aw():
    folder=CACHE/'aircraftwitness-main'
    if folder.exists():
        raise FileExistsError("Existing benchmark retained. Run the offline checks.")
    # Select data only. The archive experiment does not execute any downloaded code.
    with urlopen("https://codeload.github.com/nyu-kr/aircraftwitness/zip/"+AW,timeout=120) as r:
        data=r.read(12_000_000)
    with zipfile.ZipFile(io.BytesIO(data)) as f:
        if f.comment!=AW.encode():
            raise ValueError("Wrong AircraftWitness revision")
        for name in ("results/fresh_rows.csv","results/e2e_rows.csv","results/fresh_results.json",
                     "results/e2e_results.json","data/benchmark_answers.jsonl","data/coverage.jsonl",
                     "data/livermore_published_passes.csv","data/results.csv","NOTICE.md","LICENSE"):
            out=folder/name
            out.parent.mkdir(parents=True,exist_ok=True)
            out.write_bytes(f.read("aircraftwitness-"+AW+"/"+name))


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
    print(f"Index with python -m sky.archive .local/sources/{tag}.json .local/sources/{tag}.tar* -o .local/data/{day}.sqlite")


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
    parser.add_argument("source",choices=("zenodo","aircraftwitness","day","subset","anonymous"))
    parser.add_argument("--from-dir",type=Path)
    parser.add_argument("--date",default="2026-12-15")
    parser.add_argument("--table-only",action="store_true")
    opt=parser.parse_args()
    if opt.source=="day":
        get_day(opt.date)
    elif opt.source=="zenodo":
        load_zenodo(opt.from_dir,opt.table_only)
    elif opt.source=="aircraftwitness":
        get_aw()
    elif opt.source=="subset":
        get_subset()
    else:
        import_anonymous(opt.from_dir)
