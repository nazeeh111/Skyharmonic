"""Offline custodial workflow for consented, previously enrolled fixed sites.

Only synthetic test intakes are shipped. Location keys are detached and
checked *after* the independent answer commitment. No UI accepts media.
"""
from __future__ import annotations
import argparse, io, hmac, os, re, time, wave
from dataclasses import asdict
import numpy as np
from .common import *
from .estimator import Forecast,Reading,GRID,region,cell,availability_audit
from .audio import canonical_pcm,pcm,detect,spectrum
from .replay import replay,DELAY,POLICIES,WINDOW,HALF
from .score import metrics,breakdown,sensitivity

VAULT=PRIVATE/'vault'
VERSION="SKYHARMONIC-1"
COUNTS={"development":12,"blind":20}
REASONS=('ready','no_data','withdrawn','clock_violation','cue_exclusion','equipment_failure','not_stationary')
REQUIRED=("consent","owned","stationary","no_third_party","cue_checked")
POLICY="uncertainty"


def hexid(value,n=64):
    return type(value) is str and bool(re.fullmatch('[a-f0-9]{'+str(n)+'}',value))


def safe_child(root,item):
    path=root/item
    require(not path.is_symlink() and path.resolve().is_relative_to(root.resolve()),'file outside vault')
    return path


def rules():
    return {"version":VERSION,"seconds":WINDOW,"inspections":3,"clock_seconds":30,"side_m":20000,
            "grid":GRID,"primary":POLICY,"code":{f.name:filehash(f) for f in sorted(Path(__file__).parent.glob('*.py'))},
            "protocol":filehash(ROOT/'docs/protocol/field.md')}


