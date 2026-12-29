"""Export non-spatial coverage counts from one complete, sealed virtual day.

The scorer retains ordered ranks and sizes, never cell indices, positions,
mass arrays, traffic timestamps or audio. There is no field input.
"""
import argparse
import os
import numpy as np

from .choice import DELAYS,FILES,GEOMETRIES,POLICIES,generated
from .common import PRIVATE,ROOT,RESULTS,require,offline,read,filehash
from .estimator import GRID,cell
from .profiles import release_profile
from .score import rank_curve


def build(folder,expected):
    index=folder/'answers.lock'
    require(filehash(index)==expected,'incorrect answer seal')
    manifest=read(index)
    require(manifest['files']=={p:filehash(ROOT/p) for p in FILES},'different experiment')
    names=[f'G{i+1:02d}' for i in range(32)]
    tokens={name+'-'+str(d) for name in names for d in DELAYS}
    require(set(manifest['answers'])==tokens,'incomplete answer seal')
    for key,h in manifest['answers'].items():
        require(filehash(folder/(key+'.json'))==h,'changed window')
    lookup={(r['id'],r['policy']):r for r in read(RESULTS/'choice.json')['rows']
            if r['control']=='primary' and r['delay']==6}
    rows,curves=[],{}
    for name,(position,_) in zip(names,generated(),strict=True):
        idx=cell(*position)
        window=read(folder/(name+'-6.json'))
        primary=[r for r in window['rows'] if r['control']=='primary']
        require([r['policy'] for r in primary]==list(POLICIES),'policy order')
        for r in primary:
            p=r['policy']
            require(r['id']==name and r['delay']==6,'wrong input window')
            for g in GEOMETRIES:
                q=r[g]
                key='-'.join((name,p,g))
                path=folder/(key+'.npy')
                require(filehash(path)==q['surface'],'changed probability surface')
                w=np.load(path,allow_pickle=False)
                require(w.shape==(GRID*GRID,) and np.isfinite(w).all() and w.min()>=0 and
                        abs(float(w.sum())-1)<1e-6,'bad probability grid')
                public=lookup[name,p][g]
                require(all(public[x]==q[x] for x in ('used','score','area_km2','reason','answer')),
                        'published result differs')
                if not q['used']:continue
                curves[key]=rank_curve(w,idx)
                rows.append(dict(id=name,method=g,cohort='background',policy=p,used=q['used'],
                                 delay_s=6,control='primary',token=key))
    dest=folder/'rank-counts.json'
    require(not dest.exists(),'existing counts retained')
    release_profile(rows,curves,dest)
    return dest


def main():
    os.umask(0o077)
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('label',help='Completed virtual replay under .local/choices')
    cli.add_argument('--pin',required=True,help='The exact answer seal from the replay')
    cli.add_argument('--candidate',action='store_true',help='Write new local counts before publication')
    args=cli.parse_args()
    require(args.label.replace('-','').isalnum(),'invalid local label')
    with offline():
        p=build(PRIVATE/'choices'/args.label,args.pin)
        if not args.candidate:
            require(read(p)==read(RESULTS/'choice-profiles.json'),'different rank profiles')
        print('Checked non-spatial rank counts',filehash(p))


if __name__=='__main__':main()
