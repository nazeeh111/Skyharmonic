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


def tie(code):
    payload=json.dumps(['tie',code],separators=(',',':')).encode()
    return hashlib.sha256(payload).hexdigest()


def verify_coverage(rows,report,profile):
    """Independently verify retrospective region sizes from non-spatial counts."""
    check(profile['schema']==1 and profile['side_cells']==160 and profile['cell_km2']==1/64,'wrong grid')
    cohort=rows[0]['cohort']
    checks=0
    for entry,labels in [('matched_policies',POLICIES),('matched_methods',METHODS),
                         ('matched_signals',('time','endpoint','curve'))]:
        if entry not in report:continue
        for forced in (False,True):
            result=report[entry]
            if forced:result=result['ranked_only']
            candidates={}
            for label in labels:
                p,m=(label,'curve') if entry=='matched_policies' else ('next',label)
                items=[r for r in rows if arm(r)==(p,m,'primary',6)]
                subset=([r for r in items if r['used'] and r['reason']!='inconsistent observations'] if forced
                        else [r for r in items if r['answer']])
                candidates[label]=(p,m,sorted(subset,key=lambda r:(-r['score'],tie(r['id']))))
            common=min(len(q[2]) for q in candidates.values())
            check(common==result['max_k'],'rank ceiling mismatch')
            expected=sorted({min(common,k) for k in [4,8,12,math.ceil(len(rows)*.6/len(ARMS))]}) if common else []
            check([next(iter(level.values()))['k'] for level in result['levels']]==expected,'incomplete matched levels')
            for level in result['levels']:
                check(set(level)==set(labels),'incomplete methods')
                for label,value in level.items():
                    p,m,order=candidates[label]
                    k=value['k']
                    selected=order[:k]
                    group=profile['groups']['/'.join([cohort,p,m])]
                    records=[group['cases'][r['id']] for r in selected]
                    ranks=sorted(rec['ordinal'] for rec in records)
                    q=ranks[math.ceil(.9*k)-1]
                    lower=sum(x<q for x in ranks)/k
                    upper=sum(x<=q for x in ranks)/k
                    fraction=(.9-lower)/(upper-lower)
                    areas=[]
                    for rec in records:
                        before,after=rec['cells'][q]
                        check(0<=before<=after<=160**2,'invalid size of boundary set')
                        areas.append((before*(1-fraction)+after*fraction)/64)
                    from statistics import mean
                    check(value['mean_area_km2']==round(mean(areas),5),'matched area disagrees')
                    check(value['boundary_mass']==round(group['levels'][q],10),'HPD mass mismatch')
                    check(value['boundary_fraction']==round(fraction,6),'boundary randomization')
                    check(value['bracket']==[round(lower,5),round(upper,5)] and value['coverage']==.9,'coverage crossing')
                    check(value['median_wait_min']==mid(r['wait_s']/60 for r in selected),'matched wait')
                    check(value['median_cpu_ms']==mid(r['cpu_ms'] for r in selected),'matched compute')
                    check(value['raw_coverage']==round(sum(r['covered'] for r in selected)/k,5),'unadjusted coverage')
                    check(value['within_1km']==sum(r['error_m']<=1000 for r in selected),'matched hits')
                    check(value['median_m']==mid(r['error_m'] for r in selected),'matched median')
                    check(value['p90_m']==round(sorted(r['error_m'] for r in selected)[math.ceil(.9*k)-1],4),'matched P90')
                    check(value['forced_by_reason']==dict(Counter(r['reason'] for r in selected if not r['answer'])),'hidden override')
                    checks+=1
    return checks


def verify_replay():
    manifest=read('replay.json')
    rows=read('trials.json')
    for key,h in manifest['design']['source'].items():
        check(hashlib.sha256((ROOT/'sky/study'/key).read_bytes()).hexdigest()==h,'simulation code differs from the plan')
    check(hashlib.sha256((ROOT/'docs/archive-design.md').read_bytes()).hexdigest()==manifest['design']['design'],'archive design digest differs')
    profiles=read('profiles.json')
    matched=0
    for name,prefix,count in [('dev','D',12),('virtual','V',20),('schedule','A',25)]:
        group=[r for r in rows if r['cohort']==name]
        check_trials(group,{f'{prefix}{i+1:02d}' for i in range(count)})
        check_reports(group,manifest['cohorts'][name])
        matched+=verify_coverage(group,manifest['cohorts'][name],profiles)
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
    return len(rows),matched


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


