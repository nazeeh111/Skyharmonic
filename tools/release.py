"""Build deterministic zip files from a verified, committed publication tree.

No network, credential discovery, deployment, local observation access or
GitHub release occurs here. The branch intended for the web demo is smaller
than this source tree and carries only the viewer and the manuscript.
"""
import argparse
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
import zipfile
from check_public import ROOT,check_index,verify

SCORER_FOLDER='Skyharmonic-scorer'
PROJECT_FOLDER='Skyharmonic'
LIVE_FOLDER='Skyharmonic-Live'
LIVE_FILES={'Skyharmonic-Match.html','Skyharmonic.html','Skyharmonic.command','Skyharmonic.cmd','Prepare Day.command','Prepare Day.cmd',
            'docs/listen.md','docs/match.md','docs/recording-check.md','docs/traffic-check.md','docs/data.md',
            'output/pdf/Skyharmonic.pdf','NOTICE.md','results/study.json',
            'docs/attribution/PublicSans-OFL.txt','docs/attribution/SoundMap-MIT.txt',
            'docs/attribution/Cascade-MIT.txt','docs/attribution/Second-Lab-MIT.txt'}|{
                'sky/'+name+'.py' for name in ('__init__','__main__','archive','bundle','checkpoint','day',
                                              'demo','live','server','traffic')}
PAPER='output/pdf/Skyharmonic.pdf'
REQUIRED={'Skyharmonic-Match.html','Skyharmonic.html',PAPER,'manuscript/Skyharmonic.md','manuscript/paper.py',
          'manuscript/layout.py','tools/verify.py','sky/study/field.py','results/trials.json','results/profiles.json'}
SCORER_FILES={'NOTICE.md','.gitignore','requirements.txt','tools/verify.py','tools/prepare.py',
              'tests/__init__.py','tests/test_study.py','tests/test_field.py','tests/test_figures.py','tests/test_waveforms.py',
              'tools/recording_check.py','tools/recording_check.cjs','tools/ridge_v13.js','tools/traffic_check.cjs',
              'web/assets/airports.json','web/inference.js','web/scan.js','web/library.js','web/map.js'}
SCORER_PREFIXES=('sky/','docs/','results/')


def git(*args):
    return subprocess.check_output(['git',*args],cwd=ROOT).decode().strip()


def scorer(paths):
    return {name for name in paths if name in SCORER_FILES or
            (name.startswith(SCORER_PREFIXES) and not name.startswith('docs/assets/'))}


def document(name):
    return (ROOT/name).read_bytes()


def package(target,paths,folder,commit):
    members={name:name for name in paths}
    if folder==SCORER_FOLDER:
        members['README.md']='docs/scorer.md'
    if folder==LIVE_FOLDER:
        members['README.md']='docs/listen.md'
    files=sorted(members)
    with zipfile.ZipFile(target,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=7) as out:
        out.comment=('Skyharmonic '+commit).encode()
        for name in files:
            raw=document(members[name])
            verify(name,raw)
            item=zipfile.ZipInfo(folder+'/'+name,(2026,12,16,12,0,0))
            item.compress_type=zipfile.ZIP_DEFLATED
            item.create_system=3
            item.external_attr=(0o100755 if name in {"Skyharmonic.command","Prepare Day.command"} else 0o100644)<<16
            out.writestr(item,raw)
    with zipfile.ZipFile(target,'r') as check:
        if check.testzip() or check.namelist()!=[folder+'/'+p for p in files]:raise ValueError('Invalid zip')
        for name in files:
            if document(members[name])!=check.read(folder+'/'+name):raise ValueError('Zip content mismatch')


def produce(label,preview=False):
    if not label or not label[0].isalnum() or not label.replace('.','').replace('-','').isalnum():
        raise ValueError('Provide a local version label')
    commit=git('rev-parse','HEAD')
    if git('status','--porcelain','--untracked-files=no'):raise ValueError('Commit all tracked changes first')
    names=set(check_index())
    if set(git('ls-tree','--name-only','-r','HEAD').splitlines())!=names:raise ValueError('Tree disagrees')
    if not REQUIRED<=names:raise ValueError('Missing deliverable')
    if not preview and not {'results/traffic.json','results/refit.json','results/figure-tracks.json',
                            'results/background.json','results/background-long.json','results/event.json','results/waveforms.json',
                            'results/recording-check.json'}<=names:
        raise ValueError('Use --preview for a partial archive report')
    command=[sys.executable,'tools/verify.py']
    if not preview:command.append('--require-day')
    subprocess.run(command,cwd=ROOT,check=True)
    folder=ROOT/'dist'/label
    if not folder.resolve().is_relative_to(ROOT.resolve()):raise ValueError('Invalid distribution path')
    folder.mkdir(parents=True,exist_ok=False)
    for src in ('Skyharmonic-Match.html','Skyharmonic.html',PAPER,'manuscript/Skyharmonic.md'):
        (folder/Path(src).name).write_bytes(document(src))
    package(folder/'Skyharmonic-reproduction.zip',names,PROJECT_FOLDER,commit)
    package(folder/'Skyharmonic-scorer.zip',scorer(names),SCORER_FOLDER,commit)
    if not LIVE_FILES<=names:raise ValueError('Incomplete live app')
    package(folder/'Skyharmonic-Live.zip',LIVE_FILES|{n for n in names if n.startswith('web/')},LIVE_FOLDER,commit)
    assets=sorted(folder.iterdir())
    text=''.join(sha256(p.read_bytes()).hexdigest()+'  '+p.name+'\n' for p in assets)
    (folder/'SHA256SUMS').write_text(text,encoding='utf8')
    print(commit)
    print(text,end='')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('version')
    cli.add_argument('--preview',action='store_true')
    args=cli.parse_args()
    produce(args.version,args.preview)
