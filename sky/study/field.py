"""Offline custodial workflow for consented, previously enrolled fixed sites.

Only synthetic test intakes are shipped. Location keys are detached and
checked *after* the independent answer commitment. No UI accepts media.
"""
from __future__ import annotations
import argparse, base64, binascii, io, hmac, os, re, time, wave, zlib
from collections import Counter
from dataclasses import replace
import numpy as np
from .common import *
from .estimator import Forecast,Reading,GRID,region,cell,availability_audit
from .audio import canonical_pcm,pcm,detect,spectrum
from .replay import replay,DELAY,POLICIES,WINDOW
from .score import metrics,breakdown,sensitivity,compare,rank_curve

VAULT=PRIVATE/'vault'
VERSION="SKYHARMONIC-2"
COUNTS={"development":12,"blind":20}
REASONS=('ready','no_data','withdrawn','clock_violation','cue_exclusion','equipment_failure','not_stationary')
REQUIRED=("consent","owned","stationary","no_third_party","cue_checked")
POLICY="uncertainty"
VARIANTS=tuple([(p,"curve","primary") for p in POLICIES]+
               [("next",m,"primary") for m in ("chance","traffic","time","endpoint")]+
               [(POLICY,"curve",c) for c in ("wrong","swap","missing")])
HIDDEN=('region_bits','surface','point','alternatives','clock_s','log')



def hexid(value,n=64):
    return type(value) is str and bool(re.fullmatch('[a-f0-9]{'+str(n)+'}',value))


def safe_child(root,item):
    require(root.resolve().is_relative_to(PRIVATE.resolve()) and not root.is_symlink(),'vault outside private directory')
    path=root/item
    require(not path.is_symlink() and path.resolve().is_relative_to(root.resolve()),'file outside vault')
    return path


def rules():
    return {"version":VERSION,"seconds":WINDOW,"inspections":3,"clock_seconds":30,"side_m":20000,
            "grid":GRID,"primary":POLICY,"code":{f.name:filehash(f) for f in sorted(Path(__file__).parent.glob('*.py'))},
            "protocol":filehash(ROOT/'docs/protocol/field.md'),
            "intake":filehash(ROOT/'docs/protocol/intake.md'),"dependencies":filehash(ROOT/'requirements.txt')}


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
        prior={v['receipt_sha256']:k for k,v in dev['sites'].items()}
        for key,consent in plan['sites'].items():
            require(prior.get(consent['receipt_sha256'],key)==key,'a renamed development site is not unseen')
        known={s['commitment'] for s in dev['sessions']}
        require(not known.intersection(s['commitment'] for s in entries),'reused reference commitment')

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


def prior_development(root,expected):
    """Verify the independently pinned predecessor without opening any reveal."""
    score=safe_child(root,'development-score.json')
    require(score.is_file() and hexid(expected) and hmac.compare_digest(filehash(score),expected),
            'an independent development score digest is required')
    dev=read(safe_child(root,'development.json'))
    validate_plan(dev,'development')
    result=read(score)
    require(result.get('phase')=='development' and result.get('plan')==digest(dev) and
            all(k in result for k in ('registration','answers','rows','summary','variants')),
            'incomplete or changed development score')
    reg=safe_child(root,'development.registration')
    answers=safe_child(root,'development.answers')
    require(filehash(reg)==result['registration'] and filehash(answers)==result['answers'],
            'development registration or answers changed')
    registration_info=read(reg)
    sealed=read(answers)
    require(registration_info['phase']=='development' and registration_info['plan']==digest(dev)
            and sealed['registration']==result['registration'],'development chain mismatch')
    keys(sealed['cases'],[entry['id'] for entry in dev['sessions']])
    names=['-'.join(k) for k in VARIANTS]
    keys(result['rows'],names)
    keys(result['variants'],names)
    expected_ids=[f"T{i+1:02d}" for i in range(COUNTS['development'])]
    for name in names:
        rows=result['rows'][name]
        require([r['id'] for r in rows]==expected_ids and metrics(rows)==result['variants'][name],
                'development trial ledger mismatch')
        for entry,row in zip(dev['sessions'],rows,strict=True):
            case=sealed['cases'][entry['id']]
            require(case['status']==row['intake_status'] and case['results'][name]['answer']==row['answer'],
                    'development trial changed after lock')
    require(result['summary']==result['variants'][POLICY+'-curve-primary'],'development summary mismatch')
    return dev,sealed['cases']


