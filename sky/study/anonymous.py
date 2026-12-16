"""Signal-only diagnostic on Pathak's 12 anonymous CC BY demonstration clips.

No flight loader, absolute clock, geographic association or de-anonymization.
This is a detector exercise on selected audio, not a receiver-location test.
"""
import hashlib
import time
import numpy as np
from .audio import detect,pcm,spectrum,canonical_pcm
from .common import PRIVATE,ROOT,RESULTS,read,store,require,offline,filehash,med

SOURCE=PRIVATE/'sources'/'anonymous'
PINS=ROOT/'docs'/'anonymous.sha256'


def phase_null(y,rng):
    coeff=np.fft.rfft(y)
    phases=rng.uniform(-np.pi,np.pi,len(coeff))
    phases[0]=0
    if len(y)%2==0:phases[-1]=0
    return np.fft.irfft(coeff*np.exp(1j*phases),n=len(y)).astype(np.float32)


def analyze(directory=SOURCE):
    files=[directory/f"sample-{i}.wav" for i in range(1,13)]
    hashes=[filehash(p) for p in files]
    require(len(set(hashes))==12 and hashlib.sha256(''.join(hashes).encode()).hexdigest()==PINS.read_text().strip(),
            'unexpected anonymous sample set')
    rng=np.random.default_rng(24075029)
    rows=[]
    for i,file in enumerate(files):
        y,rate=pcm(file.read_bytes())
        signal=canonical_pcm(y,rate)
        row=dict(id=f"W{i+1:02d}")
        for arm,values in [('original',signal),('reversed',signal[::-1].copy()),('random_phase',phase_null(signal,rng))]:
            t0=time.process_time()
            result=detect(spectrum(values))
            row[arm]=dict(candidate=bool(result),cpu_ms=round(1000*(time.process_time()-t0),3))
        rows.append(row)
        print(i+1,[(a,row[a]["candidate"]) for a in ['original','reversed','random_phase']],flush=True)
    return dict(clips=len(rows),arms={arm:dict(candidates=sum(x[arm]['candidate'] for x in rows),
        median_cpu_ms=med(x[arm]['cpu_ms'] for x in rows)) for arm in ['original','reversed','random_phase']},rows=rows)


if __name__=='__main__':
    with offline():
        store(RESULTS/'anonymous.json',analyze())
