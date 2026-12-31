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
            'docs/geometry-question.md','docs/geometry.md','docs/allowance-design.md','docs/allowance-check.md',
            'docs/learning-design.md','docs/learning-check.md','docs/limits-design.md','docs/limits-check.md',
            'docs/spectrum-design.md','docs/spectrum-check.md','docs/continuous-design.md','docs/continuous-check.md',
            'results/spectrum.json','results/continuous.json','results/choice-profiles.json',
            'docs/allocation-design.md','docs/allocation-check.md','results/allocation.json',
            'docs/choice-design.md','docs/choice-check.md','docs/enclosure-design.md','docs/background-design.md',
            'results/learning.json','results/limits.json','results/allowance.json','results/choice.json','results/enclosure.json',
            'proof/README.md','proof/FlightGeometry.lean','proof/Check.lean','proof/lean-toolchain',
            'proof/Radius.lean','proof/CheckRadius.lean','docs/radius-design.md','docs/radius-check.md',
            'results/radius.json','docs/tournament-design.md','docs/tournament-check.md','docs/runtime-design.md','docs/runtime-check.md',
            'results/performance.json','results/tournament.json','results/refinement.json','results/turning.json',
            'docs/turning-design.md','docs/turning-check.md','docs/unheard-design.md','docs/unheard-check.md',
            'docs/reach-design.md','docs/reach-math.md','docs/reach-check.md','results/reach.json',
            'docs/lineup-check.md','results/lineup.json','docs/roster-design.md','docs/roster-check.md','results/roster.json',
            'docs/reference-design.md','docs/reference-check.md','results/reference.json',
            'docs/tolerance-design.md','docs/tolerance-check.md','docs/tolerance-math.md','results/tolerance.json',
            'docs/time-options.md','docs/time-options-check.md','web/time-options.js','tools/time-options.cjs','tests/time-options.cjs','results/time-options.json',
            'results/time-witness.json','results/time-proof.json','tools/check_time_options.py','tools/check_clock_loss.py',
            'tools/tolerance.cjs','tools/tolerance-inputs.cjs','tools/tolerance_exact.py','tools/check_tolerance.py',
            'tools/check_nominal.cjs','tests/tolerance.cjs','tools/engine.cjs','tools/turning-scenes.cjs',
            'tools/reach.cjs','tools/reference.cjs','tools/check_reach.py',
            'docs/specificity-design.md','docs/specificity-check.md','results/unheard-turning.json',
            'results/unheard-refinement.json','results/specificity-new.json','results/specificity-discovery.json',
            'docs/refinement-design.md','docs/refinement-check.md','docs/projection-design.md','docs/projection-replay.md','docs/projection-math.md',
            'docs/projection-check.md','results/projection.json','docs/cover-truth-design.md','results/cover-truth.json',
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
          'manuscript/layout.py','manuscript/benchmark_note.py','manuscript/research_note.py','manuscript/note_figures.py',
          'BENCHMARKS.md','tools/benchmark_report.py','tools/benchmark_card.cjs','docs/assets/benchmarks.png',
          'manuscript/tolerance_note.py','tools/tolerance_report.py','docs/assets/clock-check.png',
          'results/tolerance.json','docs/tolerance-check.md','results/time-proof.json','results/time-options.json','results/time-witness.json','docs/time-options-check.md',
          'tools/verify.py','sky/study/field.py','results/trials.json','results/profiles.json'}
