"""Audit each synthetic place/time decision and reaggregate both cohorts."""
from hashlib import sha256
import json
import math
from pathlib import Path
from statistics import median

ROOT=Path(__file__).resolve().parents[1]
INPUTS={'docs/pair-design.md','tools/pairing.cjs','tools/engine.cjs','web/inference.js',
        'web/simulation.js','web/compute.js','web/evidence.js','results/simulated.json'}
GROUPS=(101,701)
MODES=('first','both')
CONTROLS=('missing','swapped','shifted')
MAX_PAIRS=64*64*61
# Pin the decisions as well as their generating inputs. Structural counts
# alone cannot catch a changed hit flag. A fresh Node replay is the check
# on this reference when intentionally changing the experiment.
RELEASE_ROWS='cf216cae39f08053fe99f349871f49905020e4cb428ea54d215bba9f5dfbdab0'


def require(condition):
    if not condition:raise ValueError('Inconsistent synthetic place and time comparison.')


def mass(value,minimum):
    require(type(value) in (int,float) and math.isfinite(value) and minimum-1e-9<=value<=1+1e-9)


def count(value,low,high):
    require(type(value) is int and low<=value<=high)


def illustration():
    """One public synthetic example in display order, with no map coordinates."""
    source=json.loads((ROOT/'web/assets/examples.json').read_bytes())
    require(source['model']==sha256((ROOT/'web/inference.js').read_bytes()).hexdigest())
    example=source['examples'][0]
    summary=example['all']
    def unpack(values):
        return dict(zip(values[::2],values[1::2],strict=True))
    # Sort east to west, with a consistent row for each shaded cell.
    cells=sorted(unpack(summary['region']),key=lambda k:(-(k%64),k//64))
    lookup={cell:i for i,cell in enumerate(cells)}
    start,end=summary['lo']+30,summary['hi']+30
    times=summary['time'][start:end+1]
    spatial=unpack(summary['mass'])
    pairs={}
    mass_by_cell={}
    mass_by_time=[0.]*61
    for i,w in unpack(example['joint']).items():
        sample,b=divmod(i,61)
        k=sample//9
        mass_by_cell[k]=mass_by_cell.get(k,0)+w
        mass_by_time[b]+=w
        if k in lookup and start<=b<=end:
            key=(lookup[k],b-start)
            pairs[key]=pairs.get(key,0)+w
    require(all(v>0 for v in pairs.values()))
    require(mass_by_cell.keys()==spatial.keys())
    require(all(math.isclose(v,spatial[k]) for k,v in mass_by_cell.items()))
    require(all(math.isclose(a,b) for a,b in zip(mass_by_time,summary['time'],strict=True)))
    total=summary['total']
    require(math.isclose(sum(spatial.values()),total) and math.isclose(sum(summary['time']),total))
    return dict(lo=summary['lo'],hi=summary['hi'],share=sum(pairs.values())/total,
                places=[spatial[k]/total for k in cells],times=[v/total for v in times],
                pairs=[[i,j,v/total] for (i,j),v in sorted(pairs.items())])


def check_mode(fit):
    require(type(fit['answered']) is bool)
    if not fit['answered']:
        require(set(fit)=={'answered'})
        return
    require(set(fit)=={'answered','shown','possible','supported','share','joint','product'})
    require(type(fit['shown']) is bool)
    count(fit['possible'],1,MAX_PAIRS)
    count(fit['supported'],1,fit['possible'])
    # Each marginal set has at least 90% of the model weight.
    mass(fit['share'],.8)
    for key in ('joint','product'):
        rank=fit[key]
        require(set(rank)=={'count','hit','share','zero'} and type(rank['hit']) is bool)
        count(rank['count'],1,MAX_PAIRS)
        count(rank['zero'],0,rank['count']-1)
        mass(rank['share'],.90)
    require(fit['joint']['zero']==0)


def aggregate(group,mode):
    fits=[row[mode] for row in group if row[mode]['answered']]
    report={'answers':len(fits),'sessions':len(group),'in_display':sum(f['shown'] for f in fits)}
    if not fits:return report
    report.update(median_display_share=median(f['share'] for f in fits),
                  median_supported_fraction=median(f['supported']/f['possible'] for f in fits),
                  below_ninety=sum(f['share']<.9-1e-9 for f in fits))
    for key in ('joint','product'):
        report[key]={'covered':sum(f[key]['hit'] for f in fits),
                     'median_pairs':median(f[key]['count'] for f in fits),
                     'median_weight':median(f[key]['share'] for f in fits),
                     'median_empty':median(f[key]['zero']/f[key]['count'] for f in fits)}
    report['median_count_ratio']=median(f['product']['count']/f['joint']['count'] for f in fits)
    return report


def summarize(rows,prior):
    require(len(rows)==24 and len(prior)==12)
    result={}
    for j,start in enumerate(GROUPS):
        group=rows[12*j:12*(j+1)]
        for i,r in enumerate(group):
            require(set(r)=={'seed','donor',*MODES,*CONTROLS})
            count(r['seed'],start+i,start+i)
            donor=start+(i+1)%12
            count(r['donor'],donor,donor)
            for key in MODES:
                fit=r[key]
                check_mode(fit)
                if j==0:
                    old=prior[i][key]
                    require(prior[i]['seed']==r['seed'] and old['answered']==fit['answered'])
                    if old['answered']:
                        require(fit['shown']==(old['spatial'] and old['temporal'] and old['paired']))
                        require(fit['possible']==round(old['area']/.09765625)*(old['span']+1))
            require(not r['both']['answered'] or r['first']['answered'])
            for key in CONTROLS:
                control=r[key]
                require(set(control)=={'qualified','answered'} and all(type(v) is bool for v in control.values()))
                require(not control['answered'] or (control['qualified'] and r['first']['answered']))
            require(not r['shifted']['qualified'])
        result[str(start)]={key:aggregate(group,key) for key in MODES}
        for key in CONTROLS:
            result[str(start)][key]={field:sum(r[key][field] for r in group) for field in ('qualified','answered')}
    return result


def check_ledger(data):
    require(set(data)=={'inputs','rows'} and set(data['inputs'])==INPUTS)
    rows=json.dumps(data['rows'],sort_keys=True,separators=(',',':'),allow_nan=False).encode()
    require(sha256(rows).hexdigest()==RELEASE_ROWS)
    for name,expected in data['inputs'].items():
        require(sha256((ROOT/name).read_bytes()).hexdigest()==expected)
    return summarize(data['rows'],json.loads((ROOT/'results/simulated.json').read_bytes())['rows'])


def verify():
    return check_ledger(json.loads((ROOT/'results/pairing.json').read_bytes()))


if __name__=='__main__':
    print(json.dumps(verify(),indent=2))
