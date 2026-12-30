"""Check every fixed-reference assignment aggregate without loading recordings."""
from __future__ import annotations
from hashlib import sha256
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
EXPECTED='5419ba41d0145b8130f986c5f82eb851153c5f25e9db5cffc6c553c0a019b689'
RULES=('support','pitch','direction')
CONDITIONS=('main','reverse','late')
FILES={'docs/tournament-design.md','docs/waveform-sources.json','results/spectrum.json',
       'sky/study/allowance.py','sky/study/audio.py','sky/study/event.py','sky/study/listening.py',
       'sky/study/passages.py','sky/study/tournament.py','sky/study/spectral_scale.py',
       'tools/allowance-trace.cjs','tools/engine.cjs','web/inference.js',
       'docs/roster-design.md','sky/study/roster.py','results/tournament.json'}


def check(ok):
    if not ok:raise ValueError('Inconsistent fixed-reference assignment benchmark')


def totals(v):
    check(type(v) is list and all(type(a) is int and a>=0 for a in v))
    answered,right,joint,must,exact,both=v[:6]
    check(joint<=right<=answered and both<=exact<=must<=answered)
    check(both<=joint and exact<=right and exact-both<=right-joint and must-exact<=answered-right)


def recount(data):
    check(set(data)=={'rounds','files'} and set(data['files'])==FILES)
    for f,h in data['files'].items():check(sha256((ROOT/f).read_bytes()).hexdigest()==h)
    rounds=data['rounds']
    check(len(rounds)==61)
    for r in rounds:
        check(set(r)==set(CONDITIONS))
        for condition in CONDITIONS:
            check(set(r[condition])==set(RULES))
            k=r[condition]['support']['maximum'][0]
            check(0<=k<=40)
            low=min(20,max(0,k-1))
            for rule,d in r[condition].items():
                check(set(d)==({'maximum','limited','removed','stable'} if condition=='main' else {'maximum','limited'}))
                for label,expected in [('maximum',k),('limited',low)]:
                    v=d[label]
                    check(len(v)==8 and v[0]==expected)
                    totals(v)
                    check(v[7]<=v[6]<=expected)
                if condition!='main':continue
                v=d['removed']
                check(len(v)==9 and v[0]==40*low)
                totals(v)
                check(v[8]<=v[7]<=v[6]<=40 and v[6]<=v[0]-v[1] and v[8]<=v[3]-v[4])
                s=d['stable']
                check(len(s)==3 and all(type(x) is int and x>=0 for x in s))
                z,a,b=d['limited'][3:6]
                check(s[2]<=s[1]<=s[0]<=z and s[2]<=b and s[1]-s[2]<=a-b and s[0]-s[1]<=z-a)
                # Every stable pair survives the 39 other deletions.
                check(39*s[2]<=v[5] and 39*(s[1]-s[2])<=v[4]-v[5] and 39*(s[0]-s[1])<=v[3]-v[4])
    def summary(name,rule):
        rows=[r[name][rule] for r in rounds]
        return {key:list(map(sum,zip(*(r[key] for r in rows),strict=True))) for key in rows[0]}
    return {name:{rule:summary(name,rule) for rule in RULES} for name in CONDITIONS}


def verify():
    buf=(ROOT/'results/roster.json').read_bytes()
    check(sha256(buf).hexdigest()==EXPECTED)
    return recount(json.loads(buf))


if __name__=='__main__':
    for name,counts in verify().items():
        for rule,r in counts.items():print(name,rule,r)
