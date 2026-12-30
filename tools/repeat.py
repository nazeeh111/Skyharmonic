"""Restartable, local replay of the sealed synthetic experiments.

The runner never opens recordings or site inputs. All copied files are
listed by the checked numerical protocols. A new implementation, result,
architecture or Node version gets a different checkpoint directory.
"""
from __future__ import annotations
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import platform
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
PANELS={
    'straight':('unheard','refinement'),
    'curved':('unheard','turning'),
    'exchanges':('specificity','discovery'),
    'new-exchanges':('specificity','new'),
    'precision':('reach',''),
    'clocks':('reference',''),
    'tolerance':('tolerance',''),
}


def require(ok,message):
    if not ok:raise ValueError(message)


def group(name):
    script,panel=PANELS[name]
    dest=script+('-'+panel if panel else '')
    return script,panel,'results/'+dest+'.json'


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def source(name):
    script,panel,target=group(name)
    wanted=[target]
    # Importing either family loads the first straight-flight design.
    if script in ('unheard','specificity'):wanted.extend(['results/refinement.json','results/turning.json'])
    if script=='specificity':wanted.append('results/unheard-turning.json')
    sources={}
    for file in wanted:
        p=ROOT/file
        sources[file]=digest(p)
        for path,value in json.loads(p.read_bytes())['files'].items():
            q=Path(path)
            require(len(q.parts)==2 and q.parts[0] in {'web','tools','results','docs'}
                    and q.suffix in {'.cjs','.md','.js','.json'} and not (ROOT/q).is_symlink(),
                    'Unexpected replay input.')
            require(digest(ROOT/q)==value and sources.get(path,value)==value,'Changed input '+path)
            sources[path]=value
    return sources


def same(p,value):
    require(p.is_file() and not p.is_symlink() and digest(p)==value,
            'Checkpoint differs. Left the existing file intact: '+p.name)


def copy_once(src,dest,expected):
    if not dest.exists():
        dest.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
        require(not dest.parent.is_symlink(),'Invalid checkpoint directory')
        with dest.open('xb') as w:w.write(src.read_bytes())
    same(dest,expected)


def snapshot(name,version):
    sources=source(name)
    identity=json.dumps([version,platform.machine(),name,sources],sort_keys=True)
    base=ROOT/'.local'/'replay'/sha256(identity.encode()).hexdigest()[:20]
    return base,sources


def run(name,version,status=False):
    script,panel,target=group(name)
    base,sources=snapshot(name,version)
    local=base/'.local'/script/panel
    dest=local/'summary.json'
    for folder in (base.parent.parent,base.parent,base,base/'.local',base/'.local'/script,local):
        require(not folder.is_symlink(),'Use a local checkpoint directory')
    if dest.exists():
        same(dest,sources[target])
        print('Verified saved result ·',name,flush=True)
        return
    if status:
        print(name,'· ready to resume' if local.exists() else '· not run',flush=True)
        return
    for file,value in sources.items():copy_once(ROOT/file,base/file,value)
    cmd=['node','tools/'+script+'.cjs']+([panel] if panel else [])
    proof=local/'lock.json'
    seal=json.loads((ROOT/target).read_bytes())['seal']
    if panel or not proof.exists():
        flag='--resume' if local.exists() else '--lock'
        print(name,'·',flag,flush=True)
        subprocess.run(cmd+[flag],cwd=base,check=True)
    if not panel:
        # Check the entire prediction bundle before computing any errors.
        same(proof,seal)
        subprocess.run(cmd+['--score',seal],cwd=base,check=True)
    same(dest,sources[target])
    require(source(name)==sources, 'Inputs changed during the run')
    print('Reproduced every row ·',name,flush=True)


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('panel',choices=['all',*PANELS],default='all',nargs='?')
    cli.add_argument('--status',action='store_true',help='Verify finished summaries and list pending work without running it.')
    args=cli.parse_args()
    os.umask(0o077)
    version=subprocess.check_output(['node','--version'],text=True).strip()
    selected=PANELS if args.panel=='all' else (args.panel,)
    for name in selected:run(name,version,args.status)


if __name__=='__main__':
    try:main()
    except subprocess.CalledProcessError as exc:raise SystemExit(exc.returncode) from None
    except (OSError,ValueError) as exc:raise SystemExit(str(exc)) from None
    except KeyboardInterrupt:raise SystemExit('Stopped. Repeat the same command to resume.') from None