def verify_figures():
    fits=read('refit.json')
    report=read('figure-tracks.json')
    check(report['design']==hashlib.sha256((ROOT/'docs/figure-design.md').read_bytes()).hexdigest(),'figure design changed')
    check(report['digests']['frequency_vs_time_40_cases.pdf']==fits['digest'],'figure provenance')
    test=report['comparison']
    ids=[f'Z{i+1:02d}' for i in range(40)]
    check([x['id'] for x in fits['cases']]==ids==[x['id'] for x in test['cases']],'missing published profile')
    check(sum(x['points'] for x in fits['cases'])==fits['points']==14349,'figure point inventory')
    check(sum(x['held_points'] for x in fits['cases'])==fits['held_points'],'missing holdout markers')
    check(mid(x['constant_hz'] for x in fits['cases'])==fits['constant_median_hz'],'constant-tone reference')
    for rule in ('propagation','instant'):
        model=fits[rule]
        items=[x[rule] for x in fits['cases']]
        for key,stat in model.items():
            if isinstance(stat,dict):
                xs=sorted(item[key] for item in items if key in item)
                check(len(xs)==stat['n'] and mid(xs)==stat['median'],'refit denominator or median')
                check(stat['maximum']==(max(xs) if xs else None),'refit maximum')
                if xs:check(round(xs[math.ceil(.9*len(xs))-1],4)==stat['p90'],'refit P90')
            else:
                flag={'bounded':'on_bound','holdout_bounded':'holdout_bound'}.get(key,key)
                check(sum(bool(x.get(flag)) for x in items)==stat,'refit status')
    pairs=[x for x in fits['cases'] if all(x[k]['holdout_fit'] for k in ('propagation','instant'))]
    check(len(pairs)==fits['n_paired'],'unpaired holdout')
    check(sum(x['propagation']['holdout_rms_hz']<x['instant']['holdout_rms_hz'] for x in pairs)==fits['lower_rms_propagation'],'held-out comparison')
    check(sum(x['propagation']['holdout_rms_hz']<x['constant_hz'] for x in pairs)==fits['lower_than_constant'],'held-out null')
    for name in ('supported','answer','correct','paired_match','wrong_time_supported','wrong_time_answer',
                 'swapped_answer','missing_answer','strict_answer','strict_hit','strict_omit','jitter_match'):
        check(sum(x[name] for x in test['cases'])==test[name]==sum(day[name] for day in test['by_day'].values()),'shape tally '+name)
    check(sum(x['n'] for x in test['by_day'].values())==40,'missing profile days')
    knots=report['validation']['original_comparison']
    check(knots['paired_files']==12 and knots['interior_knots']==105,'reference alignment support')
    check(knots['max_time_s']<.25 and knots['max_horizontal_range_m']<50 and knots['max_height_m']<1,'reference agreement')
    pts=fits['extraction']
    check(pts['points']==3763 and pts['curves']==12 and max(pts['max_hz'],pts['max_s'])<.001,'marker agreement')
    return dict(figure_curves=len(ids),measured_points=fits['points'],shape_hits=test['correct'],
                answers_without_profile=test['missing_answer'])