def registration(root,phase,development_score=None):
    plan=read(safe_child(root,phase+'.json'))
    dev=None;predecessor=None
    if phase=='blind':
        dev,_=prior_development(root,development_score)
        predecessor=development_score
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
    dev=None
    if phase=='blind':
        dev,_=prior_development(root,frozen['development_result'])
    validate_plan(plan,phase,dev)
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


def missing_tracks(packets):
    """Use a different geometry that was already available at receipt.

    The first packet has no alternative and is omitted. Keep later clocks
    fixed, so any accepted association counts as a false match.
    """
    ordered=sorted(packets,key=lambda f:(f.received,f.tag))
    result=[]
    for i,p in enumerate(ordered):
        for prior in reversed(ordered[:i]):
            if prior.tag==p.tag:continue
            dot=p.ux*prior.ux+p.uy*prior.uy
            distinct=(dot<=math.cos(math.radians(5)) or abs(p.b-prior.b)>=250 or
                      abs(p.height-prior.height)>=150 or abs(p.speed-prior.speed)>=.05*p.speed)
            if not distinct:continue
            result.append(replace(p,ux=prior.ux,uy=prior.uy,b=prior.b,height=prior.height,speed=prior.speed))
            break
    return result


def audit_field(log):
    availability_audit(log)
    for row in log:
        require(row['decision']<=row['complete']-120+1e-7,'inspection reserved after capture began')


def waveform_fingerprint(path):
    """Validate the entire declared container, hashing only the study interval.

    Ancillary RIFF tags, names and trailing samples cannot make a duplicate
    donor independent. No spectral feature or activity measure is computed.
    """
    try:
        with wave.open(str(path),'rb') as inp:
            rate=inp.getframerate();channels=inp.getnchannels();width=inp.getsampwidth()
            require(inp.getcomptype()=='NONE' and 4000<=rate<=96000 and channels in (1,2)
                    and width in (1,2,3,4),'unsupported field WAV')
            length=inp.getnframes()
            require(length>=WINDOW*rate,'short field WAV')
            h=hashlib.sha256(canonical([rate,channels,width]))
            pos=0
            while pos<length:
                n=min(length-pos,131072)
                data=inp.readframes(n)
                require(len(data)==n*width*channels,'truncated field WAV')
                if pos<WINDOW*rate:
                    h.update(data[:(WINDOW*rate-pos)*width*channels])
                pos+=n
            return h.hexdigest()
    except (EOFError,wave.Error,OverflowError) as exc:
        raise ValueError('invalid WAV container, classify equipment failure before locking') from exc


def encode_surface(w):
    return base64.b64encode(zlib.compress(np.asarray(w,dtype='<f8').tobytes(),1)).decode('ascii')


def decode_surface(text):
    size=GRID*GRID*8
    require(isinstance(text,str) and 0<len(text)<size*2,'invalid posterior size')
    inflate=zlib.decompressobj()
    try:
        buf=inflate.decompress(base64.b64decode(text,validate=True),size+1)
    except (zlib.error,binascii.Error,ValueError) as exc:
        raise ValueError('invalid compressed posterior') from exc
    require(len(buf)==size and inflate.eof and not inflate.unused_data,'invalid posterior')
    w=np.frombuffer(buf,dtype='<f8')
    require(np.all(np.isfinite(w)) and np.min(w)>=0 and abs(w.sum()-1)<1e-6,'invalid probability')
    return w


