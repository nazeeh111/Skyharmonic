"""Tiny integer certificates for the exploratory ±1.5 s clock comparison.

All inputs are simulated. The checker needs Python and the existing Node
generator for the synthetic keys. It never opens an audio file. A slower
--rebuild synthesizes and refits each supported case before checking.
"""
from __future__ import annotations

import argparse
from fractions import Fraction as F
from hashlib import sha256
import json
from math import ceil, isqrt, lcm
import subprocess

if __package__:
    from .check_time_options import verify as options
    from .check_tolerance import ROOT, integer, require, verify as original
    from .check_reach import verify_geometry
    from .tolerance_exact import mass
else:
    from check_time_options import verify as options
    from check_tolerance import ROOT, integer, require, verify as original
    from check_reach import verify_geometry
    from tolerance_exact import mass

PATH=ROOT/'results/time-proof.json'
CHECKSUM='69896fc310b25d874f6d8f71c6c0bd5a6c1614a9fca74db44d378279dbd4f2b9'
BILLION=10**9
ARMS={'two':('a','b'),'three':('a','b','c'),'absent':('a','removed','c'),
      'exchange':('a','swapped','c'),'fault':('a','slip','c')}


def node(code,values):
    return json.loads(subprocess.check_output(['node','-e',code],cwd=ROOT,
                      input=json.dumps(values).encode()))


def make_profiles(sparse,names):
    passes=[{k:v for k,v in zip(sparse[name][::2],sparse[name][1::2],strict=True)} for name in names]
    grids=[mass(passes)]+[mass(passes[:i]+passes[i+1:]) for i in range(len(passes))]
    active={(x,y) for x,y,t in grids[0]}
    # For positive simultaneous weight the disk must touch a full-fit site.
    # Two sites more than 2 radii apart cannot both contribute. Retain every
    # denominator including sites omitted by this lossless reduction.
    def nearby(x,y):
        return any(25*((x-a)**2+(y-b)**2)<=576 for a,b in active)
    return [[sum(g.values()),[[x,y,t,w] for (x,y,t),w in sorted(g.items())
                             if w>0 and nearby(x,y)]] for g in grids]


def waveforms(row):
    return node("""
const [s,d]=JSON.parse(require('fs').readFileSync(0))
require('./tools/tolerance-inputs.cjs').measure(s,d).then(fields=>{
  const out={}
  for(const [name,a] of Object.entries(fields)){
    if(!a)continue
    const entries=[]
    for(let i=0;i<a.length;i++)if(a[i])entries.push(i,a[i])
    out[name]=entries
  }
  console.log(JSON.stringify(out))
})
""",[row['seed'],row['donor']])


def build(producer=waveforms):
    data=[]
    for row in original()['rows']:
        names=[k for k,v in row['arms'].items() if v['decision']=='answer']
        if not names:continue
        obs=producer(row)
        data.append([row['seed'],{k:make_profiles(obs,ARMS[k]) for k in names}])
        print('Prepared',len(data),'supported sessions',flush=True)
    return data


def serialize(data):
    return (json.dumps(data,separators=(',',':'))+'\n').encode()


def truth(seeds):
    return node("""
const {generate}=require('./tools/turning-scenes.cjs')
const query=JSON.parse(require('fs').readFileSync(0))
console.log(JSON.stringify(query.map(s=>{const {x,y,offset}=generate(s,true);return [x,y,offset]})))
""",seeds)


