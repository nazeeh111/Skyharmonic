"""Recount all fixed-reference pitch budgets using the standard library."""
from hashlib import sha256
import json
from pathlib import Path
from statistics import median

ROOT=Path(__file__).resolve().parents[1]
RESULTS=ROOT/'results'
COMMITMENT='0078f59bb666317cf7bf6b1861dc467e588f15e3df8b0d74255770b0b3de713c'
FILES={'docs/allowance-design.md','docs/waveform-sources.json','results/prediction.json',
       'sky/study/allowance.py','sky/study/audio.py','sky/study/event.py','sky/study/passages.py',
       'sky/study/listening.py','tools/allowance-trace.cjs','tools/engine.cjs','web/inference.js'}
LEVELS=('2500','5000','10000','20000','50000','learned')
RANKS=('main','rms','reverse','late')
CONTROLS=('omitted','swapped','reverse','late')
TALLY=('answer','correct','edge','empty','wide','unseen_midpoint',*CONTROLS)
REPEATS=512


def check(ok,msg):
    if not ok:raise ValueError('Pitch allowance check failed. '+msg)


def count(value,high,low=0):
    check(type(value) is int and low<=value<=high,'Count out of range.')


def cutoff(rows,day):
    train=sorted(r['nominal'] for r in rows if r['block']!=day and
                 r['screen'] and r['nominal'] is not None)
    return train[-1-len(train)//10] if train else None


def checked_rows(rows,previous):
    check(len(rows)==len(previous)==40,'Incomplete recording set.')
    check(len({r['block'] for r in rows})==6,'Day grouping changed.')
    cuts={r['block']:cutoff(rows,r['block']) for r in rows}
    for i,(r,ref) in enumerate(zip(rows,previous,strict=True),1):
        check(set(r)=={'id','block','screen','frames','nominal','trimmed','shared','constructed',
                       'coverage','rank','tested','fits'},'Unexpected recording fields.')
        check(r['id']==ref['id']==f'Z{i:02d}' and r['block']==ref['block'] and
              r['screen'] is ref['ordered']['qualified'],'Order, grouping or screen changed.')
        count(r['frames'],94)
        lo,base,shared=r['trimmed'],r['nominal'],r['shared']
        if base is None:
            check(lo is shared is None,'Missing base with purported observations.')
        else:
            count(base,10**6)
            count(lo,base)
            if shared is not None:count(shared,10**6,base)
            check(r['frames']>=24,'Insufficient observations.')
        z=r['constructed']
        if z is not None:
            check(set(z)=={'8','16','24','alternatives'},'Unknown motion fields.')
            count(z['alternatives'],56,1)
            count(z['24'],10**6)
            count(z['16'],z['24'])
            count(z['8'],z['16'])
        c=r['coverage']
        check(set(c)=={'timed','usable','paths','first','multiple','multiple_first'},'Coverage fields.')
        count(c['timed'],40*61)
        count(c['usable'],c['timed'])
        count(c['paths'],min(40,c['usable']))
        check(c['usable']<=61*c['paths'],'Excess path support.')
        count(c['multiple'],REPEATS)
        check(set(r['rank'])==set(RANKS) and set(r['tested'])=={'main',*CONTROLS},'Missing method.')
        for v in r['tested'].values():count(v,REPEATS)
        check(r['tested']['omitted']<=r['tested']['main'],'Removal created support.')
        for name,m in {'support':c,**r['rank']}.items():
            count(m['first'],REPEATS)
            count(m['multiple_first'],min(m['first'],c['multiple']))
            check(m['first']-m['multiple_first']<=REPEATS-c['multiple'],'Winner totals.')
            if name=='support':continue
            check(set(m)=={'first','seconds','multiple_first'},'Conditional clock fields.')
            if m['seconds'] is not None:count(m['seconds'],60)
        a,b=(r['rank'][key]['seconds'] for key in ('main','rms'))
        check((a is None)==(b is None),'Inconsistent support.')
        if a is None:
            check(base is None and not c['multiple'] and
                  r['rank']['main']['first']<=REPEATS-r['tested']['main'],'Unsupported winner.')
        else:
            check(r['tested']['main']==REPEATS and r['tested']['omitted']==c['multiple'],
                  'Support overlap.')
        check(set(r['fits'])==set(LEVELS),'Missing test setting.')
        prev_empty,prev_wide=REPEATS,0
        for level in LEVELS:
            s=r['fits'][level]
            check(set(s)=={'budget','included',*TALLY},'Unexpected answer fields.')
            limit=cuts[r['block']] if level=='learned' else int(level)
            check(s['budget']==limit and s['included'] is
                  (base is not None and limit is not None and base<=limit),'Held-out budget or inclusion.')
            for k in TALLY:count(s[k],REPEATS)
            check(s['correct']<=s['answer']<=r['tested']['main'] and
                  max(s['edge'],s['unseen_midpoint'])<=s['answer'],'Unsupported answer.')
            if s['included']:
                check(not s['empty'] and s['correct']==s['answer'],'Compatible pair excluded.')
            classified=s['answer']+s['wide']+s['empty']
            check(classified<=REPEATS and (not r['screen'] or classified==REPEATS),'Decision partition.')
            for key in CONTROLS:
                check(s[key]<=r['tested'][key],'Control without support.')
            if not r['screen'] or limit is None:
                check(not any(s[k] for k in ('answer',*CONTROLS)),'Screen bypass.')
            if level!='learned':
                check(s['empty']<=prev_empty and s['wide']>=prev_wide,'Non-nested decisions.')
                prev_empty,prev_wide=s['empty'],s['wide']


def summarize(rows):
    """Counts always include every recording, even when its path was unavailable."""
    n=len(rows)
    def eligible(r):return r['screen'] and r['nominal'] is not None
    def cols(r):
        return dict(nominal=r['nominal'],trimmed=r['trimmed'],shared=r['shared'],
                    **{k:r['constructed'][k] if r['constructed'] else None for k in ('8','16','24')})
    values=[cols(r) for r in rows]
    present={key:[v[key] for v in values if v[key] is not None] for key in values[0]}
    scores={}
    for name in ('support',*RANKS):
        tests=[r['coverage'] if name=='support' else r['rank'][name] for r in rows]
        scores[name]=dict(first=sum(s['first'] for s in tests),
                          multiple_first=sum(s['multiple_first'] for s in tests))
        if name!='support':
            close=[s for s in tests if s['seconds'] is not None and s['seconds']<=2]
            scores[name].update(within=len(close),joint=sum(s['first'] for s in close),
                                supported=sum(s['seconds'] is not None for s in tests))
    settings={}
    for level in LEVELS:
        s=[r['fits'][level] for r in rows]
        counts={k:sum(item[k] for item in s) for k in TALLY}
        if level!='learned':
            counts.update({k:sum(b<=int(level) for b in v) for k,v in present.items()})
        counts.update(included=sum(item['included'] for item in s),
                      screened_included=sum(r['screen'] and r['fits'][level]['included'] for r in rows),
                      answered_files=sum(item['answer']>0 for item in s),
                      wrong_files=sum(item['answer']>item['correct'] for item in s),
                      swap_files=sum(item['swapped']>0 for item in s),
                      removal_files=sum(item['omitted']>0 for item in s),
                      wrong=counts['answer']-counts['correct'],
                      screened_out=n*REPEATS-counts['answer']-counts['wide']-counts['empty'])
        settings[level]=counts
    return dict(n=n,queries=n*REPEATS,screen=sum(r['screen'] for r in rows),
                eligible=sum(eligible(r) for r in rows),
                usable=sum(r['coverage']['usable'] for r in rows),
                timed=sum(r['coverage']['timed'] for r in rows),
                multiple=sum(r['coverage']['multiple'] for r in rows),
                available={k:len(v) for k,v in present.items()},
                medians={k:median(v) if v else None for k,v in present.items()},
                budgets=sorted({r['fits']['learned']['budget'] for r in rows if
                                r['fits']['learned']['budget'] is not None}),
                scores=scores,settings=settings,
                tested={k:sum(r['tested'][k] for r in rows) for k in ('main',*CONTROLS)})


def verify(path=None):
    raw=(path or RESULTS/'allowance.json').read_bytes()
    check(sha256(raw).hexdigest()==COMMITMENT,'The scored ledger changed.')
    data=json.loads(raw)
    check(set(data)=={'files','rows','draws'} and data['draws']==REPEATS and
          set(data['files'])==FILES,'Unknown sources.')
    for name,h in data['files'].items():
        check(sha256((ROOT/name).read_bytes()).hexdigest()==h,'Input changed. '+name)
    rows=data['rows']
    previous=json.loads((RESULTS/'prediction.json').read_bytes())['cohorts']['30']
    checked_rows(rows,previous)
    return dict(total=summarize(rows),
                days={d:summarize([r for r in rows if r['block']==d]) for d in sorted({r['block'] for r in rows})},
                curves=[dict(id=r['id'],day=r['block'],screen=r['screen'],nominal=r['nominal'],
                             shared=r['shared'],trimmed=r['trimmed'],
                             motion=[r['constructed'][k] for k in ('8','16','24')] if r['constructed'] else None)
                        for r in rows])


if __name__=='__main__':
    print(json.dumps(verify()['total'],indent=2))