def one_trial(packets,wav,policy,method,control='primary',donor=None,trial_order=0):
    """Only aggregate features leave the blind processing boundary."""
    heard=[]
    repeated=[]
    def inspect(f,at,arm):
        require(at==f.complete,'input not yet released')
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
        center=f.tc-60+feature.center
        # A second forecast does not create a second sound. Never combine
        # the same fitted event as independent evidence against two tracks.
        if any(abs(center-t)<=3.6 and abs(f.tc-tc)<120 for t,tc in heard):
            repeated.append(f.tag)
            return None
        heard.append((center,f.tc))
        return Reading(center+(7200 if control=="wrong" else 0),v,r)
    traffic=missing_tracks(packets) if control=="missing" else packets
    if control=='swap':
        if not donor or not wav or waveform_fingerprint(wav)==waveform_fingerprint(donor):
            traffic=[]
    result,w=replay(traffic,inspect,policy,method)
    audit_field(result['log'])
    result['duplicate_events']=len(repeated)
    if repeated:
        result.update(answer=False,reason='competing tracks for one event')
    if control!='primary':
        changed=bool(heard) if control=='wrong' else result['inspections']>0
        result['control_evaluable']=changed
        require(changed or not result['answer'],'unchanged control produced an answer')
    if control=='missing':
        result['no_substitute']=len(packets)-len(traffic)
        if packets and not traffic:result['reason']='no distinct substitute'
    if method=="chance" and result['used']:
        seed=int(digest(('fixed null',trial_order))[:16],16)
        rng=np.random.default_rng(seed)
        result['score']=int(digest(('independent order',trial_order))[:13],16)/(16**13)
        result["point"]=list(map(float,rng.uniform(-10000,10000,2)))
    inside=region(w) if result['used'] else np.zeros(GRID*GRID,dtype=bool)
    result["region_bits"]=np.packbits(inside).tobytes().hex()
    # Distributions are sealed before reveal for the acceptance/area comparison.
    # They never enter the public ledger or an interpretation request.
    if result['used'] and control=='primary':
        result['surface']=encode_surface(w)
    return result


def check_capture(root,session):
    code=session['id']
    manifest=read(safe_child(root,'intake/'+code+'.json'))
    keys(manifest,['status','audio_sha256','reports_sha256','utc','clock_verified','reviewed'])
    require(manifest["utc"]==session['utc'] and manifest['status'] in REASONS,'invalid intake record')
    if manifest['status']!='ready':return manifest['status'],None,None,None
    require(manifest['reviewed'] is True and manifest['clock_verified'] is True,'operator review and clock verification required')
    wav=safe_child(root,'intake/'+code+'.wav')
    events=safe_child(root,'intake/'+code+'.jsonl')
    require(filehash(wav)==manifest['audio_sha256'] and filehash(events)==manifest['reports_sha256'],"intake hash mismatch")
    return 'ready',wav,events,waveform_fingerprint(wav)


def capture_batch(root,plan,prior_cases=None):
    seen={r['pcm_digest'] for r in (prior_cases or {}).values() if r['status']=='ready'}
    captures=[]
    for session in plan['sessions']:
        status,wav,reports,pin=check_capture(root,session)
        if status=='ready' and pin in seen:
            status,wav,reports='repeat_audio',None,None
        if pin is not None:seen.add(pin)
        captures.append((status,wav,reports,pin))
    return captures


def previous_cases(root,phase):
    if phase!='blind':return {}
    receipt=read(safe_child(root,'blind.registration'))
    return prior_development(root,receipt['development_result'])[1]


def intake_pin(root,entries):
    return digest([filehash(safe_child(root,'intake/'+entry['id']+'.json')) for entry in entries])


def run_field(root,phase,registration_hash):
    plan=verify_registration(root,phase,registration_hash)
    require(max(stamp(s['utc']) for s in plan['sessions'])+WINDOW<=time.time(),"unfinished sessions")
    require(not (root/(phase+'.answers')).exists(),"answers already locked")
    require(not any((root/'reveal'/(stage+'.json')).exists() for stage in COUNTS),
            'detach GPS from the analysis account until answers are locked')
    pin=intake_pin(root,plan['sessions'])
    past=previous_cases(root,phase)
    captures=capture_batch(root,plan,past)
    cases={}
    for i,entry in enumerate(plan['sessions']):
        status,wav,track,pcm_digest=captures[i]
        donor=captures[(i+1)%len(captures)][1]
        packets=forecasts(observations(track),plan['feed']) if track else []
        result={}
        for p,m,c in VARIANTS:
            outcome=one_trial(packets,wav,p,m,c,donor,i)
            if status!='ready':outcome['reason']=status
            elif c=='swap' and not donor:outcome['reason']='no approved donor'
            result[p+'-'+m+'-'+c]=outcome
        cases[entry["id"]]={"status":status,"results":result,"pcm_digest":pcm_digest}
    require(capture_batch(root,plan,past)==captures,'intake changed during analysis')
    require(pin==intake_pin(root,plan['sessions']),'intake manifests changed')
    return lock(root/(phase+'.answers'),dict(registration=registration_hash,created=now(),cases=cases,intake=pin))