def verify_event():
    data=read('event.json')
    expected=hashlib.sha256((ROOT/'docs/event-design.md').read_bytes()).hexdigest()
    check(data['design']==expected,'event design changed')
    check((data['n'],data['draws'],data['seed'],data['group_size'],data['sigma_time'])==
          (40,512,387126,5,1.95),'unexpected event design')
    methods={'clock','event','endpoint','speed','slant','curve','swap'}
    blocks={f'B{i+1}' for i in range(6)}
    check(set(data['cohorts'])=={'0','30'},'missing clock comparison')
    for cohort in data['cohorts'].values():
        rows=cohort['rows']
        check([r['id'] for r in rows]==[f'Z{i+1:02d}' for i in range(40)],'missing event profiles')
        check({r['block'] for r in rows}==set(cohort['days'])==blocks,'event day inventory')
        for row in rows:
            entries=row['methods']
            check(set(entries)==methods,'method inventory')
            baseline=entries['event']['correct']
            for name,item in entries.items():
                n=item['queries']
                hit=item['correct']
                check(n==512 and 0<=hit<=n and 1<=item['mean_rank']<=5 and
                      .2<=item['reciprocal_rank']<=1,'invalid event outcome')
                check(0<=item['rescued']<=min(hit,n-baseline) and
                      0<=item['harmed']<=min(baseline,n-hit) and
                      hit-baseline==item['rescued']-item['harmed'],'event disagreement count')
                if name=='event':check(item['rescued']==item['harmed']==0,'event comparator')
        def reconcile(items,record):
            check(set(record)==methods,'aggregate method inventory')
            for key,reported in record.items():
                values=[r['methods'][key] for r in items]
                for k in ('correct','queries','rescued','harmed'):
                    check(sum(r[k] for r in values)==reported[k],'event count mismatch '+k)
                for k in ('mean_rank','reciprocal_rank'):
                    check(abs(sum(r[k] for r in values)/len(values)-reported[k])<=1.01e-6,'average rank')
        reconcile(rows,cohort['methods'])
        for block,by_day in cohort['days'].items():
            reconcile([r for r in rows if r['block']==block],by_day)
        for name,total in cohort['methods'].items():
            def gain(g):return 100*(g['rescued']-g['harmed'])/g['queries']
            effects=[gain(block[name]) for block in cohort['days'].values()]
            check(total['rate']==round(total['correct']/total['queries'],6) and
                  total['gain_pp']==round(gain(total),4),'event rate or gain')
            check(total['day_gain_range_pp']==[round(min(effects),4),round(max(effects),4)]
                  and total['positive_days']==sum(e>0 for e in effects)
                  and total['mean_day_gain_pp']==round(sum(effects)/len(effects),4),'event day effects')
    precise,uncertain=(data['cohorts'][k] for k in ['0','30'])
    for x,y in zip(precise['rows'],uncertain['rows'],strict=True):
        check(x['block']==y['block'] and x['methods']['clock']['correct']==y['methods']['clock']['correct'],
              'inconsistent pairing across clock conditions')
    return dict(event_profiles=data['n'],partitions=data['draws'],day_blocks=len(blocks))


