"""Verify the released aggregates without private inputs or a Python dependency.

The release ledgers are already scored. This check independently reconstructs
the counts and decision summaries. It does not need, request or infer GPS.
"""
import argparse
from collections import Counter
import csv
import hashlib
import json
import math
from pathlib import Path
from statistics import median

ROOT=Path(__file__).resolve().parents[1]
RESULTS=ROOT/'results'
POLICIES=('next','geometry','uncertainty','all')
METHODS=('chance','traffic','time','endpoint','curve')
CORRUPTIONS=('wrong','swap','missing')
PRIMARY=('uncertainty','curve','primary',6)
ARMS={(p,'curve','primary',d) for p in POLICIES for d in (0,6,30)}
ARMS.update(('next',m,'primary',6) for m in METHODS)
ARMS.update(('uncertainty','curve',c,6) for c in CORRUPTIONS)


def check(value,reason):
    if not value:
        raise ValueError(reason)


def read(name):
    def unique(pairs):
        check(len(dict(pairs))==len(pairs),'repeated field in '+name)
        return dict(pairs)
    def reject(_):
        raise ValueError('non-finite value in '+name)
    return json.loads((RESULTS/name).read_bytes(),object_pairs_hook=unique,parse_constant=reject)


def arm(r):
    return (r['policy'],r['method'],r['control'],r['delay_s'])


def check_trials(rows,ids):
    seen=set()
    for r in rows:
        key=(r['id'],arm(r))
        check(key not in seen and r['id'] in ids and arm(r) in ARMS,'unexpected or duplicate trial')
        seen.add(key)
        n=r['inspections']
        check(0<=n<=r['eligible'] and (r['policy']=='all' or n<=3),'inspection budget')
        check(0<=r['discards']<=n and r['used']+r['discards']==n,'inspection accounting')
        check(0<=r['wait_s']<=2700 and r['cpu_ms']>=0,'invalid resource use')
        if n<3 or r['policy']=='all':check(r['wait_s']==2700,'incomplete opportunity window')
        check(isinstance(r['answer'],bool) and r['answer']==(r['reason']=='accepted'),'decision reason')
        if r['answer']:
            check(r['used']>0 and r['error_m'] is not None and r['error_m']>=0,'unsupported answer')
            check(0<r['area_km2']<=12,'acceptance area')
            check(r['covered']!=r.get('false_confident',not r['covered']),'confidence flag')
        if 'inspected' in r:
            events=r['inspected']
            check(len(events)==n and sum(e['discard'] for e in events)==r['discards'],'discard mismatch')
            check(all(e['sequence']==i+1 and e['options']>=1 for i,e in enumerate(events)),'inspection order')
    check(seen=={(case,key) for case in ids for key in ARMS},'missing session or variant')


def mid(items):
    values=list(items)
    return round(float(median(values)),4) if values else None


def summary(rows):
    accepted=[r for r in rows if r['answer']]
    n=len(rows)
    k=len(accepted)
    errors=sorted(r['error_m'] for r in accepted)
    covered=sum(bool(r['covered']) for r in accepted)
    return dict(n=n,answers=k,abstentions=n-k,answer_fraction=round(k/n,5) if n else None,
                empty=sum(r['eligible']==0 for r in rows),median_m=mid(errors),
                p90_m=round(errors[math.ceil(.9*k)-1],4) if k else None,
                within_250m=sum(e<=250 for e in errors),within_1km=sum(e<=1000 for e in errors),
                over_1km=sum(e>1000 for e in errors),coverage=round(covered/k,5) if k else None,
                false_confident=k-covered,median_area_km2=mid(r['area_km2'] for r in accepted),
                median_wait_min=mid(r['wait_s']/60 for r in rows),
                median_wait_answered_min=mid(r['wait_s']/60 for r in accepted),
                median_cpu_ms=mid(r['cpu_ms'] for r in rows),
                inspections=sum(r['inspections'] for r in rows),discards=sum(r['discards'] for r in rows))


def compare(rows,claims):
    for key,actual in summary(rows).items():
        check(actual==claims[key],'aggregate disagrees on '+key)


