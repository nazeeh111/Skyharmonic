"""Independent finite checks for common clock error and a missing pass.

Reconstruct each stored Float32 weight. After fusion, all disk membership
tests, additions and comparisons use integers. The clock search here is
deliberately exhaustive and does not use the app's span algorithm.
"""
from __future__ import annotations

from fractions import Fraction
import json
from math import lcm
from pathlib import Path
import struct

if __package__:
    from .check_reach import intersection, normal
else:
    from check_reach import intersection, normal

ROOT = Path(__file__).resolve().parents[1]


def f32(value):
    return struct.unpack('<f', struct.pack('<f', value))[0]


def mass(passes):
    maximum = [max(p.values()) for p in passes]
    raw = {}
    for k in set.intersection(*(set(p) for p in passes)):
        value = 1.
        for p, peak in zip(passes, maximum, strict=True):
            value = f32(value * (p[k] / peak))
        if len(passes) == 1:
            value = passes[0][k]
        site, t = divmod(k, 61)
        cell, sub = divmod(site, 9)
        x, y = cell % 64 * 3 + sub % 3, cell // 64 * 3 + sub // 3
        raw[x, y, t - 30] = value.as_integer_ratio()
    scale = max(b for a, b in raw.values())
    return {k: a * (scale // b) for k, (a, b) in raw.items()}


def disks(grids):
    # Translate all 41 distinct patterns, including non-maximal ones.
    all_sites = {(x, y) for g in grids for x, y, _ in g}
    active = {(x, y) for x, y, _ in grids[0]}
    patterns = {normal(intersection(x, y))
                for x in range(-4, 5) for y in range(-4, 5)
                if 0 < 25 * (x*x + y*y) < 576}
    if len(patterns) != 41:
        raise ValueError('Unexpected disk geometry')
    covered = set()
    for x, y in active:
        for pattern in patterns:
            for u, v in pattern:
                covered.add(frozenset((x+a-u, y+b-v) for a, b in pattern
                                      if (x+a-u, y+b-v) in all_sites))
    return covered


def clock_curve(inside, full_times):
    # An optimal proposed time occurs at an endpoint of a constant
    # interval. For half-second bounds all endpoints lie on half seconds.
    # At each such proposal, both ends of every discontinuity and a point
    # in each open interval are represented on the quarter-second grid.
    rows = []
    for h in inside:
        prefix = [0]
        for t in range(-40, 41):
            prefix.append(prefix[-1] + h.get(t, 0))
        row = []
        for q in range(-144, 145):
            lo, hi = (q - 8 + 3) // 4, (q + 8) // 4
            row.append(prefix[hi + 41] - prefix[lo + 40])
        rows.append(row)
    adverse = [min(col) for col in zip(*rows, strict=True)]
    # No positive outcome can lie beyond two seconds from every full
    # sample at zero slip. Clip the domain only where the score is zero.
    offsets = {144 + 2*k for t in full_times for k in range(2*t-4, 2*t+5)
               if -60 <= k <= 60}
    out = []
    for scores in rows[0], adverse:
        out.append([max(min(scores[i-r:i+r+1]) for i in offsets)
                    for r in range(0, 25, 2)])
    return out


def exact(passes):
    grids = [mass(passes)] + [mass(passes[:i]+passes[i+1:]) for i in range(len(passes))]
    totals = [sum(g.values()) for g in grids]
    common = lcm(*totals)
    tables = []
    for grid, den in zip(grids, totals, strict=True):
        table = {}
        for (x, y, t), weight in grid.items():
            table.setdefault((x, y), {})[t] = weight * (common // den)
        tables.append(table)
    best = [[0]*13, [0]*13]
    for region in disks(grids):
        histograms = []
        for table in tables:
            h = {}
            for site in region:
                for t, w in table.get(site, {}).items():
                    h[t] = h.get(t, 0) + w
            histograms.append(h)
        result = clock_curve(histograms, histograms[0])
        for a, b in zip(best, result, strict=True):
            for i, value in enumerate(b):
                a[i] = max(a[i], value)
    return [[round(Fraction(x * 10**9, common)) for x in row] for row in best]


def teaching():
    examples = json.loads((ROOT/'web/assets/examples.json').read_bytes())['examples']
    maps = []
    for e in examples:
        j = e['joint']
        maps.append({k: f32(v) for k, v in zip(j[::2], j[1::2], strict=True)})
    return {str(n): exact(maps[:n]) for n in (2, 3)}


if __name__ == '__main__':
    print(json.dumps(teaching(), separators=(',', ':')))