def verify_waveforms():
    report=read('waveforms.json')
    for key,filename in [('design','waveform-design.md'),('pins','waveform-sources.json')]:
        check(report[key]==hashlib.sha256((ROOT/'docs'/filename).read_bytes()).hexdigest(),'waveform input '+key)
    audit=report['input_audit']
    check(audit['version1_archives']==4 and audit['version2_pcm_checked']==0,'archive editions')
    check(audit['track_hashes']==audit['in_bounds']==audit['distinct_pcm']==report['n']==40,
          'unpaired signal')
    check(audit['points']==14349 and max(audit['max_marker_hz'],audit['max_marker_s'])<.001,'marker check')
    shape=report['shape']
    raw=report['raw']
    ids=[f'Z{i+1:02d}' for i in range(40)]
    days={f'B{i+1}' for i in range(6)}
    check([x['id'] for x in raw['rows']]==ids==[x['id'] for x in shape['cases']],'waveform ledger')
    check(set(raw['days'])==days=={x['block'] for x in raw['rows']},'waveform day labels')
    check(set(shape['by_day'])==days,'original track day labels')
    check(raw['seed']==387126 and raw['draws']==512 and raw['clock_seed']==14090261,'waveform seed')
    def check_signals(rows,r):
        check(len(rows)==r['n'],'number of waveforms')
        for name in ('candidate','reversed','phase','short_candidate','excluded_ratios'):
            check(sum(row[name] for row in rows)==r[name],'signal count '+name)
        check(all(bool(x['ape_pct'])==x['candidate'] for x in rows),'detector error support')
        for i,key in enumerate(['speed_pct','range_pct']):
            xs=sorted(x['ape_pct'][i] for x in rows if x['candidate'])
            check(r[key]['n']==len(xs) and r[key]['median']==mid(xs) and
                  r[key]['p90']==(round(xs[math.ceil(.9*len(xs))-1],4) if xs else None),'acoustic parameter errors')
        pair=[x for x in rows if all(x[k] is not None for k in ('forward','reverse_path','constant'))]
        check(r['nominal_pairs']==len(pair),'spectral support')
        for name in ('forward','reverse_path','constant'):
            check(mid(x[name] for x in pair)==r[name],'waveform spectral score')
        for label,key in [('beats_reversed','reverse_path'),('beats_constant','constant')]:
            check(r[label]==sum(x['forward']>x[key] for x in pair),'spectral controls')
    def check_shapes(rows,r):
        check(r['n']==len(rows),'shape denominator')
        for k in ('supported','answer','correct','paired_match','wrong_time_supported','wrong_time_answer',
                 'swapped_answer','missing_answer','strict_answer','strict_hit','strict_omit','jitter_match'):
            check(sum(x[k] for x in rows)==r[k],'original shape '+k)
    check_signals(raw['rows'],raw['signals'])
    check_shapes(shape['cases'],shape)
    for day in days:
        keep=lambda i:raw['rows'][i]['block']==day
        check_signals([r for i,r in enumerate(raw['rows']) if keep(i)],raw['days'][day])
        check_shapes([r for i,r in enumerate(shape['cases']) if keep(i)],shape['by_day'][day])
    def rate(n,d):return round(n/d,6) if d else None
    methods={'clock','support','peak','event','features','spectrum'}
    def reconcile(rows,r):
        check(len(rows)==r['n'] and r['queries']==512*len(rows),'wrong raw denominator')
        for key in ('queries','answers','correct','omitted','swapped','late','late_supported','event_hits','feature_hits',
                    'harmed','rescued','detected'):
            check(sum(x[key] for x in rows)==r[key],'bad direct control total '+key)
        check(set(r['hits'])==set(r['rates'])==methods,'raw arm set')
        for key in methods:
            hits=sum(x['hits'][key] for x in rows)
            check(r['hits'][key]==hits and r['rates'][key]==rate(hits,r['queries']),'raw hit rate '+key)
        check(r['precision']==rate(r['correct'],r['answers']),'raw conditional precision')
        check(r['detector_time']==rate(r['event_hits'],r['detected']) and
              r['detector_features']==rate(r['feature_hits'],r['detected']),'paired detection comparison')
        check(r['gain_pp']==round(100*(r['rescued']-r['harmed'])/r['queries'],4),'raw gain')
    check(set(raw['cohorts'])=={'0','30'},'waveform clocks')
    event=read('event.json')['cohorts']
    for clock,branch in raw['cohorts'].items():
        rows=branch['rows']
        check(set(branch['days'])==days,'missing clock day')
        for r,signal,ref in zip(rows,raw['rows'],event[clock]['rows'],strict=True):
            check(r['id']==signal['id']==ref['id'] and r['block']==signal['block']==ref['block'],'unpaired recording')
            check(r['queries']==512 and r['detected']==512*signal['short_candidate'],'detection denominator')
            check(0<=r['late']<=r['late_supported']<=512 and 0<=r['correct']<=r['answers']<=512 and
                  all(0<=r[k]<=512 for k in ('omitted','swapped','harmed','rescued')),'false answer bounds')
            h=r['hits']
            check(set(h)==methods and all(0<=v<=512 for v in h.values()),'per-waveform first choice')
            check(h['clock']==ref['methods']['clock']['correct'],'shared random ties')
            check(h['spectrum']-h['peak']==r['rescued']-r['harmed'] and
                  r['rescued']<=min(512-h['peak'],h['spectrum']) and r['harmed']<=min(512-h['spectrum'],h['peak']),
                  'paired raw disagreements')
            for name,key in [('event','event_hits'),('features','feature_hits')]:
                check(r[key]==(h[name] if r['detected'] else 0),'detector tally')
                if not r['detected']:check(h[name]==h['clock'],'failed detection received information')
        reconcile(rows,branch['summary'])
        for day in days:
            reconcile([x for x in rows if x['block']==day],branch['days'][day])
        gains=[x['gain_pp'] for x in branch['days'].values()]
        check(branch['gain_range_pp']==[min(gains),max(gains)] and branch['positive_days']==sum(v>0 for v in gains),
              'raw day sensitivity')
    return dict(whole_recordings=report['n'],raw_shape_hits=shape['correct'],
                spectral_queries_per_clock=raw['cohorts']['30']['summary']['queries'])


