"""Check anonymous time-window outcomes against the frozen fit ledger."""
from __future__ import annotations
from hashlib import sha256
import json

if __package__:
    from .check_tolerance import verify as original, ROOT, SOURCES, ARMS, require, integer
else:
    from check_tolerance import verify as original, ROOT, SOURCES, ARMS, require, integer


EXPECTED='e9819672eb62f9c36987cc9f322935e881de01788e28aa07e8b1885a956405e5'
ADDITIONAL={'docs/time-options.md','tools/time-options.cjs','web/time-options.js','results/tolerance.json'}


def recount(data,prior):
    require(set(data)=={'files','rows'} and set(data['files'])==SOURCES|ADDITIONAL)
    for key,v in data['files'].items():
        require(sha256((ROOT/key).read_bytes()).hexdigest()==v)
    require(len(data['rows'])==len(prior['rows'])==64)
    report={}
    for name in ARMS:
        report[name]=dict(answers=0,moved=0,split=0,spread=0,kept=0,locked=0,within=0,
                          lost=0,loss_forced=0,loss_open=0,failed_time=0,forced=0,possible=0,
                          spatial=[0,0,0,0],timing=[0,0,0,0])
    for row,original_row in zip(data['rows'],prior['rows'],strict=True):
        require(set(row)=={'seed','answers'} and row['seed']==original_row['seed'])
        answers={k:q for k,q in original_row['arms'].items() if q['decision']=='answer'}
        require(set(row['answers'])==set(answers))
        for name,record in row['answers'].items():
            old=answers[name]
            has_key=name in ('two','three')
            allowed={'count','totalWidth','steps','keep'}|({'possible','timing'} if has_key else set())
            require(set(record)==allowed)
            n,width,steps,keep=(record[k] for k in ('count','totalWidth','steps','keep'))
            # At a 1.5-second bound the breakpoints are half integers.
            # The full domain includes two end half-intervals.
            require(integer(n,1,60) and integer(width,0,120) and integer(steps,0,120))
            require(width+2*(n-1)<=120 and steps+width<=120)
            optimum=old['weights'][3][1][0]
            require(integer(keep,old['retained'][0],optimum))
            if steps==0:require(optimum-keep<=1)
            else:require(optimum-keep>=1)
            r=report[name]
            r['answers']+=1
            r['moved']+=bool(steps)
            r['split']+=n>1
            r['spread']+=width>0
            r['kept']+=keep>=500_000_000
            r['locked']+=old['retained'][0]>=500_000_000
            r['within']+=old['weights'][3][1][3]
            if not has_key:continue
            flag=record['possible']
            timing=record['timing']
            require(type(flag) is bool and isinstance(timing,list) and len(timing)==4)
            for i,(err,hit) in enumerate(zip(old['errors'],timing,strict=True)):
                require(hit is (err[1]<=500) and err[3] is (hit and err[0]<=25000))
                r['timing'][i]+=hit
                r['spatial'][i]+=err[0]<=25000
            require(not timing[3] or flag)
            if not steps and timing[0]:require(flag)
            if not timing[3]:
                r['failed_time']+=1
                r['forced']+=not flag
            r['possible']+=flag
            if old['errors'][0][3] and not old['errors'][3][3]:
                r['lost']+=1
                r['loss_open']+=flag
                r['loss_forced']+=not flag
    for name,q in report.items():
        a=prior['arms'][name]
        require(q['answers']==a['answers'] and q['within']==a['both'][3])
        if name in ('two','three'):
            require(q['lost']==a['pairs'].get('hit-miss',0))
            require(q['failed_time']+q['timing'][3]==q['answers'])
            require(q['possible']+q['forced']==q['answers'])
    return {'arms':report,'rows':data['rows']}


def verify():
    data=(ROOT/'results/time-options.json').read_bytes()
    require(sha256(data).hexdigest()==EXPECTED)
    return recount(json.loads(data),original())


def exhibit():
    raw=(ROOT/'results/time-witness.json').read_bytes()
    require(sha256(raw).hexdigest()=='f236355ef4232707203913ee64e3e2c15381891227bb867433c298dc1a7a565f')
    require(sha256((ROOT/'results/time-proof.json').read_bytes()).hexdigest()=='69896fc310b25d874f6d8f71c6c0bd5a6c1614a9fca74db44d378279dbd4f2b9')
    trial=json.loads(raw)
    before=original()
    time=verify()
    require(set(trial)=={'rows','scheduled'} and trial['scheduled']==64)
    selected=[(r['seed'],r['arms']['three']) for r in before['rows'] if r['arms']['three']['decision']=='answer']
    require(len(selected)==len(trial['rows'])==time['arms']['three']['answers'])
    for (seed,old),card in zip(selected,trial['rows'],strict=True):
        require(set(card)=={'seed','weights','errors','hits','cost','other'} and card['seed']==seed)
        require(card['weights']==[old['retained'][j] for j in (0,3)])
        require(card['errors']==[old['errors'][j][:2] for j in (0,3)])
        require(card['hits']==[old['errors'][j][3] for j in (0,3)])
        require(integer(card['cost'],0,card['weights'][1]))
        fits=time['rows'][seed-31201]['answers']['three']['possible']
        require(fits==(card['hits'][1] or card['other'] is not None))
        if fits:require(card['cost']==0)
        if card['other'] is not None:
            cm,ms=card['other']
            require(integer(cm,0,25000) and integer(ms,0,500) and not card['hits'][1])
    return trial


if __name__=='__main__':
    q=verify()
    exhibit()
    for k in ('two','three'):
        v=q['arms'][k]
        print(k,v['answers'],'eligible,',v['lost'],'previous hits lost,',
              v['loss_forced'],'exclude the true time for every optimizing start')
    print('PASS · full start-time audit across all 64 simulations and controls')
