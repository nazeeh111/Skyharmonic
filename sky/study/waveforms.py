"""Run direct acoustic tests for the fixed research archive only.

Input names and permissions are fixed to the public self-recorded research
dataset. This is not the field protocol and there is no unknown-file option.
"""
from __future__ import annotations
import argparse
import os

from .common import ROOT,RESULTS,offline,require,filehash,store,read,canonical
from .listening import run as listen
from .passages import PINFILE,load,compare_original


def analyze(validate_only=False,verify_v2=False,check=False):
    cases,audit=load(check_second=verify_v2)
    print('Checked source figures and files for',len(cases),'fixed references',flush=True)
    if validate_only or verify_v2:return
    source='Zenodo 23424278, four original bundles, checked against 24075029 and AircraftWitness'
    shape=compare_original(cases)
    require(shape['n']==40,'incomplete shape comparison')
    print('Original trajectory controls',{k:v for k,v in shape.items() if k not in ('cases','by_day')},flush=True)
    direct=listen(cases)
    report=dict(source=source,input_audit=audit,pins=filehash(PINFILE),n=40,
                design=filehash(ROOT/'docs/waveform-design.md'),shape=shape,raw=direct)
    if check:
        require(canonical(read(RESULTS/'waveforms.json'))==canonical(report),'waveform comparison changed')
        print('Reproduced signal and clock results from the original forty records.',flush=True)
        return
    store(RESULTS/'waveforms.json',report)
    print('Signal measurements',direct['signals'])
    for k,v in direct['cohorts'].items():print('Clock',k,v['summary'])


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    modes=cli.add_mutually_exclusive_group()
    modes.add_argument('--check',action='store_true',help='Reproduce every numerical result without writing a report.')
    modes.add_argument('--validate-only',action='store_true',help='Verify passage inputs without fitting.')
    modes.add_argument('--verify-v2',action='store_true',help='Only verify the optional version 2 ZIP and compare PCM.')
    args=cli.parse_args()
    os.umask(0o077)
    with offline():analyze(args.validate_only,args.verify_v2,args.check)