def verify_traffic():
    data=read('traffic.json')
    stats=data['aggregate']
    disk=data['disk']
    check(data['source_complete'] and stats['members']==64426 and len(data['parts_sha256'])==2,'not the full release')
    check(stats['positions']==sum(stats['by_source'].values())==disk['positions'],'retained positions')
    check(stats['flights']==disk['flights'] and data['histograms']==288,'indexed time bins')
    check(data['query_indexes']=={'lookup':['by_call','by_hex','by_model','by_reg'],'time':['by_time'],'track':['by_flight']},'index query plan')
    check(disk['regional_tracks_verified']==4==sum(q['validated'] for q in data['regions']),'regional playback checks')
    check(len(disk['window_ms'])==len(disk['repeat_ms'])==len(disk['repeat_bytes'])==4,'repeated seek record')
    check(all(0<=b<disk['archive_bytes'] for b in disk['repeat_bytes']),'repeat seek byte count')
    check(disk['corrupt_rejected'] and disk['opened_bytes']<disk['archive_bytes'],'browser range check')
    live=data.get('capture_check')
    if live:
        check(sum(x['eligible'] for x in live['snapshots'])>=live['combined_points'],'normalized snapshot count')
        check(all(x['fresh']==(-5<=x['age_s']<=60) and 0<=x['eligible']<=x['reported'] for x in live['snapshots']),'snapshot freshness')
    check(all(q['points']==1+q['interpolated_midpoints']+q['rejected_midpoints'] for q in data['regions']),'continuity tally')
    return dict(archive_files=stats['members'],retained_reports=stats['positions'],verified_regions=4)


def verify_background(name):
    obj=read(name+'.json')
    rows=read(name+'-trials.json')
    check(not obj['pilot'] and obj['real_traffic'] and obj['simulated_acoustics'],'wrong background source')
    check_trials(rows,{f'G{i:02d}' for i in range(1,33)})
    check_reports(rows,obj)
    with (RESULTS/(name+'-ledger.csv')).open(encoding='utf8',newline='') as fp:ledger=list(csv.DictReader(fp))
    chosen={row['id']:row for row in rows if arm(row)==PRIMARY}
    check(Counter(case['id'] for case in ledger)==Counter(chosen.keys()),'independent ledger denominator')
    for item in ledger:
        rec=chosen[item['id']]
        for key,value in item.items():
            expected=rec[key] if key!='error_m' or rec['answer'] else None
            check(value==('' if expected is None else str(expected)),'independent ledger field '+key)
    if name=='background':
        diagnostic=read('failure.json')
        original,=[r for r in rows if r['id']==diagnostic['id'] and arm(r)==('all','curve','primary',6)]
        check(diagnostic['virtual'] and diagnostic['post_hoc'] and original['false_confident'],'post-score example')
        check(len(diagnostic['residuals'])==original['used'] and diagnostic['rejected']==original['discards']
              and diagnostic['inspections']==original['inspections'],'post-score inspection set')
        check(all(original[k]==v for k,v in diagnostic['arms']['observed'].items()),'post-score changes baseline')
    return len(rows),verify_coverage(rows,obj,read(name+'-profiles.json'))


