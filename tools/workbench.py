"""Developer checks for Skyharmonic. Never installs packages or uploads data."""
from __future__ import annotations
import argparse
import importlib.util
from pathlib import Path
import os
import shutil
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
VERSION=(3,12)
NODE_MINIMUM=22
OPTIONAL=('numpy','scipy','pypdf','reportlab')
TEST_JS=('tests/channels.cjs','tests/listening.cjs','tests/search.cjs','tests/moments.cjs','tests/refinement.cjs','tests/turning.cjs','tests/unheard.cjs','tests/specificity.cjs','tests/interval.cjs','tests/reach.cjs','tests/lineup.cjs','tests/reference.cjs','tests/tolerance.cjs','tests/time-options.cjs','tests/replies.cjs','tests/forecast.cjs','tests/sound.cjs','tests/arrival.cjs',
         'tests/geometry.cjs','tests/turn.cjs','tests/envelope.cjs','tests/continuous.cjs','tests/disc.cjs')
INTERACTION=('tests/match-ui.cjs','tests/interaction.cjs')


def check_env():
    node=shutil.which('node')
    version=subprocess.check_output([node,'--version'],text=True).strip() if node else ''
    base=sys.version_info>=VERSION and bool(version) and int(version[1:].split('.')[0])>=NODE_MINIMUM
    libraries=all(importlib.util.find_spec(x) for x in OPTIONAL)
    ui=False
    if node:
        code="""try{
          require(process.env.SKY_TEST_DOM||"happy-dom");
          require(process.env.SKY_TEST_CANVAS||"@napi-rs/canvas").createCanvas(2,2)
        }catch(e){process.exitCode=1}"""
        ui=subprocess.run([node,'-e',code],cwd=ROOT,capture_output=True).returncode==0
    print('Python',sys.version.split()[0],'· Node',version or 'missing',flush=True)
    print('Core checks', 'ready' if base else 'need Python 3.12 and Node 22 or later')
    print('Interaction tests', 'ready' if ui else 'optional · npm install')
    print('Study and paper', 'ready' if libraries else 'optional · install requirements.txt in your virtual environment')
    return base,ui,libraries


def run(*args):
    print('→',Path(args[0]).name,*args[1:],flush=True)
    subprocess.run(args,cwd=ROOT,check=True)


def check_build():
    # Read-only check suited to a source ZIP without a git index.
    sys.path.insert(0,str(ROOT))
    from sky.matcher import build
    if __package__:
        from .check_public import verify, viewer_payload
    else:
        from check_public import verify, viewer_payload
    file=ROOT/'Skyharmonic-Match.html'
    if file.read_text()!=build():raise ValueError('Rebuild with python3 -S -m sky.matcher')
    viewer=ROOT/'Skyharmonic.html'
    viewer_text=viewer.read_text()
    verify(viewer.name,viewer_text.encode())
    import json
    seed=viewer_payload(viewer_text)
    if seed['report']!=json.loads((ROOT/'results/study.json').read_bytes()):
        raise ValueError('Study report differs. Rebuild the offline viewer.')
    for name in ('map.js','app.js','library.js','replies.js','sound.js','choice.js','bench.js','lineup.js','research.js','arrival.js'):
        if (ROOT/'web'/name).read_text() not in viewer_text:
            raise ValueError('Viewer is stale. Run python3 -S -m sky.portable')
    print('Both simulated apps match their numerical and interface sources.',flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('doctor','quick','ui','check','build','extended','limits','benchmarks','replay','resume'),
                        default='quick',nargs='?',help='Default quick test requires no package installation.')
    a=parser.parse_args().action
    py=sys.executable
    if a=='build':
        run(py,'-S','-m','sky.matcher')
        run(py,'-S','-m','sky.portable')
        check_build()
        return
    if a=='doctor':
        check_env()
        return
    if a in ('check','ui'):
        base,ui,num=check_env()
        if not base or not ui or (a=='check' and not num):
            parser.exit(2,'Missing optional test packages. See docs/development.md or use quick.\n')
    if not shutil.which('node'):parser.exit(2,'Install Node 22 or later for numerical tests.\n')
    os.environ['PYTHON']=py
    if a=='resume':
        run(py,'-S','tools/repeat.py')
        run(py,'-S','tools/benchmark_report.py','--check')
        return
    if a=='replay':
        # The first program regenerates and checks the original straight
        # and turning-pair commitments as part of each held-pass replay.
        for tool in ('tools/unheard.cjs','tools/specificity.cjs','tools/reach.cjs','tools/reference.cjs','tools/tolerance.cjs','tools/time-options.cjs'):
            run('node',tool)
        run(py,'-S','tools/benchmark_report.py','--check')
        return
    if a=='benchmarks':
        run(py,'-S','tools/benchmark_report.py','--check')
        for test in ('tests/search.cjs','tests/refinement.cjs','tests/turning.cjs','tests/unheard.cjs','tests/specificity.cjs','tests/interval.cjs','tests/reach.cjs','tests/lineup.cjs','tests/reference.cjs','tests/tolerance.cjs','tests/time-options.cjs'):
            run('node',test)
        return
    if a=='limits':
        for args in [('tests/thresholds.cjs',),('tests/geometry.cjs','--measured'),
                     ('tests/envelope.cjs','--full'),('tools/limits.cjs','--examples'),
                     ('tools/twin-grids.cjs',),('tools/enclosure-examples.cjs',),
                     ('tools/limits.cjs',),('tools/enclosure.cjs',),('tests/continuous.cjs','--search'),
                     ('tools/precision.cjs',),('tools/turning-examples.cjs',),('tools/continuous.cjs','--check-samples'),('tools/radius.cjs',)]:
            run('node',*args)
        return
    if a=='extended':
        for args in [('tools/examples.cjs',),('tests/forecast.cjs','--full'),
                     ('tests/grid.cjs',),('tests/session.cjs','--long'),('tests/channels.cjs','--stress'),('tools/scenes.cjs',),
                     ('tools/pairing.cjs',),('tools/swap-audit.cjs',),('tools/mirror.cjs',)]:
            run('node',*args)
        return
    if a!='ui':
        check_build()
        run(py,'-S','tools/verify.py','--require-day')
        run(py,'-S','tools/benchmark_report.py','--check')
        for test in TEST_JS:run('node',test)
        if a=='quick':return
        run(py,'-m','unittest','discover','-s','tests','-v')
        for test in ('tests/match.cjs','tests/session.cjs','tests/worker.cjs'):
            run('node',test)
        run(py,'-S','tools/check_clock_loss.py')
        run(py,'-S','tools/check_projection.py')
        run(py,'tools/check_lineup.py')
        run('node','tools/cover-truth.cjs')
    for flag in ('--channels','--refine','--turning','--clock-fault','--unheard','--reach','--cases','--studio'):
        run('node','tests/match-ui.cjs',flag)
    run('node','tests/interaction.cjs','Skyharmonic.html','--replies')
    for test in INTERACTION:run('node',test)


if __name__=='__main__':
    try:
        main()
    except subprocess.CalledProcessError as exc:
        raise SystemExit(exc.returncode) from None
    except (ValueError,OSError) as exc:
        raise SystemExit(str(exc)) from None
