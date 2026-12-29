"""Offline recount of timings and the correctness checks they accompany."""
from hashlib import sha256
import json
import math
from pathlib import Path
import statistics as stats

ROOT=Path(__file__).resolve().parents[1]
EXPECTED='da5240f72e2ac74433ccce95eb8c452cd6be0d547d312b358d19a29e9f509e75'
FILES={'docs/runtime-design.md','tools/engine.cjs','tools/benchmark.cjs','web/library.js','web/map.js',
       'web/inference.js','web/scan.js','web/compute.js'}


def check(ok):
    if not ok:raise ValueError('Runtime report is inconsistent')


def measure(values):
    check(len(values)>=1 and all(len(v)==2 and all(type(x) is int and x>=0 for x in v)
                                 and v[0]>0 for v in values))
    out={}
    for i,(name,factor) in enumerate([('elapsed',1_000_000),('cpu',1000)]):
        numbers=sorted(v[i]/factor for v in values)
        out[name]=[round(stats.median(numbers),4),round(numbers[math.ceil(.9*len(numbers))-1],4),
                   round(sum(numbers),4)]
    return out


def timing(t):
    return measure([t])['elapsed'][0]


def inspect(data):
    check(set(data)=={'archive','solver','begin','end','machine','files'})
    check(set(data['files'])==FILES)
    for key,h in data['files'].items():check(sha256((ROOT/key).read_bytes()).hexdigest()==h)
    a=data['archive']
    check([a['archive_bytes'],a['positions'],a['flights']]==[935569270,46716427,105551])
    check(a['directory_reads']==3 and 0<a['directory_bytes']<5000000 and a['corrupt_rejected'])
    check(len(a['frames'])==4 and sum(q['brackets'] for q in a['frames'])==2023)
    frames=[]
    for q in a['frames']:
        check(q['reads']>0 and q['bytes']>0 and q['extra']==0 and q['segments']>0)
        frames.append({**q,'first':timing(q['first']),'repeat':timing(q['repeat'])})
    look=a['lookups']
    check(look['segments']==a['flights'] and look['typed_bytes']==5722832)
    samples=look['observations']
    check(len(samples)==320 and 1<=look['unique']<=160)
    for j,r in enumerate(samples):
        check(set(r)=={'kind','width','hits','indexedFirst','indexed','scan'})
        k=min(j,319-j)
        check(r['indexedFirst']==(j%2==0))
        check(r['kind']==('call','hex','reg','model')[k%4])
        check(r['width']==('2','3','full')[k//4%3])
        check(0<r['hits']<=40 and r['hits']==samples[319-j]['hits'])
    def profile(items):
        return {k:measure([r[k] for r in items]) for k in ('indexed','scan')}
    all_queries=profile(samples)
    build=measure([look['first']])
    speed={}
    for name in ('elapsed','cpu'):
        baseline=all_queries['scan'][name][2]
        index=all_queries['indexed'][name][2]
        check(min(baseline,index)>0)
        speed[name]=[round(baseline/index,4),round(baseline/(index+build[name][2]),4)]
    task=data['solver']
    check(task['seconds']==42 and task['passes']==2 and task['steady_declined'])
    check(task['observed']==[8.3984375,-28,28,.390625,6,8,166] and len(task['samples'])==5)
    ops=('extract','first','second','combine')
    check(all(set(row)==set(ops) for row in task['samples']))
    solve={k:measure([row[k] for row in task['samples']]) for k in ops}
    check(set(data['machine'])=={'cpu','arch','ramGiB','processors','system','kernel','runtime'})
    for phase in ('begin','end'):
        check(set(data[phase])=={'day','load'} and len(data[phase]['load'])==3)
    return dict(machine=data['machine'],load=[data[p]['load'] for p in ('begin','end')],
                measurements=len(samples),unique=look['unique'],index_bytes=look['typed_bytes'],
                directory_bytes=a['directory_bytes'],open_ms=timing(a['open']),
                build=build,queries=all_queries,speed=speed,
                by_field={k:profile([r for r in samples if r['kind']==k]) for k in ('call','hex','reg','model')},
                frames=frames,solve=solve)


def display(runs):
    """The viewer needs aggregate durations only. Keep the complete table in the source."""
    return [dict(queries=q['queries'],speed=q['speed'],build=q['build']) for q in runs]


def verify(path=None):
    raw=(path or ROOT/'results/performance.json').read_bytes()
    check(sha256(raw).hexdigest()==EXPECTED)
    result=json.loads(raw)
    check(len(result)==2)
    a,b=map(inspect,result)
    check(a['machine']==b['machine'])
    for k in ('files','machine'):check(result[0][k]==result[1][k])
    q,r=[v['archive']['lookups']['observations'] for v in result]
    check(all(x['hits']==y['hits'] for x,y in zip(q,r,strict=True)))
    return [a,b]


if __name__=='__main__':print(json.dumps(verify(),indent=2))