def window_summary(rows, cohort):
    extra=cohort=='transfer'
    n=8 if extra else 16
    prefix='T' if extra else 'V'
    flags={'generated','proposed','answered','retained','top','spatial','temporal','joint','swap','wrong'}
    fields=flags|{'fragments','id','outcome','area','timeWidth','missing'}
    check([r['id'] for r in rows]==[f'{prefix}{i:02d}' for i in range(1,n+1)],'virtual check denominator')
    for r in rows:
        check(set(r)==fields and all(type(r[k]) is bool for k in flags),'virtual check row')
        check(type(r['fragments']) is int and 0<=r['fragments']<=120,'virtual fragments')
        check(r['outcome'] in ('answer','pitch','no paths','sweep','fit','coverage') and
              r['answered']==(r['outcome']=='answer') and r['proposed']==(r['outcome']!='pitch'),
              'match outcome')
        check(r['top']<=r['retained']<=r['answered']<=r['proposed'],'candidate status')
        if r['generated']:
            check((r['fragments']>0 or cohort=='automatic') and type(r['missing']) is bool and
                  r['answered']==(r['retained'] or r['missing']),'target omission')
            if r['answered'] and not r['missing']:
                check(r['top'],'only generating track survived')
        else:
            check(r['missing'] is None and not r['retained'],'source-free case')
        if not r['proposed']:
            check(not (r['wrong'] or r['swap']),'unproposed sound cannot answer a control')
        if r['answered']:
            check(r['fragments']>0 and type(r['area']) in (float,int) and 0<r['area']<=400 and
                  type(r['timeWidth']) is int and 0<=r['timeWidth']<=60,'answer size or duration')
        else:
            check(r['area'] is None and r['timeWidth'] is None and
                  not any(r[k] for k in ('spatial','temporal','joint')),'abstention state')
    return {'windows':len(rows),
            **{k:sum(r[k] is True for r in rows) for k in sorted(flags|{'missing'})},
            'paired_coverage':sum(r['retained'] and r['spatial'] and r['temporal'] and r['joint'] for r in rows)}


def control_summary(rows,audit):
    """Count actual trajectory searches separately from whole sessions."""
    tests=('primary','missing','wrong','swap')
    gate={'pitch':'signal','sweep':'sweep','no paths':'empty',
          'fit':'compared','coverage':'compared','answer':'compared'}
    stages={'compared','signal','empty','sweep','inapplicable'}
    for row,rec in zip(rows,audit,strict=True):
        check(set(rec)=={'id',*tests} and rec['id']==row['id'],'control record ID')
        check(rec['primary']==gate[row['outcome']],'primary comparison stage')
        for k in tests:
            status=rec[k]
            check(status in stages,'unknown control stage')
            if k=='missing' and not row['generated']:
                check(status=='inapplicable' and row[k] is None,'omission eligibility')
                continue
            check(status!='inapplicable' and (status=='signal')==(not row['proposed']),
                  'unavailable signal counted as a comparison')
            answer=row['answered' if k=='primary' else k]
            check(status=='compared' or not answer,'answer without a grid search')
    return {k:dict(sorted(Counter(r[k] for r in audit).items())) for k in tests}