def check_reports(rows,obj):
    def find(policy,method='curve',control='primary',delay=6):
        return [r for r in rows if arm(r)==(policy,method,control,delay)]
    for p in POLICIES:
        compare(find(p),obj['policy'][p])
        for d,block in (obj.get('delay_sensitivity') or obj['delays']).items():
            compare(find(p,delay=int(d)),block[p])
    for m in METHODS:
        compare(find('next',m),(obj.get('methods') or obj['method'])[m])
    for c in CORRUPTIONS:
        compare(find('uncertainty',control=c),obj['controls'][c])
    for key,groups in (obj.get('by_group') or obj['groups']).items():
        for name,claims in groups.items():
            compare([r for r in find('uncertainty') if r[key]==name],claims)
    for name,groups in [('matched_policies',obj['policy']),('matched_methods',obj.get('methods') or obj['method'])]:
        match=obj[name]
        check(match['max_k']==min(x['answers'] for x in groups.values()),'unreachable answer rate')
        for level in match['levels']:
            check(len({v['k'] for v in level.values()})==1,'unequal operating point')
            for v in level.values():
                check(v['coverage']==.9 and v['k']<=match['max_k'] and not v['forced_by_reason'],'unmatched strict level')
                if 'development_n' in v:
                    check((v['development_rank_required']<=v['development_n'])==v['calibration_available'],'calibration flag')


def verify_replay():
    manifest=read('replay.json')
    rows=read('trials.json')
    for key,h in manifest['design']['source'].items():
        check(hashlib.sha256((ROOT/'sky/study'/key).read_bytes()).hexdigest()==h,'simulation code differs from the plan')
    check(hashlib.sha256((ROOT/'docs/archive-design.md').read_bytes()).hexdigest()==manifest['design']['design'],'archive design digest differs')
    for name,prefix,count in [('dev','D',12),('virtual','V',20),('schedule','A',25)]:
        group=[r for r in rows if r['cohort']==name]
        check_trials(group,{f'{prefix}{i+1:02d}' for i in range(count)})
        check_reports(group,manifest['cohorts'][name])
    primary={r['id']:r for r in rows if arm(r)==PRIMARY}
    check(len(rows)==57*19 and len(primary)==57,'unexpected simulation size')
    with (RESULTS/'ledger.csv').open(newline='',encoding='utf8') as src:
        ledger=list(csv.DictReader(src))
    check(Counter(r['id'] for r in ledger)==Counter(primary.keys()),'ledger sessions')
    for case in ledger:
        row=primary[case['id']]
        for key,value in case.items():
            expected=row[key] if key!='error_m' or row['answer'] else None
            check(value==('' if expected is None else str(expected)),'ledger field '+key)
    return len(rows)


def verify_inputs():
    p=read('pathak.json')
    a=p['alignment']
    cases=a['per_trial']
    check(p['cases']==40 and p['total_45min_windows']==288 and p['unobserved_45min_windows']==263,'passage accounting')
    check(len(cases)==a['n'] and len({r['id'] for r in cases})==len(cases),'missing trajectory comparison')
    for field,flag in [('association_hits','identified'),('matched_references','matched'),('raw_below_3pct','raw_below_3pct'),
                       ('wrong_time_answers','wrong_time_answer'),('swapped_answers','swapped_answer'),('missing_track_answers','missing_answer')]:
        check(sum(r[flag] for r in cases)==a[field],'trajectory comparison '+field)
    for field,flag in [('answers','held_day_answer'),('correct','held_day_correct'),('missing_answers','held_day_missing_answer')]:
        check(sum(r[flag] for r in cases)==a['held_day_gate'][field],'held-day comparison '+field)
    detector=read('anonymous.json')
    check(len(detector['rows'])==detector['clips']==12,'detector sample count')
    for key,counts in detector['arms'].items():
        check(sum(r[key]['candidate'] for r in detector['rows'])==counts['candidates'],'detector '+key)
    witness=read('witness.json')
    for label,n,arms in [('fresh',73,12),('e2e',1600,9)]:
        vals=[m for method in witness[label].values() for m in method.values()]
        check(len(vals)==arms,'benchmark arm mismatch')
        for r in vals:
            check(r['n']==n==sum(r['statuses'].values()),'missing benchmark outcomes')
            check(r['hits']<=r['answers']==r['statuses'].get('ok',0),'answer count disagrees')
    return dict(table_rows=p['cases'],trajectory_comparisons=len(cases),paired_waves=a['n_waveforms'],
                signal_only=detector['clips'],benchmark_rows=73*12+1600*9)


def verify_background(name):
    obj=read(name+'.json')
    rows=read(name+'-trials.json')
    check(not obj['pilot'] and obj['real_traffic'] and obj['simulated_acoustics'],'wrong background source')
    check_trials(rows,{f'G{i:02d}' for i in range(1,33)})
    check_reports(rows,obj)
    return len(rows)


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--require-day',action='store_true',help='Fail if either full-day scenario is absent.')
    args=cli.parse_args()
    facts=verify_inputs()
    facts['constructed_variants']=verify_replay()
    for name in ('background','background-long'):
        if args.require_day or (RESULTS/(name+'.json')).exists():
            facts[name+'_variants']=verify_background(name)
    facts['field_trials']=0
    print(json.dumps(facts,indent=2))
    print('PASS. Verified public counts and ranked decision summaries. See the reproduction guide for raw input checks.')


if __name__=='__main__':
    main()