def inspect(grids,base,ties,key,masks):
    common=lcm(*(den for den,_ in grids))
    cloud=[]
    for den,rows in grids:
        require(type(den) is int and 0<den<=2**200 and 0<sum(p[3] for p in rows)<=den)
        table={}
        require(len(set(tuple(u[:3]) for u in rows))==len(rows))
        for x,y,t,w in rows:
            require(integer(x,0,191) and integer(y,0,191) and integer(t,-30,30) and integer(w,1,den))
            table.setdefault((x,y),[]).append((t,(common//den)*w))
        cloud.append(table)
    expected=base['weights'][3][1][0]
    # A 3 s error interval at a half-integer proposal visits three open
    # cells. Their four-bin windows have a two-bin intersection. At an
    # integer time it visits four cells. Consider all supported proposals.
    targets=range(-59,60,2)
    best=0
    feasible=0
    candidate=None
    target_time=F(key[2])
    # All half-integer centres within half a second of the key, including
    # both endpoints if the key itself is integral.
    allowed={j for j in targets if abs(j-2*target_time)<=1}
    require(allowed)
    centres=0
    for mask in masks:
        offsets=mask['points']
        placements=sorted({(x-u,y-v) for x,y in cloud[0] for u,v in offsets
                           if 0<=x-u<192 and 0<=y-v<192})
        for x,y in placements:
            # Explicit sums over every open cell. No floating point and no
            # profile or monotone stack from the app.
            worst={}
            for k,grid in enumerate(cloud):
                sums={}
                for dx,dy in offsets:
                    for t,w in grid.get((x+dx,y+dy),()):
                        for j in (t-2,t-1,t,t+1):
                            sums[j]=sums.get(j,0)+w
                if not k:worst=sums
                else:worst={t:min(w,sums[t]) for t,w in worst.items() if t in sums}
                if not worst:break
            centres+=1
            for j in worst:
                t=2*j+3
                if not -59<=t<=59:continue
                w=min(worst[j],worst.get(j+1,0),worst.get(j+2,0))
                if not w:continue
                best=max(best,w)
                if t not in allowed:continue
                feasible=max(feasible,w)
                # A positive certificate uses a real disk centre, not just
                # the subset relation between the maximal masks.
                a=F((50*x+25+2*mask['u'])*20000,50*192)-10000
                b=F((50*y+25+2*mask['v'])*20000,50*192)-10000
                dist=(a-F(key[0]))**2+(b-F(key[1]))**2
                if dist<=250**2:
                    record=(w,-dist,-abs(F(t,2)-target_time))
                    if candidate is None or record>candidate:candidate=record
    require(best>0 and round(F(best*BILLION,common))==expected)
    if base['errors'] is None:return None
    possible=(best-feasible)*BILLION<=common
    require(possible==ties['possible'])
    result={'time_possible':possible,'placements':centres,
            'loss':round(F((best-feasible)*BILLION,common)),'joint_witness':False}
    if candidate and (best-candidate[0])*BILLION<=common:
        square=-candidate[1]*10000
        cm=isqrt(ceil(square))
        if cm*cm<square:cm+=1
        result.update(joint_witness=True,cm=cm,ms=ceil(-candidate[2]*1000),
                      exact=candidate[0]==best)
    return result


def recount(data):
    old=original()
    audit=options()
    by_seed={row['seed']:row['arms'] for row in old['rows']}
    selected={row['seed']:row['answers'] for row in audit['rows'] if row['answers']}
    require([v[0] for v in data]==list(selected))
    answers={}
    masks=verify_geometry()
    for (seed,arms),key in zip(data,truth(list(selected)),strict=True):
        require(set(arms)==set(selected[seed]))
        for k,profiles in arms.items():
            require(len(profiles)==len(ARMS[k])+1)
            record=inspect(profiles,by_seed[seed][k],selected[seed][k],key,masks)
            answers[seed,k]=record
    return answers


def exhibit(answers):
    original_rows=original()['rows']
    rows=[]
    for row in original_rows:
        seed=row['seed']
        old=row['arms']['three']
        if old['decision']!='answer':continue
        summary=answers[seed,'three']
        a,b=old['errors'][0],old['errors'][3]
        card={'seed':seed,'weights':[old['retained'][0],old['retained'][3]],
              'errors':[a[:2],b[:2]],'hits':[a[3],b[3]],'cost':summary['loss'],
              'other':None}
        if summary['joint_witness'] and not b[3]:
            require(summary['exact'])
            card['other']=[summary['cm'],summary['ms']]
        rows.append(card)
    require(len(rows)==15)
    return {'scheduled':64,'rows':rows}


def verify():
    raw=PATH.read_bytes()
    require(sha256(raw).hexdigest()==CHECKSUM)
    answers=recount(json.loads(raw))
    for k in ('two','three'):
        latest=[r for (s,name),r in answers.items() if name==k]
        require(all(r['time_possible']==r['joint_witness'] for r in latest))
        require(all(r['exact'] for r in latest if r['joint_witness']))
        print(k,len(latest),'fits,',sum(r['time_possible'] for r in latest),'admissible times,',
              sum(r['joint_witness'] for r in latest),'joint witnesses')
    print('PASS ·',len(answers),'independent integer maxima checked against sealed results')
    return answers


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rebuild',action='store_true',help='Regenerate all needed synthetic waveforms first')
    if parser.parse_args().rebuild:
        require(serialize(build())==PATH.read_bytes())
    examples=exhibit(verify())
    require(serialize(examples)==(ROOT/'results/time-witness.json').read_bytes())
    print('PASS · demo cards match the original answers and the exact witnesses')
