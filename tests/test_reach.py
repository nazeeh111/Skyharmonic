"""Integer cross-checks for the small on-screen example and the public ledger."""
from fractions import Fraction
import copy
import json
import struct
import unittest

from tools import check_reach as check

def float32(x):
    return struct.unpack('=f',struct.pack('=f',x))[0]


def samples(maps):
    # Reproduce the stored single-precision fusion. All subsequent
    # membership, summation and ordering uses integer or rational arithmetic.
    peaks=[max(a.values()) for a in maps]
    weights={}
    for k in set.intersection(*(set(a) for a in maps)):
        value=1.
        for j,a in enumerate(maps):
            value=float32(value*(a[k]/peaks[j]))
        if len(maps)==1:value=maps[0][k]
        if value:
            m,t=divmod(k,61)
            cell,probe=divmod(m,9)
            x=cell%64*3+probe%3
            y=cell//64*3+probe//3
            weights[x,y,t]=value.as_integer_ratio()
    base=max(den for num,den in weights.values())
    return {pt:num*(base//den) for pt,(num,den) in weights.items()}


def exact(maps):
    # Enumerate every boundary set, not just the nine maximal ones.
    grids=[samples(maps)]+[samples(maps[:i]+maps[i+1:]) for i in range(len(maps))]
    denominators=list(map(lambda g:sum(g.values()),grids))
    active=set((x,y) for x,y,t in grids[0])
    cloud={(x,y) for grid in grids for x,y,t in grid}
    patterns=set()
    for i in range(-4,5):
        for j in range(-4,5):
            if 0<25*(i*i+j*j)<576:patterns.add(check.normal(check.intersection(i,j)))
    windows=set()
    for x,y in active:
        for pattern in patterns:
            for u,v in pattern:
                covered=frozenset((x+a-u,y+b-v) for a,b in pattern if (x+a-u,y+b-v) in cloud)
                windows.add(covered)
    peak=worst=Fraction(0)
    for covered in windows:
        times={u for x,y,t in grids[0] if (x,y) in covered for u in range(max(2,t-2),min(58,t+2)+1)}
        for time in times:
            w=[Fraction(sum(grid.get((x,y,t),0) for x,y in covered for t in range(time-2,time+3)),den)
               for grid,den in zip(grids,denominators,strict=True)]
            peak=max(peak,w[0])
            worst=max(worst,min(w))
    return peak,worst


class Reach(unittest.TestCase):
    def test_masks(self):
        self.assertEqual(len(check.verify_geometry()),9)

    def test_removal_example(self):
        cases=json.loads((check.ROOT/'web/assets/examples.json').read_bytes())['examples']
        maps=[]
        for a in cases:
            items=a['joint']
            maps.append({k:float32(v) for k,v in zip(items[::2],items[1::2],strict=True)})
        for n,expected in [(2,304170),(3,6714721)]:
            full,safe=exact(maps[:n])
            self.assertEqual(full,1)
            self.assertEqual(round(10_000_000*safe),expected)

    def test_all_arm_counts(self):
        v=check.verify()
        self.assertEqual(len(v['rows']),24)
        self.assertEqual(v['arms']['b3']['hits'],[5,7,7])
        self.assertEqual(v['arms']['swapped3']['full'][1],[1,1])
        self.assertEqual(v['more'],v['common'])

    def test_mutations(self):
        x=json.loads((check.ROOT/'results/reach.json').read_bytes())
        for field,value in [('decision','pass2'),('safe',[1]),('errors',None)]:
            new=copy.deepcopy(x)
            new['rows'][0]['comparisons']['b3'][field]=value
            with self.assertRaises((ValueError,TypeError)):check.recount(new)
        x['entries'][0][1]='0'*64
        with self.assertRaises(ValueError):check.recount(x)