def validate_plan(plan,phase,dev=None):
    require(phase in COUNTS,"unknown phase")
    keys(plan,["phase","version","region","sites","sessions","feed"])
    require(plan['phase']==phase and plan['version']==VERSION and plan['feed'] in ("measured","injected-6s"),'protocol identity or feed')
    r=plan['region']
    keys(r,["origin_lat","origin_lon","height_m","start","end","side_m"])
    require(num(r['origin_lat'],-80,80) and num(r['origin_lon'],-180,180)
            and num(r['height_m'],-500,5000) and r['side_m']==20000,'invalid local region')
    start,end=stamp(r['start']),stamp(r['end'])
    require(start<end,"empty archive window")
    require(type(plan['sites']) is dict and type(plan['sessions']) is list and len(plan['sessions'])==COUNTS[phase],'all scheduled sessions required')
    entries=plan['sessions']
    intervals={}
    codes=set()
    for entry in entries:
        keys(entry,["id","site","utc","commitment"])
        key=entry["id"]
        require(hexid(key,16) and key not in codes and hexid(entry["commitment"]),'invalid or repeated trial')
        codes.add(key)
        site=entry["site"]
        require(hexid(site,16) and site in plan["sites"],'unregistered site')
        t=stamp(entry["utc"])
        require(start<=t and t+WINDOW<=end,'session outside declared archive')
        require(all(abs(t-other)>=WINDOW for other in intervals.setdefault(site,[])),'overlapping same-site sessions')
        intervals[site].append(t)
    require(set(intervals)==set(plan["sites"]),'site(s) not scheduled')
    for receipt in plan["sites"].values():
        keys(receipt,[*REQUIRED,"receipt_sha256"])
        require(all(receipt[k] is True for k in REQUIRED) and hexid(receipt['receipt_sha256']),
                'enrollment, stationarity, consent, ownership and cue checks required')
    require(len({s['receipt_sha256'] for s in plan['sites'].values()})==len(plan['sites']),'duplicate site receipt')
    if phase=="blind":
        require(dev is not None and dev["region"]==plan['region'],'development must precede blind sessions in the same region')
        require(len(intervals)>=4 and len({int(stamp(s["utc"])//DAY) for s in entries})>=3,"need four sites and three UTC days")
        require(len(set(intervals)-set(dev['sites']))>=2,'two previously unseen sites required')
        require(not codes.intersection(e['id'] for e in dev['sessions']),'duplicate development id')
        require(min(stamp(e['utc']) for e in entries)>=max(stamp(e['utc']) for e in dev['sessions'])+WINDOW,
                'mixed development and blind sessions')
    else:
        require(len(intervals)>=2,'development requires two sites')
    require(len({e['commitment'] for e in entries})==len(entries),'reused GPS commitment')


def validate_receipts(root,plan):
    for site,record in plan['sites'].items():
        path=safe_child(root,'consent/'+site+'.txt')
        require(path.is_file() and path.stat().st_size>0 and hmac.compare_digest(filehash(path),record['receipt_sha256']),
                "consent receipt missing or changed")


def registration(root,phase):
    plan=read(safe_child(root,phase+'.json'))
    dev=None;predecessor=None
    if phase=='blind':
        dev=read(safe_child(root,'development.json'))
        result=safe_child(root,'development-score.json')
        require(result.is_file(),'complete and score development first')
        predecessor=filehash(result)
        prior=read(result)
        require(prior["phase"]=='development' and prior["summary"]["n"]==12 and prior['plan']==digest(dev),
                'development score does not belong to the development plan')
    validate_plan(plan,phase,dev)
    validate_receipts(root,plan)
    t=now()
    require(stamp(t)<min(stamp(e['utc']) for e in plan['sessions']),'registration must precede collection')
    return lock(root/(phase+'.registration'),dict(phase=phase,version=VERSION,plan=digest(plan),
                 rules=rules(),created=t,development_result=predecessor))


def verify_registration(root,phase,expected):
    path=safe_child(root,phase+'.registration')
    require(hexid(expected) and hmac.compare_digest(filehash(path),expected),"registration digest mismatch")
    frozen=read(path)
    plan=read(safe_child(root,phase+'.json'))
    require(frozen['rules']==rules() and frozen['phase']==phase and frozen['plan']==digest(plan),"source or plan changed")
    if phase=='blind':
        require(filehash(safe_child(root,'development-score.json'))==frozen['development_result'],
                'development score changed')
    validate_plan(plan,phase,read(root/'development.json') if phase=="blind" else None)
    validate_receipts(root,plan)
    return plan


def forecasts(rows,mode,hold=60,lead_limit=120):
    """First qualifying forecast from relative coordinates, in receipt order."""
    latest={};announced=set();result=[];previous=-math.inf
    for row in rows:
        keys(row,("track","t","received","east","north","height"))
        label=row['track']
        require(hexid(label,16),'use a random within-session flight key')
        t,arr=row['t'],row['received']
        require(num(t,0,WINDOW) and num(arr,t,WINDOW+1800) and arr>=previous,'reports must follow receipt order')
        if mode=="injected-6s":require(abs(arr-t-DELAY)<1e-4,'wrong injected feed delay')
        previous=arr
        require(all(num(row[k],-250000,250000) for k in ('east','north','height')),'bad track frame')
        if label in announced or arr>WINDOW:continue
        old=latest.get(label)
        if old and t<=old['t']:continue
        if not old or t-old['t']>40:
            latest[label]=row;continue
        if t-old['t']<5:continue
        latest[label]=row
        dx=row['east']-old['east'];dy=row['north']-old['north']
        dt=t-old['t']
        speed=math.hypot(dx,dy)/dt
        if not 25<=speed<=275:continue
        ux,uy=dx/dt/speed,dy/dt/speed
        cross=-row['east']*uy+row['north']*ux
        tc=t-(row['east']*ux+row['north']*uy)/speed
        h=row['height']+(row['height']-old['height'])/dt*(tc-t)
        if abs(cross)>15000 or not 150<=h<=9500 or not hold<=tc-t<=hold+lead_limit:continue
        f=Forecast(tag=len(result),sent=t,received=arr,commit=tc-hold,complete=tc+hold,
                   tc=tc,ux=ux,uy=uy,b=cross,height=h,speed=speed)
        announced.add(label);result.append(f)
    return result


def decode_pass(raw,tc):
    """Only decode a single reserved two-minute interval. Ignore RIFF metadata."""
    with wave.open(str(raw),"rb") as inp:
        rate=inp.getframerate();width=inp.getsampwidth();channels=inp.getnchannels()
        require(4000<=rate<=96000 and 1<=channels<=2 and width in (1,2,3,4),'unsupported field WAV')
        require(inp.getnframes()>=WINDOW*rate,'short field WAV')
        offset=round((tc-60)*rate)
        require(offset>=0 and offset+120*rate<=WINDOW*rate,'invalid inspection window')
        inp.setpos(offset)
        data=inp.readframes(120*rate)
        require(len(data)==120*rate*channels*width,'truncated inspection')
    scratch=io.BytesIO()
    with wave.open(scratch,"wb") as out:
        out.setparams((channels,width,rate,0,'NONE','NONE'));out.writeframes(data)
    y,fs=pcm(scratch.getvalue())
    return canonical_pcm(y,fs)


def observations(path):
    with path.open() as f:
        for line in f:
            yield json.loads(line,object_pairs_hook=unique)


def one_trial(packets,wav,policy,method,control='primary',donor=None):
    """Only aggregate features leave the blind processing boundary."""
    def inspect(f,at,arm):
        require(at==f.complete,'input not yet released')
        if control=="missing":return None
        raw=donor if control=='swap' else wav
        if raw is None:return None
        values=decode_pass(raw,f.tc)
        feature=detect(spectrum(values))
        if not feature:return None
        v,r=feature.velocity,feature.distance
        if arm=='endpoint':
            # Endpoint-speed ablation. Its width is still fit from the ridge.
            v=340*(feature.hi-feature.lo)/(feature.hi+feature.lo)
            r=feature.width*v
        if not (1<=v<=600 and 1<=r<=200000):return None
        return Reading(f.tc-60+feature.center+(7200 if control=="wrong" else 0),v,r)
    result,w=replay([] if control=="missing" else packets,inspect,policy,method)
    if method=="chance" and result['used']:
        seed=int(digest(('fixed null',[(f.tag,f.sent) for f in packets]))[:16],16)
        rng=np.random.default_rng(seed)
        result["point"]=list(map(float,rng.uniform(-10000,10000,2)))
    inside=region(w) if result['used'] else np.zeros(GRID*GRID,dtype=bool)
    result["region_bits"]=np.packbits(inside).tobytes().hex()
    return result


def check_capture(root,session):
    code=session['id']
    manifest=read(safe_child(root,'intake/'+code+'.json'))
    keys(manifest,['status','audio_sha256','reports_sha256','utc','clock_verified','reviewed'])
    require(manifest["utc"]==session['utc'] and manifest['status'] in REASONS,'invalid intake record')
    if manifest['status']!='ready':return manifest['status'],None,None
    require(manifest['reviewed'] is True and manifest['clock_verified'] is True,'operator review and clock verification required')
    wav=safe_child(root,'intake/'+code+'.wav')
    events=safe_child(root,'intake/'+code+'.jsonl')
    require(filehash(wav)==manifest['audio_sha256'] and filehash(events)==manifest['reports_sha256'],"intake hash mismatch")
    return 'ready',wav,events


def run_field(root,phase,registration_hash):
    plan=verify_registration(root,phase,registration_hash)
    require(max(stamp(s['utc']) for s in plan['sessions'])+WINDOW<=time.time(),"unfinished sessions")
    require(not (root/(phase+'.answers')).exists(),"answers already locked")
    require(not (root/'reveal'/(phase+'.json')).exists(),'detach GPS from the analysis account until answers are locked')
    captures=[check_capture(root,s) for s in plan['sessions']]
    cases={}
    for i,entry in enumerate(plan['sessions']):
        status,wav,track=captures[i]
        donor=captures[(i+1)%len(captures)][1]
        packets=forecasts(observations(track),plan['feed']) if track else []
        result={}
        for p,m,c in ([(p,"curve","primary") for p in POLICIES]+
                      [("next",m,"primary") for m in ["chance","traffic","time","endpoint"]]+
                      [(POLICY,"curve",c) for c in ["wrong","swap","missing"]]):
            outcome=one_trial(packets,wav,p,m,c,donor)
            if status!='ready':outcome['reason']=status
            if c=='swap' and not donor:outcome['reason']='no approved donor'
            result[p+'-'+m+'-'+c]=outcome
        cases[entry["id"]]={"status":status,"results":result}
    for entry,previous in zip(plan['sessions'],captures):
        require(check_capture(root,entry)==previous,'intake changed during analysis')
    return lock(root/(phase+'.answers'),dict(registration=registration_hash,created=now(),cases=cases))


def project(gps,region_info):
    """Short local tangent plane, WGS84 curvature at the declared origin."""
    phi=math.radians(region_info['origin_lat'])
    w=1-.00669437999014*math.sin(phi)**2
    dx=(gps["lon"]-region_info['origin_lon']+180)%360-180
    x=math.radians(dx)*math.cos(phi)*6378137/math.sqrt(w)
    y=math.radians(gps["lat"]-region_info['origin_lat'])*6335439.327/w**1.5
    return x,y


def score_field(root,phase,registration_hash,answer_hash):
    plan=verify_registration(root,phase,registration_hash)
    answers=safe_child(root,phase+'.answers')
    require(hexid(answer_hash) and hmac.compare_digest(answer_hash,filehash(answers)),'answer commitment mismatch')
    sealed=read(answers)
    require(sealed['registration']==registration_hash,'answer registration mismatch')
    keys(sealed['cases'],[s['id'] for s in plan['sessions']])
    # Open the GPS file only after validating all externally pinned commitments.
    truth=read(safe_child(root,'reveal/'+phase+'.json'))
    keys(truth,sealed['cases'])
    site_names={s:"S"+str(j+1) for j,s in enumerate(sorted(plan['sites']))}
    days={v:"D"+str(j+1) for j,v in enumerate(sorted({s['utc'][:10] for s in plan['sessions']}))}
    all_rows={}
    sites={}
    for i,s in enumerate(plan['sessions']):
        case=sealed['cases'][s['id']]
        gps=truth[s['id']]
        if case['status']=='withdrawn':
            require(gps is None,'withdrawn case must omit GPS')
            for variant,r in case['results'].items():
                require(not r['answer'] and not r['used'],'withdrawn data retained')
                record={k:v for k,v in r.items() if k not in ('region_bits','point','alternatives','clock_s','log')}
                record.update(id=f"T{i+1:02d}",site=site_names[s['site']],day=days[s['utc'][:10]],
                             error_m=None,covered=False,false_confident=False,reference_accuracy_m=None)
                all_rows.setdefault(variant,[]).append(record)
            continue
        keys(gps,['lat','lon','nonce','horizontal_accuracy_m'])
        require(hexid(gps['nonce'],32) and num(gps['lat'],-90,90) and num(gps['lon'],-180,180)
                and num(gps['horizontal_accuracy_m'],0,5000),'invalid reference')
        require(digest(gps)==s['commitment'],'GPS changed after registration')
        x,y=project(gps,plan['region']);idx=cell(x,y)
        prior=sites.setdefault(s['site'],(x,y,gps['horizontal_accuracy_m']))
        require(math.hypot(x-prior[0],y-prior[1])<=max(5,prior[2]+gps['horizontal_accuracy_m']),
                'disclosed coordinates inconsistent with a stationary site')
        for variant,r in case['results'].items():
            mask=bytes.fromhex(r['region_bits'])
            require(len(mask)==GRID*GRID//8,'invalid region')
            covered=bool(np.unpackbits(np.frombuffer(mask,np.uint8))[idx])
            err=round(math.dist(r['point'],(x,y)),3) if r['point'] is not None else None
            require(not r['answer'] or err is not None,'missing point')
            availability_audit(r['log'])
            record={k:v for k,v in r.items() if k not in ('region_bits','point','alternatives','clock_s','log')}
            record.update(id=f"T{i+1:02d}",site=site_names[s['site']],day=days[s['utc'][:10]],
                        error_m=err if r['answer'] else None,covered=covered,
                        false_confident=r['answer'] and not covered,reference_accuracy_m=gps['horizontal_accuracy_m'])
            all_rows.setdefault(variant,[]).append(record)
    primary=all_rows[POLICY+'-curve-primary']
    require(len(primary)==COUNTS[phase],"incomplete trial set")
    require(len({(round(p[0],2),round(p[1],2)) for p in sites.values()})==len(sites),
            'distinct enrolled codes resolve to the same reference')
    result=dict(phase=phase,plan=digest(plan),answers=answer_hash,summary=metrics(primary),
                sensitivity=sensitivity(primary),
                groups=breakdown(primary),variants={k:metrics(v) for k,v in all_rows.items()},rows=all_rows)
    return lock(root/(phase+'-score.json'),result)


def main():
    cli=argparse.ArgumentParser(description="Authorized local study. See docs/protocol/field.md before enrollment.")
    cli.add_argument("action",choices=['register','analyze','score'])
    cli.add_argument("phase",choices=list(COUNTS))
    cli.add_argument("--registration")
    cli.add_argument("--answers")
    args=cli.parse_args()
    os.umask(0o077)
    with offline():
        if args.action=='register':receipt=registration(VAULT,args.phase)
        elif args.action=='analyze':receipt=run_field(VAULT,args.phase,args.registration)
        else:receipt=score_field(VAULT,args.phase,args.registration,args.answers)
    print(args.phase,args.action,"SHA-256",receipt)


if __name__=='__main__':
    main()
