"""Build deterministic zip files from a verified, committed publication tree.

No network, credential discovery, deployment, local observation access or
GitHub release occurs here. The branch intended for the web demo is smaller
than this source tree and carries only the viewer and the manuscript.
"""
import argparse
from hashlib import sha256
from pathlib import Path
import posixpath
import re
from urllib.parse import unquote, urlsplit
import subprocess
import sys
import zipfile
if __package__:
    from .check_public import ROOT,check_index,verify
else:
    from check_public import ROOT,check_index,verify

SCORER_FOLDER='Skyharmonic-scorer'
PROJECT_FOLDER='Skyharmonic'
LIVE_FOLDER='Skyharmonic-Live'
LIVE_FILES={'Skyharmonic-Match.html','Skyharmonic.html','Skyharmonic.command','Skyharmonic.cmd','Prepare Day.command','Prepare Day.cmd',
            'docs/listen.md','docs/match.md','docs/recording-check.md','docs/traffic-check.md','docs/data.md',
            'output/pdf/Skyharmonic.pdf','NOTICE.md','results/study.json',
            'docs/prediction-check.md','docs/prediction-design.md','docs/clock-check.md','docs/clock-design.md',
            'docs/simulation-design.md','docs/simulation-check.md','results/simulated.json','results/prediction.json',
            'docs/pair-design.md','docs/pair-check.md','results/pairing.json',
            'docs/waveform-design.md','docs/waveform-sources.json','docs/figure-design.md','docs/event-design.md',
            'docs/protocol/field.md','docs/protocol/intake.md','requirements.txt','docs/reproduction.md',
            'tools/ridge_v13.js','results/ledger.csv','results/trials.json','results/failure.json','results/event.json',
            'results/traffic.json','results/recording-check.json','results/traffic-audit.json','results/traffic-check.json',
            'results/scan-check.json','results/traffic-preview.json','results/transfer-check.json',
            'docs/attribution/PublicSans-OFL.txt','docs/attribution/SoundMap-MIT.txt',
            'docs/attribution/Cascade-MIT.txt','docs/attribution/Second-Lab-MIT.txt'}|{
                'sky/'+name+'.py' for name in ('__init__','__main__','archive','bundle','checkpoint','day',
                                              'demo','live','server','traffic')}
PAPER='output/pdf/Skyharmonic.pdf'
REQUIRED={'Skyharmonic-Match.html','Skyharmonic.html',PAPER,'manuscript/Skyharmonic.md','manuscript/paper.py',
          'manuscript/layout.py','tools/verify.py','sky/study/field.py','results/trials.json','results/profiles.json'}
SCORER_FILES={'NOTICE.md','.gitignore','requirements.txt','tools/verify.py','tools/prepare.py',
              'tests/__init__.py','tests/test_match_reports.py','tests/test_study.py','tests/test_field.py','tests/test_figures.py','tests/test_waveforms.py',
              'tools/prediction.cjs','tools/clock_fit.cjs','tools/check_prediction.py','tools/engine.cjs','tests/test_prediction.py','tests/test_scenes.py','tools/check_scenes.py',
              'web/forecast.js','web/transport.js','web/compute.js','web/simulation.js','tools/scenes.cjs',
              'tools/check_pairs.py','tests/test_pairs.py','tools/pairing.cjs','tools/swap-audit.cjs','web/evidence.js','web/assets/examples.json',
              'tools/mirror.cjs','web/examples.js',
              'tools/recheck.py','tools/recording_check.py','tools/recording_check.cjs','tools/ridge_v13.js','tools/traffic_check.cjs',
              'web/assets/airports.json','web/inference.js','web/scan.js','web/library.js','web/map.js'}
SCORER_PREFIXES=('sky/','docs/','results/')


def git(*args):
    return subprocess.check_output(['git',*args],cwd=ROOT).decode().strip()


def scorer(paths):
    return {name for name in paths if name in SCORER_FILES or
            (name.startswith(SCORER_PREFIXES) and not name.startswith('docs/assets/'))}


def document(name):
    return (ROOT/name).read_bytes()


def check_links(members,preview=False):
    """A guide copied to a ZIP root needs to work relative to that root."""
    for dest,source in members.items():
        if not dest.endswith('.md'):continue
        for link in re.findall(r'\]\(([^)\n]+)\)',document(source).decode('utf-8')):
            url=urlsplit(link)
            if url.scheme or url.netloc or not url.path:continue
            path=posixpath.normpath(posixpath.join(posixpath.dirname(dest),unquote(url.path)))
            if preview and path.startswith('results/'):continue
            if path not in members and not any(name.startswith(path+'/') for name in members):
                raise ValueError(f'Broken link in {dest}: {link}')


def package(target,paths,folder,commit,preview=False):
    members={name:name for name in paths}
    if folder==SCORER_FOLDER:
        members['README.md']='SCORER.md'
    if folder==LIVE_FOLDER:
        members['README.md']='docs/listen.md'
    check_links(members,preview)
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
                            'results/recording-check.json','results/traffic-check.json','results/scan-check.json',
                            'results/traffic-preview.json','results/transfer-check.json','results/traffic-audit.json',
                            'results/prediction.json','results/simulated.json','results/pairing.json'}<=names:
        raise ValueError('Use --preview for a partial archive report')
    live={path for path in LIVE_FILES if not (preview and path.startswith('results/') and path not in names)}
    if not live<=names or 'results/study.json' not in names:raise ValueError('Incomplete live app')
    command=[sys.executable,'tools/verify.py']
    if not preview:command.append('--require-day')
    subprocess.run(command,cwd=ROOT,check=True)
    folder=ROOT/'dist'/label
    if not folder.resolve().is_relative_to(ROOT.resolve()):raise ValueError('Invalid distribution path')
    folder.mkdir(parents=True,exist_ok=False)
    for src in ('Skyharmonic-Match.html','Skyharmonic.html',PAPER,'manuscript/Skyharmonic.md'):
        (folder/Path(src).name).write_bytes(document(src))
    package(folder/'Skyharmonic-reproduction.zip',names,PROJECT_FOLDER,commit,preview)
    package(folder/'Skyharmonic-scorer.zip',scorer(names),SCORER_FOLDER,commit,preview)
    package(folder/'Skyharmonic-Live.zip',live|{n for n in names if n.startswith('web/')},LIVE_FOLDER,commit,preview)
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