def verify_matcher(require_day):
    # Public signal-only decisions and the corresponding detector sources.
    import runpy
    verify=runpy.run_path(str(ROOT/'tools/recording_check.py'))['verify']
    signals=verify()['all']['scan_2']
    facts={'scanned_recordings':signals['n'],'agreed_shape':signals['shape'],
           'agreed_pitch':signals['absolute'],'reversed_proposals':signals['reverse'],
           'phase_proposals':signals['phase']}
    if not require_day and not (RESULTS/'traffic-check.json').exists():
        return facts
    source=read('traffic.json')['archive_release']
    def load(file,keys):
        data=read(file+'.json')
        check(data.pop('source')==source and set(data)==set(keys),'virtual report or archive')
        return data
    data=load('traffic-check',['fixed','centred'])
    data.update(load('scan-check',['automatic']))
    preview=load('traffic-preview',data.keys())
    audit=load('traffic-audit',[*data,'transfer'])
    for name,rows in data.items():
        before=preview[name]
        facts['preview_'+name]=window_summary(before,name)
        facts['sound_match_'+name]=window_summary(rows,name)
        facts['controls_'+name]=control_summary(rows,audit[name])
        control_summary(before,audit[name])
        for a,b in zip(before,rows,strict=True):
            check(all(a[k]==b[k] for k in ('id','generated','proposed','fragments')),
                  'changed input or window selection')
            # The added cubic limit can only exclude model states. The
            # normalized support set and top-ranked track can still change.
            check(all(not b[k] or a[k] for k in ('retained','answered','missing','swap','wrong','joint')),
                  'additional cutoff created a new fit')
    check(sum(r['generated'] for r in data['fixed'])==10,'virtual source count')
    for a,b,c in zip(data['fixed'],data['centred'],data['automatic'],strict=True):
        check(a['generated']==b['generated']==c['generated'],'virtual recut eligibility')
    transfer=load('transfer-check',['transfer'])
    facts['sound_match_transfer']=window_summary(transfer['transfer'],'transfer')
    facts['controls_transfer']=control_summary(transfer['transfer'],audit['transfer'])
    return facts


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--require-day',action='store_true',help='Fail if either full-day scenario is absent.')
    cli.add_argument('--show',choices=['dev','virtual','schedule','background','background-long'],
                     help='Print the decision summary for one simulated cohort after validation.')
    args=cli.parse_args()
    facts=verify_inputs()
    facts.update(verify_figures())
    facts.update(verify_event())
    facts.update(verify_waveforms())
    facts.update(verify_matcher(args.require_day))
    if args.require_day or (RESULTS/'prediction.json').exists():
        if __package__:
            from .check_prediction import verify as prediction
        else:
            from check_prediction import verify as prediction
        facts['prediction']=prediction()
    if args.require_day or (RESULTS/'simulated.json').exists():
        if __package__:
            from .check_scenes import verify as scenes
        else:
            from check_scenes import verify as scenes
        facts['simulated_pairs']=scenes()
    if args.require_day or (RESULTS/'pairing.json').exists():
        if __package__:
            from .check_pairs import verify as pairs
        else:
            from check_pairs import verify as pairs
        facts['place_time']=pairs()
    if args.require_day or (RESULTS/'allowance.json').exists():
        if __package__:
            from .check_allowance import verify as verify_allowance
            from .check_evidence import learning,limits
        else:
            from check_allowance import verify as verify_allowance
            from check_evidence import learning,limits
        display=read('study.json')
        for key,fn in [('allowance',verify_allowance),('learning',learning),('limits',limits)]:
            block=fn()
            check(block==display[key],'study display changed for '+key)
            facts[key]=block['total']
    if args.require_day or (RESULTS/'spectrum.json').exists():
        if __package__:
            from .check_spectrum import verify as spectrum
        else:
            from check_spectrum import verify as spectrum
        summary=spectrum()
        check(summary==read('study.json')['spectrum'],'different spectrum check in study display')
        facts['spectrum']=summary['total']
    if args.require_day or (RESULTS/'continuous.json').exists():
        if __package__:
            from .check_continuous import verify as continuous
        else:
            from check_continuous import verify as continuous
        summary=continuous()
        check(summary==read('study.json')['continuous'],'different continuous bounds in study display')
        facts['continuous']=summary['total']['both']
    if args.require_day or (RESULTS/'enclosure.json').exists():
        if __package__:
            from .check_enclosure import verify as enclosure
        else:
            from check_enclosure import verify as enclosure
        summary=enclosure()
        check(summary==read('study.json')['enclosure'],'different spatial check in study display')
        facts['enclosure']=summary['total']['both']
    if args.require_day or (RESULTS/'choice.json').exists():
        if __package__:
            from .check_choice import verify as choice
        else:
            from check_choice import verify as choice
        summary=choice()
        check(summary==read('study.json')['choice'],'different selection results in study display')
        facts['selection_variants']=summary['n']
        facts['selection_ceilings']={k:v['bound'] for k,v in summary['total']['6'].items()}
    if args.require_day or (RESULTS/'radius.json').exists():
        if __package__:
            from .check_radius import verify as radius
        else:
            from check_radius import verify as radius
        summary=radius()
        check(summary==read('study.json')['radius'],'different finite radius results in study display')
        facts['finite_radii']=summary['total']
    if args.require_day or (RESULTS/'projection.json').exists():
        if __package__:
            from .check_projection import verify as projection
        else:
            from check_projection import verify as projection
        summary=projection()
        check(summary==read('study.json')['projection'],'different proof counts in study display')
        facts['projection']={k:summary[k] for k in ('total','was_open','methods')}
        if __package__:
            from .check_covers import verify as covers
        else:
            from check_covers import verify as covers
        rows=covers()
        check(rows==read('study.json')['covers'],'different simulated cover errors in study display')
        facts['virtual_covers']=len(rows)
    if args.require_day or (RESULTS/'tournament.json').exists():
        if __package__:
            from .check_tournament import verify as tournament
            from .check_refinement import verify as refinement
            from .check_turning import verify as turning
            from .check_unheard import verify as unheard
            from .check_specificity import verify as specificity
            from .check_reach import verify as reach
            from .check_reference import verify as reference
            from .check_tolerance import verify as tolerance
            from .check_time_options import exhibit as time_exhibit
            from .check_roster import verify as roster
            from .check_lineup import certificates
            from .check_performance import verify as performance, display as timing_table
        else:
            from check_tournament import verify as tournament
            from check_refinement import verify as refinement
            from check_turning import verify as turning
            from check_unheard import verify as unheard
            from check_specificity import verify as specificity
            from check_reach import verify as reach
            from check_reference import verify as reference
            from check_tolerance import verify as tolerance
            from check_time_options import exhibit as time_exhibit
            from check_roster import verify as roster
            from check_lineup import certificates
            from check_performance import verify as performance, display as timing_table
        display=read('study.json')
        t=tournament()
        check(display['tournament']==t,'different exhaustive counts in study display')
        facts['all_offsets']=t['sizes']['5']
        timings=performance()
        check(display['performance']==timing_table(timings),'different timing results in study display')
        facts['lookup_runs']=[len(t['frames']) for t in timings]
        adjusted=refinement()
        check(display['refinement']==adjusted,'different refinement outcomes in the study')
        facts['refinement']={k:q['answered'] for k,q in adjusted.items()}
        turns=turning()
        check(display['turning']==turns,'different turning experiment in study')
        facts['turning']=turns['answered']
        predictions=unheard()
        check(display['unheard']==predictions,'different held-pass forecast scores')
        comparison=specificity()
        certificates(comparison)
        facts['three_pass_simulations']=len(reach()['rows'])
        facts['new_channel_simulations']=len(reference()['rows'])
        joint_test=tolerance()
        facts['combined_clock_checks']=joint_test['scheduled']
        facts['joint_time_cases']=len(time_exhibit()['rows'])
        facts['clock_and_omission_half']=joint_test['arms']['three']['both'][3]
        facts['limited_assignments_with_one_flight_removed']=roster()['main']['pitch']['removed'][0]
        check(display['specificity']==comparison,'different crossed sound scores')
        facts['unheard']={k:q['intact']['observed']['graded'] for k,q in predictions.items()}
        facts['exchanges']={k:q['pairs'] for k,q in comparison.items()}
    if args.require_day or (RESULTS/'allocation.json').exists():
        if __package__:
            from .check_allocation import verify as allocation
        else:
            from check_allocation import verify as allocation
        summary=allocation()
        check(summary==read('study.json')['allocation'],'different allocation results in study display')
        facts['crossed']=summary['total']
    if args.require_day or (RESULTS/'traffic.json').exists():facts.update(verify_traffic())
    facts['constructed_variants'],facts['matched_cells']=verify_replay()
    for name in ('background','background-long'):
        if args.require_day or (RESULTS/(name+'.json')).exists():
            number,matched=verify_background(name)
            facts[name+'_variants']=number
            facts['matched_cells']+=matched
    facts['field_trials']=0
    print(json.dumps(facts,indent=2))
    print('PASS. Verified public counts and ranked decision summaries. See the reproduction guide for raw input checks.')
    if args.show:
        if args.show.startswith('background'):
            if not (RESULTS/(args.show+'.json')).is_file():cli.error('A full-day background run has not been installed.')
            dataset=read(args.show+'.json')
        else:dataset=read('replay.json')['cohorts'][args.show]
        print('Virtual sessions only. Errors and coverage are conditional on acceptance.')
        print('Rule          Answers   Empty   Median m    P90 m   Excluded    Wait min')
        for key in POLICIES:
            q=dataset['policy'][key]
            print(f"{key:12s}  {q['answers']:2d}/{q['n']:<4d} {q['empty']:6d}   {str(q['median_m']):>9s} {str(q['p90_m']):>9s} {q['false_confident']:8d} {q['median_wait_min']:11.1f}")


if __name__=='__main__':
    main()
