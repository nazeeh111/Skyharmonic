"""Replay the fixed-reference archive analyses offline, without writing results.

Use the pinned research inputs in docs/reproduction.md. No observations or
positions can be passed on the command line. The earlier subset comparison
excludes only its machine-specific CPU timing from equality.
"""
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from sky.study.common import RESULTS, canonical, filehash, offline, read, require


def compare(name, data):
    expected=read(RESULTS/(name+'.json'))
    if name=='pathak':
        for report in (data,expected):
            report['alignment'].pop('median_matrix_row_cpu_s')
    require(canonical(data)==canonical(expected),'Recalculation differs for '+name)
    print('Verified',name,flush=True)


def main():
    from sky.study import witness, pathak, figure_tracks as figures, event
    with offline():
        compare('witness',witness.witness())
        compare('pathak',pathak.run())
        rows=figures.table()
        series=figures.curves()
        compare('refit',figures.summarize(series,rows))
        tracks,validation=figures.build_profiles(rows,series,figures.panels())
        compare('figure-tracks',dict(
            source='Zenodo 24075029, reconstructed published panels at fixed references',
            design=filehash(ROOT/'docs/figure-design.md'),digests=figures.DIGESTS,
            validation=validation,comparison=figures.comparison(rows,series,tracks)))
        compare('event',event.evaluate(rows,series,tracks))
    print('Five archive analyses reproduced. No report was overwritten.')


if __name__=='__main__':
    main()