SCORER_FILES={'NOTICE.md','.gitignore','requirements.txt','tools/verify.py','tools/prepare.py',
              'tests/__init__.py','tests/test_match_reports.py','tests/test_study.py','tests/test_field.py','tests/test_figures.py','tests/test_waveforms.py',
              'tools/prediction.cjs','tools/clock_fit.cjs','tools/check_prediction.py','tools/engine.cjs','tests/test_prediction.py','tests/test_scenes.py','tools/check_scenes.py',
              'web/forecast.js','web/transport.js','web/compute.js','web/channels.js','tests/channels.cjs','tools/check_channels.py','web/simulation.js','tools/scenes.cjs',
              'tools/check_pairs.py','tests/test_pairs.py','tools/pairing.cjs','tools/swap-audit.cjs','web/evidence.js','web/assets/examples.json',
              'tools/mirror.cjs','web/examples.js',
              'tools/limits.cjs','tools/enclosure.cjs','tools/enclosure-examples.cjs','tools/twin-grids.cjs',
              'tools/allowance-trace.cjs','tools/phase-trace.cjs','tools/check_allowance.py','tools/check_choice.py',
              'tools/check_spectrum.py','tools/check_continuous.py','tools/continuous.cjs',
              'web/continuous.js','web/cover.js','tests/continuous.cjs','tests/test_spectrum.py',
              'tools/precision.cjs','web/assets/precision.json','tools/check_allocation.py','tests/test_allocation.py',
              'tests/disc.cjs','web/disc.js','tools/radius.cjs','tools/check_radius.py',
              'tests/moments.cjs','web/moments.js','web/listening.js','tests/listening.cjs',
              'tools/check_tournament.py','tools/check_performance.py','tools/benchmark.cjs','tests/test_tournament.py',
              'tools/check_refinement.py','tests/test_refinement.py',
              'tools/turning-examples.cjs','web/assets/turning.json','tools/check_turning.py','tests/test_turning.py',
              'tools/turning-scenes.cjs','tools/turning-fit.cjs','tools/turning.cjs','tests/turning.cjs',
              'web/refine.js','tools/precision-scenes.cjs','tools/refinement.cjs','tests/refinement.cjs',
              'web/transfer.js','tests/unheard.cjs','tools/unheard.cjs','tools/check_unheard.py','tests/test_unheard.py',
              'tests/reach.cjs','tests/test_reach.py','tools/check_reach.py','web/reach.js','tools/reach.cjs',
              'tests/reference.cjs','web/reference.js','tools/reference.cjs','tools/check_reference.py','tests/test_reference.py',
              'tests/replies.cjs','web/replies.js',
              'tests/tolerance.cjs','tests/test_tolerance.py','web/tolerance.js','web/fixed-answer.js','web/assets/tolerance.json',
              'tests/time-options.cjs','tools/time-options.cjs','web/time-options.js',
              'tools/check_clock_loss.py','tools/check_time_options.py','tests/test_time_options.py',
              'tools/tolerance.cjs','tools/tolerance-inputs.cjs','tools/tolerance_exact.py',
              'tools/check_tolerance.py','tools/check_nominal.cjs',
              'tests/lineup.cjs','web/lineup.js','tools/check_lineup.py','tools/check_roster.py','tools/check_roster_raw.py',
              'tools/repeat.py','tests/test_repeat.py','tests/test_roster.py',
              'web/interval.js','tests/interval.cjs','web/signature.js','tests/specificity.cjs','tools/specificity.cjs','tools/check_specificity.py','tests/test_specificity.py',
              'tests/search.cjs','tests/test_performance.py','tools/projection.cjs','tools/check_projection.py','tests/test_projection.py','tools/check_covers.py','tools/cover-truth.cjs',
              'tools/check_evidence.py','tools/check_enclosure.py','tests/test_allowance.py','tests/test_evidence.py',
              'tests/test_learning.py','tests/test_choice.py','tests/test_new_reports.py',
              'tests/geometry.cjs','tests/turn.cjs','tests/thresholds.cjs','tests/envelope.cjs','tests/arrival.cjs',
              'web/limits.js','web/envelope.js','web/mesh-cache.js','web/phase.js','web/twins.js','web/turn.js',
              'web/assets/limits.json','web/assets/twins.json','web/assets/enclosures.json','web/arrival.js',
              'tools/recheck.py','tools/recording_check.py','tools/recording_check.cjs','tools/ridge_v13.js','tools/traffic_check.cjs',
              'web/assets/airports.json','web/inference.js','web/scan.js','web/library.js','web/map.js'}
SCORER_PREFIXES=('sky/','docs/','results/','proof/')


def git(*args):
    return subprocess.check_output(['git',*args],cwd=ROOT).decode().strip()


def scorer(paths):
    return {name for name in paths if name in SCORER_FILES or
            (name.startswith(SCORER_PREFIXES) and not name.startswith('docs/assets/'))}


def desktop(paths,preview=False):
    """The same inventory is used for guide checks and ZIP creation."""
    required={name for name in LIVE_FILES if not (preview and name.startswith('results/') and name not in paths)}
    if not required<=paths or 'results/study.json' not in paths:
        raise ValueError('Incomplete live app')
    return required|{name for name in paths if name.startswith('web/')}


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
            item=zipfile.ZipInfo(folder+'/'+name,(2026,12,30,0,0,0))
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
                            'results/prediction.json','results/simulated.json','results/pairing.json',
                            'results/allowance.json','results/learning.json','results/limits.json',
                            'results/enclosure.json','results/choice.json','results/spectrum.json','results/continuous.json',
                            'results/choice-profiles.json','results/allocation.json','results/radius.json','results/projection.json',
                            'results/tournament.json','results/performance.json','results/refinement.json','results/turning.json',
                            'results/unheard-refinement.json','results/unheard-turning.json','results/specificity-new.json','results/specificity-discovery.json',
                            'results/roster.json','results/reach.json','results/reference.json',
                            'results/projection-proofs.json','results/cover-truth.json'}<=names:
        raise ValueError('Use --preview for a partial archive report')
    live=desktop(names,preview)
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
    package(folder/'Skyharmonic-Live.zip',live,LIVE_FOLDER,commit,preview)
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
