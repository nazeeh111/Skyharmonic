"""Replay the stereo fault on local, pinned reference waveforms only."""
from pathlib import Path
import struct
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]


def main():
    sys.path.insert(0,str(ROOT))
    from sky.study.common import offline, require
    from sky.study.passages import load
    from sky.study.audio import pcm, canonical_pcm
    import numpy as np

    payload=bytearray()
    padded=0
    with offline():
        cases,audit=load()
        require(len(cases)==audit['distinct_pcm']==40,'Unexpected reference set')
        for case in cases:
            samples=canonical_pcm(*pcm(case.wave))
            first=max(0,(len(samples)-36*4096)//2)
            values=samples[first:first+36*4096]
            if len(values)<12*4096:
                padded+=1
                values=np.pad(values,(0,12*4096-len(values)))
            require(np.isfinite(values).all(),'Nonfinite samples')
            payload.extend(struct.pack('<I',len(values)))
            payload.extend(values.astype('<f4').tobytes())
        subprocess.run(['node','tests/channels.cjs','--archive'],cwd=ROOT,input=payload,check=True)
    print('Excerpts padded to the 12 second minimum',padded)


if __name__=='__main__':
    main()
