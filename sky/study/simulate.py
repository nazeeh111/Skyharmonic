"""Two-stage, sealed numerical replay over the published archive measurements."""
from __future__ import annotations
import argparse,io,os,time
import numpy as np
from pathlib import Path
from .common import *
from .estimator import cell,region,LABELS,GRID
from .replay import trial,session_specs,DELAY,POLICIES,ARMS,SEED
from .score import metrics,compare,rank_curve,breakdown,sensitivity
from .pathak import read_cases

CACHE=PRIVATE/'experiments'


def variants(cohort):
    for policy in POLICIES:
        yield policy,'curve',DELAY,'primary'
        for lag in (0,30):
            yield policy,'curve',lag,'primary'
    for method in ARMS:
        if method!='curve':
            yield 'next',method,DELAY,'primary'
    for arm in ['wrong','swap','missing']:
        yield 'uncertainty','curve',DELAY,arm


def runspec():
    return dict(model="Skyharmonic, constructed replay 1",seed=SEED,grid=GRID,
      label="Archive signatures with synthetic listener, time of arrival and geometry. No field trials.",
      source={f.name:filehash(f) for f in sorted((ROOT/'sky/study').glob('*.py'))
              if f.stem in ('common','replay','estimator','simulate','score','pathak')},
      design=filehash(ROOT/'docs/archive-design.md'))


def generate(where):
    require(not where.exists(),"Select a new run directory. Existing locks are immutable.")
    where.mkdir(mode=0o700,parents=True)
    plan=lock(where/'plan.json',runspec())
    inventory={}
    all_specs=list(session_specs(read_cases()))
    # Seal the 12 development sessions before constructing check answers.
    for cohort in ['dev','virtual','schedule']:
        batch=[]
        for spec in all_specs:
            if spec['cohort']!=cohort:continue
            records=[]
            outputs=[]
            for policy,method,delay,control in variants(cohort):
                r,w=trial(spec,policy,method,delay=delay,control=control)
                r['token']=spec['id']+"/"+str(len(outputs))
                outputs.append(w)
                records.append(r)
            surf=where/(spec['id']+".npy")
            with surf.open('xb') as fp:np.save(fp,np.array(outputs),allow_pickle=False)
            body={'answers':records,'surface_hash':filehash(surf)}
            h=lock(where/(spec['id']+'.json'),body)
            batch.append([spec['id'],h])
            print(spec['id'],len(records),flush=True)
        inventory[cohort]=lock(where/(cohort+'.lock'),batch)
    return lock(where/'answers.lock',dict(batches=inventory,design=plan))


def evaluate(where,expected):
    require(filehash(where/"answers.lock")==expected,'answer root mismatch')
    inv=read(where/'answers.lock')
    require(filehash(where/'plan.json')==inv['design'] and read(where/'plan.json')==runspec(),'design mismatch')
    verified=[]
    for cohort,count in [('dev',12),('virtual',20),('schedule',25)]:
        receipt=where/(cohort+'.lock')
        require(filehash(receipt)==inv['batches'][cohort],'batch mismatch')
        batch=read(receipt)
        require(len(batch)==count,'trial count')
        for name,h in batch:
            require(name.isalnum() and len(name)==3,'unexpected trial id')
            p=where/(name+".json")
            surfaces=where/(name+'.npy')
            require(filehash(p)==h,'modified estimate')
            body=read(p)
            require(filehash(surfaces)==body['surface_hash'],'modified surface')
            verified.append((name,body['answers'],surfaces))
    # The truth table for these simulations is generated only after lock validation
    # in this stage. A deterministic test fixture is not a blind field reveal.
    spec={s['id']:s for s in session_specs(read_cases())}
    require(len(verified)==len(spec)==len({x[0] for x in verified}),'missing session')
    rows=[];curves={}
    for name,results,storepath in verified:
        truth=spec[name]
        x,y=truth['truth'];idx=cell(x,y)
        arrays=np.load(storepath,allow_pickle=False)
        require(len(arrays)==len(results),'incomplete result')
        for r,w in zip(results,arrays):
            require(abs(float(w.sum())-1)<1e-6 and np.isfinite(w).all() and (w>=0).all(),'invalid weights')
            if r["point"] is not None:
                r["error_m"]=round(math.dist((x,y),r['point']),3)
                r["covered"]=bool(region(w)[idx])
                r["clock_error_s"]=round(abs(r['clock_s']-truth['shift']),3) if r['clock_s'] is not None else None
                if r["control"]=='primary' and r['delay_s']==DELAY:
                    curves[r["token"]]=rank_curve(w,idx)
            else:
                r.update(error_m=None,covered=False,clock_error_s=None)
            r["modes"]=len(r["alternatives"])
            r["site"]=truth["site"];r["day"]=truth["day"]
            r["false_confident"]=bool(r["answer"] and not r["covered"])
            rows.append(r)
    def split(cohort,arms,delay=DELAY,control='primary'):
        return {key:[r for r in rows if r['cohort']==cohort and r['policy']==pol and r['method']==method
                     and r['control']==control and r['delay_s']==delay] for key,pol,method in arms}
    policies=[(p,p,'curve') for p in POLICIES]
    methods=[(m,'next',m) for m in ARMS]
    report=dict(design=runspec(),simulated=True,source="Zenodo 24075029",cohorts={})
    for cohort in ('dev','virtual','schedule'):
        groups=split(cohort,policies)
        primary=groups["uncertainty"]
        m=split(cohort,methods)
        expected_n=len(primary)
        controls={key:metrics(split(cohort,policies,control=key)['uncertainty']) for key in ['wrong','swap','missing']}
        stress={str(lag):{k:metrics(v) for k,v in split(cohort,policies,delay=lag).items()} for lag in (0,6,30)}
        report['cohorts'][cohort]=dict(n=expected_n,by_group=breakdown(primary),sensitivity=sensitivity(primary),
            matched_signals=compare({k:m[k] for k in ('time','endpoint','curve')},curves,
                 split('dev',methods) if cohort=='virtual' else None),
            policy={p:metrics(g) for p,g in groups.items()},methods={k:metrics(g) for k,g in m.items()},
            matched_policies=compare(groups,curves,split("dev",policies) if cohort=='virtual' else None),
            matched_methods=compare(m,curves,split("dev",methods) if cohort=='virtual' else None),
            controls=controls,delay_sensitivity=stress)
    safe=[]
    for r in rows:
        # Keep outcomes and inspection counts, never tracks, inputs, clock
        # readings, positions, recorder identifiers or the release-to-source key.
        exposure={k:v for k,v in r.items() if k not in {"point","alternatives","token","clock_s","log"}}
        exposure["alternative_mass"]=[a["mass"] for a in r["alternatives"]]
        exposure["inspected"]=[{"sequence":int(j+1),"discard":e["discard"],"options":e["options"]}
                                for j,e in enumerate(r["log"])]
        safe.append(exposure)
    store(RESULTS/'trials.json',safe)
    store(RESULTS/'replay.json',report)
    return report


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("name");p.add_argument("--verify",help="Digest of a previous simulation lock.")
    opt=p.parse_args()
    require(opt.name.replace("-","").isalnum(),"local run name required")
    where=CACHE/opt.name
    os.umask(0o077)
    with offline():
        receipt=opt.verify or generate(where)
        print("Sealed simulation",receipt,flush=True)
        report=evaluate(where,receipt)
        print({k:(v['n'],v['answers'],v['empty']) for k,v in report['cohorts']['virtual']['policy'].items()})