def project(gps,region_info):
    """Short local tangent plane, WGS84 curvature at the declared origin."""
    phi=math.radians(region_info['origin_lat'])
    w=1-.00669437999014*math.sin(phi)**2
    dx=(gps["lon"]-region_info['origin_lon']+180)%360-180
    x=math.radians(dx)*math.cos(phi)*6378137/math.sqrt(w)
    y=math.radians(gps["lat"]-region_info['origin_lat'])*6335439.327/w**1.5
    return x,y


def check_gps(gps,session,region_info):
    keys(gps,['lat','lon','nonce','horizontal_accuracy_m'])
    require(hexid(gps['nonce'],32) and num(gps['lat'],-90,90) and num(gps['lon'],-180,180)
            and num(gps['horizontal_accuracy_m'],0,5000),'invalid reference')
    require(digest(gps)==session['commitment'],'GPS changed after registration')
    x,y=project(gps,region_info)
    cell(x,y)
    return x,y,gps['horizontal_accuracy_m']


def verify_sites(root,plan,phase,sites,past=None):
    """Assess real site novelty only after the entire answer set is locked."""
    def near(first,other):
        return math.hypot(first[0]-other[0],first[1]-other[1])<=max(5,first[2]+other[2])
    unique=all(not near(a,b) for j,a in enumerate(sites.values()) for b in list(sites.values())[:j])
    checks=dict(verified_sites=len(sites),separated_above_reference_uncertainty=unique)
    if phase=='blind':
        dev=read(safe_child(root,'development.json'))
        previous=read(safe_child(root,'reveal/development.json'))
        keys(previous,[s['id'] for s in dev['sessions']])
        require(past is not None,'missing development withdrawal record')
        keys(past,previous)
        require(all(previous[k] is None for k,v in past.items() if v['status']=='withdrawn'),
                'withdrawn development case must omit GPS')
        known={}
        for s in dev['sessions']:
            if previous[s['id']] is not None:
                coords=check_gps(previous[s['id']],s,dev['region'])
                known.setdefault(s['site'],coords)
        old_complete=set(known)==set(dev['sites'])
        fresh=sum(key not in dev['sites'] and not any(near(pos,prev) for prev in known.values())
                  for key,pos in sites.items())
        stable=all(near(known[k],sites[k]) for k in set(known)&set(sites))
        checks.update(all_development_sites_verified=old_complete,returning_sites_consistent=stable,
                      new_sites_verified=fresh if old_complete else None,
                      site_requirements_met=bool(unique and stable and old_complete and fresh>=2 and len(sites)>=4))
    return checks


