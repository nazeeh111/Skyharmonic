"""Cross-check each synthetic demo decision. No private input access."""
from pathlib import Path
from hashlib import sha256
import json

ROOT=Path(__file__).resolve().parents[1]
INPUTS={'docs/simulation-design.md','web/simulation.js','web/inference.js','web/compute.js','tools/scenes.cjs'}
TYPES=('first','both','drift','missing')


def require(value):
    if not value:raise ValueError('Inconsistent simulation outcome or source.')


def summarize(rows):
    require([r['seed'] for r in rows]==list(range(101,113)))
    counts={}
    for r in rows:
        require(set(r)=={'seed',*TYPES})
        for name in TYPES:
            item=r[name]
            require(type(item['answered']) is bool)
            truth=item['survived']
            require(isinstance(truth,list) and len(truth)==(1 if name=='first' else 2))
            require(type(truth[0]) is bool)
            if name=='missing':
                require(truth[1] is None)
            elif name!='first':
                require(type(truth[1]) is bool)
            if name in ('both','missing'):
                require(truth[0] is r['first']['survived'][0])
                require(not item['answered'] or r['first']['answered'])
            if not item['answered']:
                require(set(item)=={'answered','survived'})
                continue
            require(set(item)=={'answered','survived','area','span','spatial','temporal','paired'})
            require(all(type(item[k]) is bool for k in ('spatial','temporal','paired')))
            require(type(item['area']) in (int,float) and 0<item['area']<=400 and
                    (item['area']/.09765625).is_integer())
            require(type(item['span']) is int and 0<=item['span']<=60)
    for name in TYPES:
        kept=[r[name] for r in rows if r[name]['answered']]
        counts[name]=dict(answers=len(kept),cases=len(rows),
                          covered=sum(x['paired'] and x['spatial'] and x['temporal'] and all(x['survived']) for x in kept),
                          false_omissions=len(kept) if name=='missing' else 0)
    return counts


def verify():
    data=json.loads((ROOT/'results/simulated.json').read_bytes())
    require(set(data)=={'inputs','rows'} and set(data['inputs'])==INPUTS)
    for name,digest in data['inputs'].items():
        require(sha256((ROOT/name).read_bytes()).hexdigest()==digest)
    return summarize(data['rows'])


if __name__=='__main__':
    print(json.dumps(verify(),indent=2))