def score_field(root,phase,registration_hash,answer_hash):
    plan=verify_registration(root,phase,registration_hash)
    answers=safe_child(root,phase+'.answers')
    require(hexid(answer_hash) and hmac.compare_digest(answer_hash,filehash(answers)),'answer commitment mismatch')
    sealed=read(answers)
    require(sealed['registration']==registration_hash,'answer registration mismatch')
    keys(sealed['cases'],[s['id'] for s in plan['sessions']])
    require(intake_pin(root,plan['sessions'])==sealed['intake'],'intake changed after lock')
    past=previous_cases(root,phase)
    captures=capture_batch(root,plan,past)
    for s,cap in zip(plan['sessions'],captures,strict=True):
        case=sealed['cases'][s['id']]
        require(case['status']==cap[0] and case['pcm_digest']==cap[3],'capture status mismatch')
        keys(case['results'],['-'.join(arm) for arm in VARIANTS])
        for (policy,method,control) in VARIANTS:
            r=case['results']['-'.join((policy,method,control))]
            audit_field(r['log'])
            require(len(r['log'])==r['inspections']==r['used']+r['discards'],'invalid inspection count')
            require(0<=r['wait_s']<=WINDOW and (policy=='all' or r['inspections']<=3),'budget violation')
            if case['status']!='ready':
                require(not r['answer'] and not r['used'] and not r['inspections'],'ineligible data retained')
    # Neither current nor prior reference locations are read before this point.
    truth=read(safe_child(root,'reveal/'+phase+'.json'))
    keys(truth,sealed['cases'])
    require(all(truth[k] is None for k,v in sealed['cases'].items() if v['status']=='withdrawn'),
            'withdrawn case must omit GPS')
    site_names={s:"S"+str(j+1) for j,s in enumerate(sorted(plan['sites']))}
    days={v:"D"+str(j+1) for j,v in enumerate(sorted({s['utc'][:10] for s in plan['sessions']}))}
    rows={};internal={};sites={};curves={};nonces=set()
    for i,s in enumerate(plan['sessions']):
        case=sealed['cases'][s['id']]
        gps=truth[s['id']]
        position=None
        if case['status']=='withdrawn':
            require(gps is None,'withdrawn case must omit GPS')
        else:
            position=check_gps(gps,s,plan['region'])
            require(gps['nonce'] not in nonces,'reused secret commitment nonce')
            nonces.add(gps['nonce'])
            x,y,accuracy=position
            idx=cell(x,y)
            prior=sites.setdefault(s['site'],position)
            require(math.hypot(x-prior[0],y-prior[1])<=max(5,prior[2]+accuracy),
                    'disclosed coordinates inconsistent with a stationary site')
        for variant,r in case['results'].items():
            code=f"T{i+1:02d}"
            token=code+'/'+variant
            mask=bytes.fromhex(r['region_bits'])
            require(len(mask)==GRID*GRID//8,'invalid region')
            covered=bool(position and np.unpackbits(np.frombuffer(mask,np.uint8))[idx])
            err=round(math.dist(r['point'],position[:2]),3) if position and r['point'] is not None else None
            require(not r['answer'] or err is not None,'missing point')
            if r['used'] and variant.endswith('-primary'):
                surface=decode_surface(r['surface'])
                require(np.packbits(region(surface)).tobytes()==mask,'inconsistent region mask')
                curves[token]=rank_curve(surface,idx)
            record={k:v for k,v in r.items() if k not in HIDDEN}
            record.update(id=code,site=site_names[s['site']],day=days[s['utc'][:10]],intake_status=case['status'],
                          error_m=err if r['answer'] else None,covered=covered,
                          false_confident=r['answer'] and not covered,reference_accuracy_m=position[2] if position else None,
                          modes=len(r['alternatives']),alternative_mass=[a['mass'] for a in r['alternatives']],
                          inspection_discards=[e['discard'] for e in r['log']])
            rows.setdefault(variant,[]).append(record)
            internal.setdefault(variant,[]).append(dict(record,error_m=err,token=token))
    primary=rows[POLICY+'-curve-primary']
    require(len(primary)==COUNTS[phase],"incomplete trial set")
    policy={p:internal[p+'-curve-primary'] for p in POLICIES}
    method={m:internal['next-'+m+'-primary'] for m in ('chance','traffic','time','endpoint','curve')}
    status=dict(Counter(r['intake_status'] for r in primary))
    result=dict(phase=phase,plan=digest(plan),registration=registration_hash,answers=answer_hash,summary=metrics(primary),
                intake_counts=status,site_checks=verify_sites(root,plan,phase,sites,past),
                no_eligible_pass=sum(r['reason']=='no eligible pass' for r in primary),
                sensitivity=sensitivity(primary),groups=breakdown(primary),
                matched_policies=compare(policy,curves),matched_methods=compare(method,curves),
                matched_signals=compare({k:method[k] for k in ('time','endpoint','curve')},curves),
                unavailable_controls={k:sum(not r['control_evaluable'] for r in v) for k,v in rows.items() if not k.endswith('primary')},
                false_control_matches={k:sum(r['answer'] for r in v) for k,v in rows.items() if not k.endswith('primary')},
                variants={k:metrics(v) for k,v in rows.items()},rows=rows)
    return lock(root/(phase+'-score.json'),result)


def main():
    cli=argparse.ArgumentParser(description="Authorized local study. See docs/protocol/field.md before enrollment.")
    cli.add_argument("action",choices=['register','analyze','score'])
    cli.add_argument("phase",choices=list(COUNTS))
    cli.add_argument("--registration")
    cli.add_argument("--answers")
    cli.add_argument("--development-score",help="Independent SHA-256 of the completed development result for blind registration")
    args=cli.parse_args()
    os.umask(0o077)
    with offline():
        if args.action=='register':receipt=registration(VAULT,args.phase,args.development_score)
        elif args.action=='analyze':receipt=run_field(VAULT,args.phase,args.registration)
        else:receipt=score_field(VAULT,args.phase,args.registration,args.answers)
    print(args.phase,args.action,"SHA-256",receipt)


if __name__=='__main__':
    main()
