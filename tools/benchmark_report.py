"""Regenerate the public benchmark pages from validated counts, offline."""
from __future__ import annotations

import argparse
from html import escape
import json
from pathlib import Path

if __package__:
    from .check_tournament import verify as tournament
    from .check_performance import verify as performance
    from .check_refinement import verify as refinement
    from .check_unheard import verify as unheard
    from .check_specificity import verify as specificity
    from .check_turning import verify as turning
    from . import tolerance_report
    from .decision_report import reach,roster,reference,reach_page,roster_page,reference_page
else:
    from check_tournament import verify as tournament
    from check_performance import verify as performance
    from check_refinement import verify as refinement
    from check_unheard import verify as unheard
    from check_specificity import verify as specificity
    from check_turning import verify as turning
    import tolerance_report
    from decision_report import reach,roster,reference,reach_page,roster_page,reference_page

ROOT=Path(__file__).resolve().parents[1]
HOME='https://nazeeh111.github.io/Skyharmonic/'
REPO='https://github.com/nazeeh111/Skyharmonic/blob/main/'
LABELS={'support':'Time support','pitch':'Pitch only','forward':'Spectrum','direction':'Spectrum direction',
        'peak':'Combined peak','interval':'Combined interval'}


def pc(n,d):
    return f'{100*n/d:.2f}%' if d else '—'


def delta(n,d):
    return f'{100*n/d:+.2f}'


def table(headers,rows):
    def line(items):
        return '| '+' | '.join(str(x) for x in items)+' |'
    return '\n'.join([line(headers),line(['---']+['---:']*(len(headers)-1)),*(line(row) for row in rows)])


def rate(row,name,index=2):
    return pc(row['scores'][name][index],row['tests'])


def diff(row,method):
    return row['scores'][method][2]-row['scores']['pitch'][2]


def tournament_page(t):
    five=t['sizes']['5']
    n=five['tests']
    days=t['days']
    clock=t['clocks']
    rows=t['records']
    main='interval'
    alt='direction'
    one=rows[0]
    assert one['id']=='Z01'
    for m in (main,alt):
        assert diff(five,m)>0 and diff(one,m)>diff(five,m)
    assert max(diff(q,alt) for q in days.values())<diff(five,alt)
    assert diff(days['B1'],main)>diff(five,main)
    total=table(['Rule','Supported flight','Flight + time','Joint hits','Clock if given the flight','Equal-day joint'],[
        [name,rate(five,m,1),rate(five,m),f"{five['scores'][m][2]:,}",pc(five['scores'][m][3],five['n']),
         pc(sum(v['scores'][m][2]/v['tests'] for v in days.values()),len(days))] for m,name in LABELS.items()])
    by_day=table(['Day','Clips','Pitch','Direction','Interval','Direction Δ','Interval Δ','Without day, direction Δ','Without day, interval Δ'],[
        [k,q['n']//61,rate(q,'pitch'),rate(q,alt),rate(q,main),delta(diff(q,alt),q['tests']),delta(diff(q,main),q['tests']),
         delta(diff(five,alt)-diff(q,alt),n-q['tests']),delta(diff(five,main)-diff(q,main),n-q['tests'])] for k,q in days.items()])
    by_clip=table(['Clip','Day','Supported clocks','Pitch','Direction','Interval','Gained','Lost','Exact answers','False on removal'],[
        [q['id'],q['block'],q['support'],rate(q,'pitch'),rate(q,alt),rate(q,main),
         f"{q['gains']:,}",f"{q['losses']:,}",f"{q['exact'][0]:,}",f"{q['exact'][2]:,}"] for q in rows])
    by_k=table(['Flights','Sets','Time support','Pitch','Spectrum','Direction','Peak','Interval','Uniform guess','All unsupported'],[
        [k,f"{q['tests']:,}",*(rate(q,m) for m in LABELS),pc(299,61*61*int(k)),f"{q['empty']:,}"] for k,q in t['sizes'].items()])
    forced=table(['Flights','Pitch first','Supported first','Uniform ties','No-support wins'],[
        [k,rate(q,'pitch',0),rate(q,'pitch',1),pc(q['scores']['pitch'][1]+q['empty']/int(k),q['tests']),
         f"{q['scores']['pitch'][0]-q['scores']['pitch'][1]:,}"] for k,q in t['sizes'].items()])
    by_shift=table(['Error (s)','Supported clips','Pitch','Direction','Interval','Interval gains','Interval losses'],[
        [f'{i-30:+d}',q['support'],rate(q,'pitch'),rate(q,alt),rate(q,main),f"{q['gains']:,}",f"{q['losses']:,}"]
        for i,q in enumerate(clock)])
    policies=[]
    control=[]
    for label,q in [('Original',five),('Reversed motion',t['controls']['reverse']),('Two hours late',t['controls']['late'])]:
        for desc,key in [('Within 2 s','agree'),('Exact second','exact')]:
            answers,correct,removed,swapped=q[key]
            correct=correct if label=='Original' else 0
            policies.append([label,desc,f'{answers:,}',pc(answers,n),f'{answers-correct:,}',pc(correct,answers),
                             f'{removed:,} ({pc(removed,n)})',f"{swapped:,} ({pc(swapped,q['swaps'])})"])
        control.append([label,q['support'],f"{q['empty']:,}",*(rate(q,m) for m in LABELS)])
    adverse=table(['Motion','Rule','Answers','Answer rate','Wrong answers','Right if answered','False after removal','False on swap'],policies)
    controls=table(['Motion','Paired support','Empty sets','Time','Pitch','Spectrum','Direction','Peak','Interval'],control)
    uncertainty=[]
    for m in ('pitch',alt,main):
        rates=[q['scores'][m][2]/q['tests'] for q in clock]
        i,j=rates.index(min(rates)),rates.index(max(rates))
        drop=[(diff(five,m)-diff(q,m))/(n-q['tests']) for q in rows]
        uncertainty.append([LABELS[m],f'{pc(rates[i],1)} at {i-30:+d} s',f'{pc(rates[j],1)} at {j-30:+d} s',
                            sum(diff(q,m)>0 for q in rows),sum(diff(q,m)<0 for q in rows),
                            delta(min(drop),1),delta(max(drop),1)])
    sensitivity=table(['Rule','Lowest joint','Highest joint','Better clips','Worse clips','Omit one, min Δ','Omit one, max Δ'],uncertainty)
    return f"""# How much does the sound add?

[Try the 61 clock errors]({HOME}explorer.html#benchmarks) · [Design written before the sweep](tournament-design.md) · [Rank table](../results/tournament.json) · [Independent recount]({REPO}tools/check_tournament.py)

A five-flight test at the published receiver reference asks two questions. Can the sound identify its paired flight? Can it also recover the introduced clock shift within two seconds? **The second question is harder.** Pitch alone scores {rate(five,'pitch',1)} for the flight and {rate(five,'pitch')} for both. Ranking only by available times gives {rate(five,'support',1)} and {rate(five,'support')}. The receiver position is supplied throughout. These figures cannot establish location accuracy.

## What changed

The [previous run](clock-check.md) drew one clock error per clip and sampled competing routes. Here every one of the 40 published flyovers appears with all 61 whole-second errors from −30 to +30 s and every four-rival subset of the other 39 paths. Paths are aligned at their published event references. These are artificial contests. The candidates need not have been nearby at the same time. The same sounds and paths appear repeatedly across **{n:,}** five-way comparisons. The sample consists of **40 recordings on six days**.

All calculations used the local verified [source set](waveform-sources.json). No private receiver was located. Each 24-second cut, reference location, clock convention, pitch track and spectrum uses the [earlier method](spectrum-design.md). A supported correction needs at least 24 pitch points and valid Doppler factors on every retained frame. On {five['support']:,} of {five['n']:,} recording and clock combinations the paired path has at least one supported correction. Every combination stays in the denominator.

{total}

**Supported flight** means the paired path was ranked first and had at least one supported clock. **Flight + time** additionally requires a supported estimate within two seconds. **Clock if given the flight** asks how often that method would recover time with no rival at all. **Equal-day joint** averages the six day percentages, so the largest day no longer supplies 18 of 40 votes.

The pitch rule removes a separate constant source frequency from the predicted Doppler curve and minimizes the residual. The spectrum rule compares changes across many frequencies. The direction rule subtracts the score for motion in the opposite direction. Combined peak adds pitch and spectral scores. Combined interval sums support close to each proposed clock correction. The [formulas](tournament-design.md) fix the scales, windows, gaps and tie order.

## How far the finding travels

The planned challenger was **combined interval**. Compared with pitch alone, it gained {five['gains']:,} joint hits and lost {five['losses']:,}. Both rules succeeded on {five['same']:,}. The net change was {diff(five,main):+,} hits, or {delta(diff(five,main),n)} percentage points. Only day B1 improved. Removing B1 changes the sign. It fails the stated consistency check.

The strongest secondary joint score was **spectrum direction**, {rate(five,alt)}. Its gain of {delta(diff(five,alt),n)} points survives every single-day exclusion, yet only two days improved. One clip explains why those observations can coexist. **Z01 alone adds {diff(one,alt):,} hits over pitch, more than the total gain of {diff(five,alt):,}.** Z02 on the same day partially cancels this. Omitting just Z01 reverses the overall change to {delta(diff(five,alt)-diff(one,alt),n-one['tests'])} points. This extra clip check was exploratory.

Every Δ below is a difference from pitch in percentage points. Omissions remove only the named query recordings. Their trajectories remain in the rival pool. These ranges describe the observed archive, with no assumption that its clips or days were sampled independently.

{by_day}

{sensitivity}

## What chance means here

One uniform choice among five flights gives 20% before any support checks. A uniform choice of one flight and one of the 61 corrections has four shorter success windows at the clock boundaries. Over all 61 injected errors there are 299 within-tolerance pairs of seconds, so chance is 299 / 18,605 = {pc(299,5*61*61)}. If a guess must also have support, the corresponding flight and joint figures are {pc(five['support'],5*five['n'])} and {pc(five['possible'],5*61*five['n'])}. These guesses leave unsupported draws as failures. They never redraw.

There are 82,251 ways to select four rivals. If the paired path beats w other paths, exactly “w choose 4” of the sets put it first. For shared wins count only rivals beaten under both rankings. This counts every set by integer arithmetic and preserves paired gains and losses. The [tests]({REPO}tests/test_tournament.py) also count explicit subsets on small inputs. The local reconstruction cross-checks a five-way slice and the earlier sampled results.

### Change the number of candidate flights

All scores here require **both** the paired flight and the clock within two seconds.

{by_k}

A forced choice can select a flight even when every path lacks support. This table isolates that effect for pitch. “Uniform ties” gives 1 divided by the number of flights as credit on an entirely unsupported set. The fixed tie order gave the same number of unsupported wins across methods.

{forced}

## Can the scores decide when to abstain?

For a screened signal, require pitch, direction and interval to name the same flight. The first rule also requires the first two time estimates to be within two seconds of the interval estimate. The stricter rule requires all three to name the same second. Both report the interval estimate. The three calculations share the same recording and paths.

{adverse}

For each row the original set and the four-rival removal each have {n:,} comparisons. Swaps pair each sound with **five unrelated** paths in {five['swaps']:,} comparisons. Reversed and late motion deliberately violate the reference. **Every answer on these controls counts as wrong.** These are large false-answer rates, even with exact agreement. Neither rule decides whether to accept a field result.

The next table is a diagnostic only. It counts coincidences with the original flight label and injected second even under an invalid motion model. Reversal uses the actual frame mask. The late test shifts the trajectories by two hours. Residual interpolation support can still make that test nonempty.

{controls}

## Every recording

Each row represents 61 clock errors and 5,017,311 five-way sets. “Supported clocks” counts injected errors with any support on the paired path. The three percentages require both labels. Gained and lost compare interval against pitch. The last two columns count all exact-agreement answers with and without the paired flight.

{by_clip}

<details>
<summary>All 61 clock errors across the 40 recordings</summary>

Each row has 3,290,040 sets. Negative errors make the supplied time early. Gains and losses compare interval against pitch, holding the sound, clock and competing paths fixed.

{by_shift}

</details>

## Reproduce

Run `python3 -S tools/check_tournament.py` in the scorer or reproduction tree. This recomputes every count from redacted ranks, verifies their frozen input digests and cross-checks the interactive grid. Rebuilding the measurements from recordings is a separate [offline step](reproduction.md). Source recordings, paths, identifiers, nominal times and coordinates stay outside this package. A time recovered here is relative to a published convention. Unknown recorder bias, source drift, unobserved aircraft and the selection of these recordings remain open limitations.
"""

def runtime_page(t):
    a,b=t
    n=a['measurements']
    assert a['measurements']==b['measurements']==320
    assert a['unique']==b['unique']==132
    engine=a['machine']
    def ms(q):
        return f'{q:,.2f}'
    def sec(q):
        return f'{q/1000:,.3f}'
    def wall(q):
        return q['queries']['indexed']['elapsed'][2]+q['build']['elapsed'][2]
    def totals(q,key):
        orig=q['queries']['scan'][key][2]
        after=q['queries']['indexed'][key][2]
        build=q['build'][key][2]
        return [sec(orig),sec(after),sec(build),sec(after+build),
                f"{q['speed'][key][0]:.2f}×",f"{q['speed'][key][1]:.2f}×"]
    overview=table(['Run','Measure','Scan (s)','Indexed (s)','Setup (s)','Indexed + setup (s)','Warm ratio','With setup'],[
        [j,title,*totals(q,k)] for j,q in enumerate(t,1) for k,title in [('elapsed','Elapsed'),('cpu','CPU')]])
    queries=table(['Run','Field or group','Scan median','Scan P90','Indexed median','Indexed P90'],[
        [j,field,*[ms(v) for mode in ('scan','indexed') for v in sample[mode]['elapsed'][:2]]]
        for j,q in enumerate(t,1) for field,sample in [('All',q['queries']),('Callsign',q['by_field']['call']),
            ('ICAO address',q['by_field']['hex']),('Registration',q['by_field']['reg']),('Type',q['by_field']['model'])]])
    assert all(x['bytes']==y['bytes'] and x['segments']==y['segments'] for x,y in zip(a['frames'],b['frames'],strict=True))
    regions=table(['Window','Segments','Bytes read','Calls','First A','Repeat A','First B','Repeat B','Joins / gaps'],[
        [label+(' (sampled)' if f['sampled'] else ''),f"{f['segments']:,}",f"{f['bytes']:,}",f"{f['reads']:,}",
         ms(f['first']),ms(f['repeat']),ms(g['first']),ms(g['repeat']),f"{f['brackets']:,} / {f['breaks']:,}"]
        for label,f,g in zip(['North America','Europe','East Asia','Date line'],a['frames'],b['frames'],strict=True)])
    matches=table(['Run','Operation','Elapsed median','Elapsed P90','CPU median','CPU P90'],[
        [j,label,*[ms(x) for name in ('elapsed','cpu') for x in q['solve'][k][name][:2]]] for j,q in enumerate(t,1)
        for k,label in [('extract','Extract first pitch'),('first','Rank first pass'),('second','Rank crossing pass'),('combine','Combine')]])
    loads=' and '.join(f"{q['load'][0][0]} → {q['load'][1][0]}" for q in t)
    return f"""# Archive search, playback and audio timing

[Workload](runtime-design.md) · [Both raw timing tables](../results/performance.json) · [Harness]({REPO}tools/benchmark.cjs) · [Recount]({REPO}tools/check_performance.py)

Two runs used the complete [15 December 2026 UTC archive](data.md#full-day-checks). Each query returned exactly the same ordered results as the prior scan. With the new search structure built from scratch, 320 searches took **{sec(wall(a))} s** and **{sec(wall(b))} s**, down from {sec(a['queries']['scan']['elapsed'][2])} s and {sec(b['queries']['scan']['elapsed'][2])} s. This comparison starts after opening the archive directory.

## What was timed

The test uses the shipped JavaScript reader in Node {engine['runtime']} on an {engine['cpu']} with {engine['processors']} logical processors and {engine['ramGiB']} GiB RAM, macOS on {engine['arch']}. It measures a single machine under exceptionally heavy load. The one-minute system load at the beginning and end of each run was {loads}. Elapsed time includes pauses while the process waited to run. CPU time counts work by the process. Both vary. Two runs cannot predict a browser's latency on another device.

The previous code scanned 105,551 service segments and sorted matches. The new code builds a compact prefix index in memory and checks the same four fields. The benchmark uses {n//2} inputs and repeats them in reverse order, with {a['unique']} distinct query strings. It alternates which implementation runs first and warms both on separate input. Every timed query has at least one match. Empty, missing, duplicate and case-sensitive cases have separate correctness tests. Actual queries and results stay local.

{overview}

“Setup” is the first lookup, which builds the index. “Warm ratio” divides the scan total by the indexed total. “With setup” includes one setup per {n} searches. The working typed arrays account for {a['index_bytes']:,} bytes. Full application memory also includes objects, strings, cached tracks and runtime overhead. This speedup applies only to this query mix. With few queries the setup cost can dominate.

### Elapsed milliseconds per query

P90 is the smallest observed time at or above the 90th percentile by rank. Each field contributes 80 timed lookups per run. A field labels where the query string came from. Each lookup searches **all four** fields.

{queries}

## Indexed playback

The local file has 935,569,270 bytes and contains 46,716,427 retained reports. Opening the directory used three reads and {a['directory_bytes']:,} bytes, taking {sec(a['open_ms'])} s and {sec(b['open_ms'])} s. No map tiles or traffic downloads enter these timings. File system cache state was uncontrolled.

The first view of a dense window took up to {sec(max(x['first'] for q in t for x in q['frames']))} s on this system. Every immediate repeat returned identical data with **zero additional file reads**. The table gives elapsed milliseconds. Counts of permitted joins and gaps refer to one complete checked flight per view. A sampled window has a display limit.

{regions}

The flight position at each selected time matched its full-track reconstruction exactly. Each run checked 2,023 joinable intervals and six gaps at their midpoints. Deliberately changing a directory byte caused a checksum rejection.

## Numerical sound matching

These timings use generated 42-second audio. They include the actual search on previously extracted pitch, with one warmup and five measured iterations. P90 therefore equals the slowest measured iteration. The second pitch trace is prepared outside the timer. The app can display a bundled simulation quickly because its checked weights are already available. **Recalculate** invokes the numerical solver.

{matches}

Each first pass returned two regions covering 8.3984375 km² in total, with a start interval from −28 to +28 seconds. Combining the crossing pass reduced that to 0.390625 km² and +6 to +8 seconds. The generating cell and second had joint support. A constant tone was rejected. These are output checks on a simulation. Faster archive search does not imply faster sound fitting or better field accuracy.

## Repeat on your computer

In the reproduction tree use Node 22 or later and Python 3.12. The last command requires the [same complete archive](reproduction.md). The harness writes a fresh measurement to standard output. Diagnostics go to standard error. It never overwrites the two published timings.

```sh
python3 -S tools/check_performance.py
node tests/search.cjs
node tools/benchmark.cjs
node tools/benchmark.cjs .local/data/2026-12-15.sky
```
"""

def chart(data):
    """Two views of the same joint outcome. SVG is built from public ranks."""
    from math import comb
    five=data['sizes']['5']
    def text(x,y,words,size=20,color='#bfd0db',weight=450,align='start'):
        return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                f'text-anchor="{align}" fill="{color}" stroke="{color}" '
                f'stroke-width="{round(size*(.023 if weight>=550 else .009),2)}">{escape(str(words))}</text>')
    def rect(x,y,w,h,colour):
        return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{colour}"/>'
    mint,gold,white='#8be8ce','#ffca82','#f3f9fc'
    svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630" role="img" aria-labelledby="title desc">',
         '<title id="title">Which flight made that sound?</title>',
         '<desc id="desc">Five candidates per comparison at a known receiver. Directional spectrum alignment recovered flight and clock within two seconds in 55.51% of sets. Pitch alone recovered 53.36%. Winners depend on individual clips. The chart at right shows the contribution of each recording across all 61 shifts.</desc>',
         rect(0,0,1200,630,'#0e171f'),'<g font-family="Public Sans, Helvetica, Arial, sans-serif">',
         '<g stroke="#8be8ce" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round" fill="none" transform="translate(51,37) scale(1.12)">',
         '<path d="M3 20h6l5-10 7 20 5-10h4M3 28h6l4-8m10-4 4-8h9l-6 4"/></g>',
         text(110,68,'Skyharmonic',29,white,620),
         text(1144,67,'RECORDING BENCHMARK    /    01',17,mint,600,'end'),
         rect(56,96,1088,1,'#384c5b'),text(55,166,'Which flight made that sound?',52,white,620),
         text(57,209,'40 recordings across 6 days. Five candidates per test at a known position.',24),
         text(57,276,'Right flight and time within 2 s',23,white,600),
         text(656,276,'Every recording at 61 clock errors',23,white,600)]
    for i,(title,share,c) in enumerate([
            ('Spectrum direction',five['scores']['direction'][2]/five['tests'],mint),
            ('Pitch only',five['scores']['pitch'][2]/five['tests'],gold),
            ('Time support',five['scores']['support'][2]/five['tests'],'#83a6c1'),
            ('Uniform guess',299/18605,'#83a6c1')]):
        y=321+57*i
        svg.extend([text(57,y,title,19,white),rect(259,y-13,240,12,'#243541'),
                    rect(259,y-13,round(240*share/.60,2),12,c),text(596,y,pc(share,1),21,c,620,'end')])
    tones=['#263746','#376566','#469884','#65c7aa','#95f4d3']
    for i,row in enumerate(data['matrix']['direction']):
        for j,value in enumerate(row):
            x,y=656+j*8,303+i*5
            f=comb(value%40,4)/82251 if value>=40 else 0
            c=tones[min(4,int(f*5))] if value>=0 else '#5b4d42'
            svg.append(rect(x,y,8,4,c))
    svg.extend([text(656,533,'−30 s',17),text(900,533,'0',17,align='middle'),
                text(1144,533,'+30 s',17,align='end'),text(56,535,'Without Z01, pitch beats spectrum direction.',18,gold),
                rect(56,560,1088,1,'#384c5b'),
                text(56,598,'200,692,440 rival sets reuse the same 40 sounds.',18,white,520),
                text(1144,598,'Brighter rows mean more correct sets. Brown marks gaps.',17,'#bfd0db',450,'end'),
                '</g></svg>'])
    return '\n'.join(svg)+'\n'

def error_text(e):
    return f"{e['centimetres']/100:.2f} m / {e['milliseconds']/1000:.3f} s"


def performance_rows(d,turn=False):
    names={'grid':'Grid point','ridge':'Local pitch','phase':'Local + phase'}
    if turn:names['curve']='Smoother path'
    rows=[]
    for key,title in names.items():
        q=d['scores'][key]
        def show(v,den):
            return '—' if v is None else f'{v/den:,.3f}'.rstrip('0').rstrip('.')
        rows.append([title,*[show(v,100) for v in q['centimetres']],
                     *[show(v,1000) for v in q['milliseconds']],f"{q['inside']} / {d['answered']}"])
    return table(['Estimator','Median (m)','P90 (m)','Median (s)','P90 (s)','Joint hits'],rows)


def win_table(d):
    def counts(v):
        return ' / '.join(map(str,v))
    names={'grid_ridge':'Pitch over grid','grid_phase':'Phase over grid',
           'ridge_phase':'Phase over pitch','phase_curve':'Smoother paths over phase'}
    return table(['Compare','Location W / T / L','Time W / T / L'],[
        [names[k],counts(v['centimetres']),counts(v['milliseconds'])] for k,v in d['paired'].items()])


def per_case(rows,turn=False):
    labels=['Case','Decision','Correct paths','Grid','Pitch','Phase','Smooth' if turn else 'Cell / time / pair',
            'Removed','Swapped','4 s slip' if turn else 'Late']
    data=[]
    def state(r):
        return {'answer':'Answer','first':'First','second':'Second','conflict':'Conflict'}[r['decision']]
    for row in rows:
        v=[row['seed'],state(row)]
        if row['decision']=='answer':
            source=row['errors'] if turn else dict(grid=row['grid'],ridge=row['ridge']['error'],phase=row['phase']['error'])
            v+=['Both' if row['assignment'] else 'Wrong',*[error_text(source[k]) for k in ['grid','ridge','phase']]]
            v+=[error_text(source['curve']) if turn else ' / '.join('Y' if z else 'N' for z in row['support'])]
        else:v+=['—']*5
        v.extend(state(row['controls'][k]) for k in ['removed','swapped','slip' if turn else 'late'])
        data.append(v)
    return table(labels,data)


def refinement_page(report):
    record=json.loads((ROOT/'results/refinement.json').read_bytes())
    blocks=[]
    for stress,group in enumerate(('stable','perturbed')):
        q=report[group]
        rows=[r for r in record['rows'] if r['stress']==bool(stress)]
        d=q['decisions']
        phase=q['scores']['phase']
        observations=table(['Condition','Fits','Fails','Outside limits'],[
            [label,*changes] for label,changes in zip(
                ['−0.25 s','+0.25 s','−1 m/s','+1 m/s'],phase['changes'],strict=True)])
        bad=table(['Control','Second matched','Combined answers','Fit attempted','Adjustment kept'],[
            [label,*[q['controls'][key][v] for v in ('second_matched','answer','compared','adjusted')]]
            for label,key in [('Remove generating flight','removed'),('Swap second sound','swapped'),('Shift two hours','late')]])
        title='Perturbed paths and changing pitch' if stress else 'Stable pitch and accurate reports'
        counts=', '.join(map(str,phase['phase']))
        blocks.append(f"""## {title}

{q['answered']} of 24 cases yielded a combined answer. {d['first']} failed on the first pass, {d['second']} on the second and {d['conflict']} at combination. The selected paths were both correct in {q['both_paths']} answers. More than one region remained in {q['multiple']}. These counts apply to all three estimators.

{performance_rows(q)}

{win_table(q)}

Wins, ties and losses use the same answered pairs. Both pitch-only and phase-enabled fits kept the grid point as a fallback. Phase changed the measurement on zero, one or two passes in {counts} answered cases respectively. The phase-enabled fit kept {phase['kept']} proposals. {phase['edge']} touched a search limit. Its median movement was {phase['move'][0]/100:g} m and {phase['shift'][0]/1000:g} s.

The original 90% area contained the generating cell in {q['support'][0]} cases. The time interval contained the closest whole second in {q['support'][1]}. The cell and second had simultaneous nonzero weight in {q['support'][2]}. The local fit never updates those sets.

### Perturb the fit

The median fraction of the clock derivative left after projection away from the position and speed derivatives was {phase['local'][0]/10:g}%. A small fraction indicates that moving other parameters can mimic much of a clock change locally. Each row below changes one parameter group without moving the proposed point. Speeds move together. A step outside the declared model domain was skipped.

{observations}

### Negative controls

Each row contains 24 attempts. Every combined answer in a control is false. Fitting happens only after an answer. A kept adjustment therefore cannot resolve a false association.

{bad}

<details>
<summary>All 24 {group} cases</summary>

{per_case(rows)}

</details>""")
    return f"""# Fitting between positions and seconds

[Try the two-pass example]({HOME}#refine) · [Design](refinement-design.md) · [Scored decisions](../results/refinement.json) · [Recount]({REPO}tools/check_refinement.py)

The main comparison uses the 24 **perturbed** simulations. Twenty returned a common region. Median horizontal error on these same answers fell from **66.88 m** to **34.365 m**. The 90th percentile fell from 147.85 m to 88.41 m. Median clock error fell from 0.390 s to 0.175 s. Five point estimates moved farther from truth. All twenty already met the joint target before adjustment.

The pitch-only continuous fit gave a lower median horizontal error than the phase-enabled method on that group. Phase had a smaller P90 and improved 14 of the 20 locations relative to pitch-only. A low median on the stable signals does not establish a field accuracy level. **Five swapped pairs in each condition still gave an answer.**

## What was fixed before scoring

The 24 generated flight geometries each appear twice. They are paired conditions. The second condition introduces pitch motion and errors in reported position, altitude and time. Neither estimator gets a true path index. Each pass has a distractor at the same altitude. The clock and position lie between grid samples. The four development seeds are excluded.

The joint grid retains alternative positions and seconds. For its first displayed region the app selects one supported probe, one whole second and the best fitting flight and speed per pass at that probe. It then tries movements of at most one cell along each axis and two seconds in time. The paths stay fixed. A separate effective sound speed on each pass can move between 333 and 347 m/s. Every original sample must still fit under both numerical implementations. The [method](refinement-design.md) describes how phase is screened and why a lower residual can be misleading.

The local process saved all predictions before it read the scoring keys. The seal was `{record['seal']}`. This provides reproducibility with generated examples. There was no independent custodian. Errors in the public table round up to centimetres and milliseconds. P90 uses the nearest rank. Joint hits require a position within 250 m **and** a start within two seconds.

“First” and “Second” in the individual tables indicate a refusal by that pass. “Conflict” indicates a refusal after combining two fits. Each error pair gives metres and seconds. Cell, time and pair refer to the original grid. Every negative case counts in the control denominator even if no adjustment was possible.

{blocks[1]}

{blocks[0]}

## Reproduce

```sh
python3 -S tools/check_refinement.py
node tests/refinement.cjs
node tools/refinement.cjs
```

The first command recomputes counts from anonymous outcomes. The last repeats synthesis, ranking, controls, the prediction seal and the error table. These simulations require no traffic or recording downloads. Field sessions remain unrun.
"""


def turning_page(q):
    record=json.loads((ROOT/'results/turning.json').read_bytes())
    intervals=table(['Condition','Second matched','Common answer','Phase step kept','Smooth step kept'],[
        [label,v['second_matched'],v['answer'],v['kept'][1],v['kept'][2]] for label,v in
        (('Removal',q['controls']['removed']),('Swap',q['controls']['swapped']),('Four-second fault',q['controls']['slip']))])
    return f"""# What changes when the aircraft turns?

[Follow a turning aircraft]({HOME}#turning) · [Try a clock fault]({HOME}#clock-fault) · [Fixed design](turning-design.md) · [Complete error table](../results/turning.json)

**Sixteen of 24 unfamiliar simulated pairs returned an answer.** On those same pairs, median error was 103.785 m at the grid point, 76.605 m after the local phase fit and 54.155 m after trying a smoother trajectory. One first pass and seven second passes failed. All 16 answered pairs used the generating paths. No method changed a decision.

{performance_rows(q,True)}

The main comparison was phase versus grid. The median and nearest-rank P90 both fell for horizontal and clock error, with 12 improved cases and four regressions in each measure. Wins need not occur on the same cases. The separate smoother fit passed the stated location test against phase. Although both its clock summaries improved, it **did not** pass the clock test. There were as many regressions as improvements.

{win_table(q)}

W, T and L count wins, ties and losses for the first named method in each comparison row. The clock errors are absolute. Joint hits require at most 250 m **and** two seconds of error. A refusal does not receive a distance.

## Why this is harder

The independent signal generator evaluates sound at emission time along a continuous circular arc with nonzero climb or descent. It solves the arrival equation by Newton iteration and checks regularly spaced samples by time bisection. The source pitch drifts, and the reports include errors in position, altitude and time. The solver receives sparse reports every three to seven seconds, plus another flight with identical report times and altitude history. It receives no engine pitch or path assignment.

A straight segment can introduce a jump in modelled velocity at a turn. The optional comparison joins adjacent positions with a cubic Hermite curve using neighbouring slopes. It preserves the reports and gaps. It evaluates the curve at intervals of at most half a second and repeats the local fit. The original straight segments must still pass the raw pitch tests. The probability grid stays unchanged. The [design](turning-design.md) fixes movement limits, speed bounds and fallback rules.

Changes of model moved the local phase point a median of {q['move'][0]/100:g} m and {q['shift'][0]/1000:g} s. {q['edge']} phase estimates reached a search limit. Full trajectories, fitted source tones and repeated measurements from the same recording are dependent. These 24 generated examples are a robustness test, without measured field coverage.

## Negative controls

{intervals}

Every control had 24 attempts. The removal and audio swap produced no common answer in this cohort. **Eight wrong clocks still produced an answer**, and the smoother fit accepted adjustments to all eight. The timing fault changes the second flight by four seconds while keeping its motion plausible. A strong fit is insufficient to recover the actual clock.

## Try all three outcomes

Choose **New simulation**, enter one of the first three consecutive test numbers and select **Turn and climb or descend**. The first case, 8201, gets worse with smoothing. Case 8202 declines. Case 8203 improves. Switch to the four-second fault to change only the trajectory timing. The starter results are precomputed for speed. Choose **Recalculate all** to run the same solver locally. Other numbers generate new pairs with the same design.

## Every simulated trial

Both entries in an error pair are absolute. “First” or “Second” identifies the first pass that did not qualify. “Conflict” means the separate fits could not be combined. Every “Answer” in the final three columns is wrong.

{per_case(record['rows'],True)}

## Reproduce

The baseline seal was `{record['seal']}`. The scoring process verified this ordered commitment before reading the generated keys. It was held locally, with no independent custodian.

```sh
python3 -S tools/check_turning.py
node tests/turning.cjs
node tools/turning-examples.cjs
node tools/turning.cjs
```

The last command recreates every generated waveform, negative control and sealed prediction. Results seeking a real recorder must be evaluated separately under the [field protocol](protocol/field.md).
"""



def unheard_page(report):
    control_names={'intact':'Original','swapped':'Swap','removed':'Removal','slip':'4 s fault','late':'Two hours late'}
    headings={'stable':'Stable','perturbed':'Perturbed','turning':'Turning'}
    data={}
    for key in ('turning','refinement'):
        source=json.loads((ROOT/f'results/unheard-{key}.json').read_bytes())
        if key=='turning':data['turning']=source['rows']
        else:data.update(stable=source['rows'][::2],perturbed=source['rows'][1::2])
    signals,controls,clocks=[],[],[]
    def unit(x):return '—' if x is None else f'{x:.3f}'
    for label,conditions in report.items():
        v=conditions['intact']
        signals.append([headings[label],v['observed']['graded'],*[unit(v['scores'][k]) for k in ('flat','traffic','place','clock','both')],
                        str(v['band']['both'])+' / '+str(v['pairs']),pc(v['band']['both'],v['pairs'])])
        for k in control_names:
            if k not in conditions:continue
            r=conditions[k]
            p=r['observed']
            counts=' / '.join(map(str,r['paired']))
            controls.append([headings[label],control_names[k],p['graded'],p['anchor'],p['paths'],p['trace'],
                             unit(r['mean_gain']),unit(r['median_gain']),counts,r['answered'],r['stronger_answers']])
            clocks.append([headings[label],control_names[k],r['checks'],r['incompatible'],r['zero'],
                           r['target'] if r['target'] is not None else '—',r['exact'] if r['exact'] is not None else '—',
                           r['flagged_answers']])
    accuracy=table(['Family','Scored','No change','Traffic','Place','Time','Both','Band hits','Inside'],signals)
    cases=table(['Family','Test','Scored','Training','Paths','Pitch','Mean gain','Median gain','W / T / L','Answers','With gain'],controls)
    clock_table=table(['Family','Test','Compared','Apart','Zero in set','True in set','Exact mode','Flagged answers'],clocks)
    ledgers=[]
    for group in ('turning','perturbed','stable'):
        entries=[]
        last='slip' if group=='turning' else 'late'
        for r in data[group]:
            q=r['grades']['intact']
            def show(key):
                row=r['grades'][key]
                loss=row.get('scores')
                return (unit((loss[0]-loss[3])/1e6) if loss else row['status'])+(' *' if row['decision']=='answer' else '')
            c=q.get('clocks')
            support='—' if not c else f"{c['count']} / "+('yes' if c['zero'] else 'no')
            entries.append([r['seed'],q['decision'],q.get('pairs') if q.get('pairs') is not None else '—',support,
                            *[show(k) for k in ('intact','removed','swapped',last)]])
        tab=table(['Case','Decision','Pairs','Offsets / zero','Original','Removed','Swap',control_names[last]],entries)
        ledgers.append(f'<details>\n<summary>{headings[group]} · all 24 scheduled cases</summary>\n\n{tab}\n\n</details>')
    return f"""# Can one pass predict an unheard one?

[Try the experiment]({HOME}#unheard) · [Design](unheard-design.md) · [Straight-flight ledger](../results/unheard-refinement.json) · [Turning-flight ledger](../results/unheard-turning.json)

**A closer prediction was common even for the wrong sound.** In the turning simulations, the joint forecast beat traffic alone on 21 of 23 measured second passes. After replacing the second sound with the next scene’s audio, it still won on 21 of 23. All eight false answers under a four-second clock fault also had a better forecast. A score improvement cannot validate the shared recorder.

## What the forecast knows

The estimator gets a grid from the first pass, the length of the second window and all its available paths. The held pitch, successful paths and combined solution stay outside the forecast worker. It predicts 17 changes over six seconds on these 36-second clips, using 256 samples, three sound speeds and each candidate path. Only curves that cover the window enter the ensemble. Every first-pass forecast and its swapped-audio counterpart had the same digest.

An unknown constant source tone cancels in the frequency ratio between two instants. We turn that ratio into a percentage change and compare it with the held pitch measurements. The continuous ranked probability score rewards a distribution that is concentrated near the measurement. Lower is better. A single-valued forecast gets its absolute error. We average the scores of the available pairs, requiring at least nine, then give each case equal weight.

{accuracy}

The 80% band covers the middle of a distribution of predictions, conditional on model assumptions. Actual coverage was only {pc(166,391)} in the turning cases. The 391 observations belong to overlapping intervals in 23 sounds. They are not separate trials. The estimated place carried most of the reduction in mean score here. The second-window selection can itself reflect the audio in a field workflow.

## Keep the failures in the denominator

There are 24 attempts per row. Training, Paths and Pitch count unavailable tests due to a missing first fit, missing complete paths or insufficient observations, respectively. Gain is the traffic-only score minus the joint score in percentage points. W / T / L counts gains, ties and losses among graded windows. Answers is the count returned by the original joint location search. With gain counts those answers with a positive prediction gain.

{cases}

The original location search can abstain when this forecast test is still possible. The second-pass pitch can be observed without the location solver accepting the pass. Conversely, no grade is possible for a two-hour shift with no usable paths.

## Time disagreement

For each spatial probe, multiply its weights in the two passes for every combination of start seconds. Add these products by clock difference. This gives 121 possible differences from −60 through +60 seconds, including zero. Normalize only when the passes have spatial support in common. Keep enough high-weight differences to cover 90%, retaining ties and gaps.

{clock_table}

Compared counts cases with a shared spatial probe. Apart means both single-pass grids exist but have no common spatial support. The other cases lack at least one individual fit. True and Exact apply only where there is a defined clock target. The last column counts combined answers with zero outside the retained differences.

On the four-second fault, 15 of 16 comparable sets included the required correction. Only five had that exact mode, and three modes pointed the wrong way. Among the eight accepted bad clocks the warning flagged two. It also flagged one of the 16 accepted intact turning pairs. The app never applies a correction automatically.

## Every case

Numbers in the final columns give forecast gain. An asterisk marks a combined location answer. Offsets lists the number of retained differences and whether zero was retained on the intact pair. The stable and perturbed rows share simulated geometry.

{chr(10).join(ledgers)}

## Reproduce

```sh
python3 -S tools/check_unheard.py
node tests/unheard.cjs
node tools/unheard.cjs refinement
node tools/unheard.cjs turning
```

The last two commands regenerate all 72 pairs and their 216 controls, recompute the original prediction manifests and check the separately fixed distributions. They require no original recording or live data. [The assignment test](specificity-check.md) asks whether either score can distinguish the correct sound from one that happens to be easy to predict.
"""


def share_counts(x):
    return pc(x[0]+x[1]/2,sum(x))


def specific_page(report):
    panels=[]
    for k,q in report.items():
        methods=q['methods']
        def row(key,label):
            m=methods[key]
            v=m['all']
            per=m['permutation']
            rates=[(r[0]+r[1]/2)/sum(r) for r in m['omit']]
            return [label,*v,share_counts(v),share_counts(m['disjoint']),
                    pc(min(rates),1)+'–'+pc(max(rates),1),
                    sum(z==[1,1] for z in m['row_ranks']),sum(z==[1,1] for z in m['col_ranks'])]
        values=table(['Score','Correct','Tie','Wrong','All','Disjoint','Drop one case','Sound first','Forecast first'],[
            row('marginal','Interval gain'),row('coherent','Whole-curve gain'),
            row('absolute','Interval score'),row('log','Curve score')])
        alternative=table(['Score','Paired mean minus random','SD of random mean'],[
            [key,f"{m['permutation']['difference']:.4f}",f"{m['permutation']['sd_mean']:.4f}"] for key,m in methods.items()])
        record=json.loads((ROOT/f'results/specificity-{k}.json').read_bytes())
        per_case=[]
        for r in record['rows']:
            if r['status']!='graded':
                per_case.append([r['seed'],r['status'],'—','—','—','—','—'])
                continue
            ix=q['seeds'].index(r['seed'])
            sm,sc=[methods[name]['per_case'][ix] for name in ('marginal','coherent')]
            per_case.append([r['seed'],r['status'],share_counts(sm),share_counts(sc),r['count'],r['peak'],
                             methods['coherent']['row_ranks'][ix][0]])
        details=table(['Case','Outcome','Intervals','Whole curves','Rotations ≥ original','Top rotation','Rank of sound'],per_case)
        title='New cases' if k=='new' else 'Discovery cases'
        inequality='passes' if q['consistent'] else 'does not pass'
        sign=f"{q['gains']:+g}"
        panels.append(f"""## {title}

{q['n']} of 24 cases supplied both a usable first grid and 17 measured changes. That yields {q['pairs']} different pairs, including {q['fixed']} disjoint pairs from the original consecutive roster. Whole-curve gain had {sign} correct assignments relative to interval gain. It {inequality} the planned check of a positive change overall and after removing each individual case. The net changes after exclusion ranged from {q['drop_range'][0]:+g} to {q['drop_range'][1]:+g} pairs.

{values}

The last two columns count strict first-place retrievals out of {q['n']} eligible cases. One ranks the correct sound within a row of candidate sounds. The other ranks the correct forecast for one fixed sound. They are harder than deciding between two assignments. Even a good pairwise result need not identify a unique source.

{alternative}

The second table uses the exact mean and standard deviation of the average for random bijections. Units vary by row. Marginal and absolute are in pitch-change percentage points, coherent and log in natural logarithms of model support. These are diagnostics against relabelling. No population uncertainty is inferred.

<details>
<summary>All 24 scheduled cases and the timing control</summary>

{details}

Only {q['strict']} cases put their true timing strictly ahead of all 16 nonzero rotations of that same sequence. Each row percentage uses all other eligible cases once. A rotation can disrupt the measured sequence in a physically impossible way. It cannot measure the probability that two clips have a common recorder.

</details>

[Every crossed score](../results/specificity-{k}.json) · Forecast seal `{record['seal']}`""")
    fresh=report['new']
    a,b=[share_counts(fresh['methods'][k]['all']) for k in ('marginal','coherent')]
    return f"""# Can the forecast recognize its own sound?

[Swap two simulated sounds]({HOME}explorer.html#exchange) · [Fixed comparison](specificity-design.md) · [Earlier forecast results](unheard-check.md)

On the new cohort the whole-curve gain chose the correct assignment in **{b}** of scorable pairs. The separate-interval gain chose correctly in **{a}**. A fair coin gets 50% in expectation. Scores are conditional on the usable forecasts. Six first passes had no fit. With no reuse of sounds, both gain scores chose five of the six pairs correctly. The direct log-support score was stronger on this cohort. It was a secondary comparison. These are simulated associations, with no measured location accuracy on physical recording sites.

## A test that cancels generic advantages

Some sounds are easier to predict even with unrelated traffic. Choose two cases A and B and make forecasts without using either second sound. Score each forecast against both sounds. Add the two correct scores, then subtract the sum under the swapped assignment. A positive margin selects the original assignment. A tie gets half a point.

For example, giving sound A an extra point everywhere adds one point to each total. The same holds for any fixed forecast advantage. Both cancel. The remaining comparison asks which forecast prefers which sound. This step uses a labelled simulation to measure discrimination. It does not identify an individual or a recording site.

A small example shows what separate distributions can miss. One model offers a pitch drop of 5% followed by 20%, or the reverse, with equal weight. Another offers two 5% drops or two 20% drops, again with equal weight. Both intervals have identical individual distributions. Only the first model offers a 5% drop followed by a 20% drop.

The earlier forecast scores each of 17 intervals separately. The new calculation requires the same flight, place, clock and sound speed to generate all changes on a curve. A curve receives the exponential of minus twice its mean squared log-ratio error divided by 0.022². We average these weights over all complete curves before taking a logarithm. This preserves dependence across the curve. The scale is a heuristic. Neighbouring pitch changes overlap.

**Interval gain** subtracts the joint interval loss from traffic-only loss. **Whole-curve gain** subtracts traffic log support from joint log support. The two additional comparisons use the negative joint interval loss and the joint log support directly. Higher is better for every row. Scores are stored to six decimal places, then compared as integers. The primary comparison was set before generating the new cohort.

{panels[1]}

{panels[0]}

## How the comparison was checked

The discovery cohort reused the earlier [turning trajectories](turning-check.md). Every eligible original score and cyclic swap was checked against the earlier result. The second cohort uses the same generator family with 24 new seeds. All forecasts in a group were fixed before grading any of its second sounds. Material is deterministic and local, with no external preregistration or independent custodian.

The random-assignment calculation subtracts each row and column average from a score and adds the grand average once. For n cases, summing the squared residuals and dividing by n − 1 gives the exact variance of a randomly assigned total. Divide by n² for the variance of its mean. The test enumerates all permutations through seven rows on small fixtures. This avoids treating every overlapping pair as independent.

```sh
python3 -S tools/check_specificity.py
python3 -S -m unittest tests.test_specificity
node tests/specificity.cjs
node tools/specificity.cjs
```

The browser's original estimate, alternative regions and no-match decisions remain unchanged. Review the [field requirements](protocol/field.md) before applying any experimental result.
"""


def overview(t,p,r,comparison,clocks):
    q=t['sizes']['5']
    cross=comparison['new']
    contrast=cross['methods']
    v=r['perturbed']
    assert q['tests']==200692440 and v['answered']==20
    candidates=table(['Rule','Paired flight','Also within two seconds'],[
        [label,rate(q,key,1),rate(q,key)] for key,label in LABELS.items()]+[['Uniform guess','20.00%',pc(299,18605)]])
    speeds=table(['Run','Old scan','Index setup','320 indexed searches','Ratio with setup','CPU ratio with setup'],[
        [j,f"{d['queries']['scan']['elapsed'][2]/1000:.2f} s",f"{d['build']['elapsed'][2]/1000:.2f} s",
         f"{d['queries']['indexed']['elapsed'][2]/1000:.2f} s",f"{d['speed']['elapsed'][1]:.2f}×",f"{d['speed']['cpu'][1]:.2f}×"]
        for j,d in enumerate(p,1)])
    return f"""# Skyharmonic benchmarks

[Inspect the 40 recordings]({HOME}explorer.html#benchmarks) · [Try a hidden pass]({HOME}#unheard) · [Compare two position estimates]({HOME}#refine) · [Read the manuscript](output/pdf/Skyharmonic.pdf)

**Sound helps distinguish competing flights. A small area can still be wrong.** The recording benchmark supplies the receiver position. The location tests use simulated receivers. There is no measured field accuracy.

## 1. What sound adds at a known receiver

[![Spectrum direction recovered flight and time in 55.51% of comparisons. Omitting one clip reverses its lead over pitch.](docs/assets/benchmarks.png)]({HOME}explorer.html#benchmarks)

Each recording competes against every group of four other paths and each integer clock error from −30 to +30 seconds. The correct flight is present. The first column requires a supported clock. The second requires a start estimate within two seconds of the injected correction. The uniform baseline makes a single guess before any support test.

{candidates}

- **The denominator matters.** There are {q['tests']:,} comparisons, generated from 40 selected flyovers on six days. Repetition tests sensitivity to which rivals compete. It adds no independent recordings.
- **One clip can flip the result.** Spectrum direction led pitch by {delta(diff(q,'direction'),q['tests'])} percentage points for flight and clock. Drop recording Z01 and pitch leads by 0.23 points. The planned combined interval score improved on only one day.
- **Agreement can mislead.** Even requiring three rules to agree on the same flight and second gave {q['exact'][2]:,} false answers after removal, {pc(q['exact'][2],q['tests'])} of sets. The [held-day model](docs/learning-check.md) declined every voluntary comparison. Removing omission training led to 1,576 false answers.

[Every clock and day, including negative controls](docs/tournament-check.md) · [Separate sampled experiment](docs/clock-check.md) · [Published Doppler and AircraftWitness comparisons](docs/archive-results.md) · [Machine-readable ranks](results/tournament.json)

## 2. Where and when in simulation

In 24 new **perturbed straight-flight simulations**, the matcher answered 20 times. On those same 20 answers the local phase estimate moved closer in 15 and farther away in five. Two conditions reuse the same geometry. The other condition, with stable pitch and accurate reports, produced 22 answers. None of these pairs is a field trial.

{performance_rows(v)}

Errors are conditional on a combined answer. P90 is the empirical 90th percentile. Joint hits require at most 250 m and two seconds of error. The instrument can already meet that joint threshold on all 20 of these answered cases before adjustment. **Five of 24 swapped pairs also produced answers.** The phase step kept the grid's answer and every alternative region intact.

[All 48 cases and 144 controls](docs/refinement-check.md) · [Error ledger](results/refinement.json) · [Fit an example]({HOME}#refine)

### New flight paths and clock errors

An independent generator adds turns, climb or descent, pitch drift and noisy reports. Sixteen of 24 pairs gave an answer. Their median errors were **103.8 m on the grid, 76.6 m after local fitting and 54.2 m after smoothing the flight paths**. The corresponding 90th percentiles were 476.5, 389.9 and 164.1 m. Smoothing worsened six positions. It did not pass the planned clock-improvement test. Eight of 24 deliberate four-second faults still gave false answers.

[Every turning case and negative control](docs/turning-check.md) · [Try the first case]({HOME}#turning) · [Change only the clock]({HOME}#clock-fault)

### Can one recording really predict the other?

Use only the first pass, the available flight paths and the duration of pass two. Freeze every predicted pitch change, then reveal the measurement. On simulated turns, the local model beat the traffic-only forecast on **21 of 23** graded cases. It also won on **21 of 23** unrelated sounds. Only 166 of 391 observed changes fell inside its central 80% band.

A stricter test exchanges two sounds between two forecasts. The totals cancel any fixed advantage for an easier sound or a broadly useful forecast. On {cross['n']} scorable cases from 24 new simulations the whole-curve gain chose the correct assignment in **{share_counts(contrast['coherent']['all'])}** of {cross['pairs']} pairs. The interval-by-interval gain achieved **{share_counts(contrast['marginal']['all'])}**. Among {cross['fixed']} disjoint pairs the rates were {share_counts(contrast['coherent']['disjoint'])} and {share_counts(contrast['marginal']['disjoint'])}. The large set reuses each sound. Guessing between two assignments gives 50% in expectation. Six first passes had no fit. When all {cross['n']} eligible sounds competed for each forecast, whole-curve gain placed the correct one strictly first only {sum(v==[1,1] for v in contrast['coherent']['row_ranks'])} times.

[Try every swap]({HOME}explorer.html#exchange) · [Forecast and clock ledger](docs/unheard-check.md) · [Scoring and case exclusions](docs/specificity-check.md)

### What survives a missing flight or sound?

Forcing a complete assignment changes the question. Whole-curve gain recovered **one of 18** correct links across the newer simulation group. Four wrong links were required in every best assignment under all 289 deletions retaining their endpoints. A three-case cycle shows why even perfect two-way tests can fail.

In the separate 40-recording archive exercise, the spectrum-direction assignment identified the correct path and clock in 698 of 2,196 maximum-budget decisions. Independent ranking made 771 joint hits on those same rows. After deleting the correct flight in 2,440 repeated tests at a 20-answer budget, 1,187 affected recordings received an unavoidable wrong link.

[Match the full set]({HOME}explorer.html#lineup) · [Alternative assignments](docs/lineup-check.md) · [Fixed-reference deletion tests](docs/roster-check.md)

### How much weight could one answer cover?

A 250 m disk and a two-second tolerance can be checked at every possible centre using nine lattice footprints. On 24 new virtual sites the three-pass estimator answered seven times. The grid point hit both targets in five answers, and both proposed summaries hit in all seven. A mismatched pair still supplied a false three-pass answer with a full score above 90%.

The follow-up used 48 more simulated sessions and changed the recording channel. With echoes, filtering and quantization, 12 three-pass sessions got answers and 36 did not. The grid met both targets on all 12 answers. The centre chosen for the weakest comparison hit 11. The exploratory half-weight cutoff kept 10, all hits. The original estimator remains unchanged.

Every pass may also share the same timestamp bias. At ±3 seconds, no answer can retain more than half of the original weight in its worse extreme. This is a mathematical limit under the assumed clock error.

[Check one answer]({HOME}#reach) · [Derivation](docs/reach-math.md) · [All 216 comparisons](docs/reach-check.md) · [Shared clock and altered sound](docs/reference-check.md)

{tolerance_report.overview(clocks)}

### When could a single answer cover every possibility?

An independent integer check resolved all 480 calls on a separate set of 24 generated scenes. In 348 there was no fit. In 115 the alternatives were too far apart. In 17, a common position radius of 250 m and time radius of two seconds could cover every remaining fit. Fourteen genuine covers contained their virtual recorders. **Three mismatched pairs passed the same geometry check.**

[Inspect the proof cases]({HOME}explorer.html#proofs) · [Exact method and all decisions](docs/projection-check.md) · [Listen to two indistinguishable locations]({HOME}#twins)

## 3. Which flight should the recorder wait for?

The replay used archived traffic and simulated measurements in 32 scheduled windows of 45 minutes. At six seconds of feed delay 17 windows had no usable inspection. Discarding a pass still consumed one of the three choices. Wait and CPU below are medians over all 32 windows.

| Rule | Inspected | Discarded | Answers | Wait (min) | CPU (ms) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Next pass | 86 | 75 | 0 | 11.04 | 0.18 |
| Geometry | 85 | 76 | 0 | 12.97 | 0.20 |
| Uncertainty | 85 | 77 | 0 | 12.03 | 1.16 |
| All passes, uncapped | 341 | 292 | 1 | 45.00 | 0.34 |

A common positive answer rate was unavailable. The [matched comparison](docs/choice-check.md#matched-area-wait-and-compute) therefore forces eight rankings per rule at 90% retrospective coverage and reports mean area, wait and compute separately. Those ranks include abstentions. Trying every subset of up to three usable passes in hindsight yielded four answerable windows and none within 250 m.

[Every inspection](results/choice.json) · [Change the delay]({HOME}explorer.html#choice) · [Cross all four virtual sites with every window](docs/allocation-check.md)

## 4. How fast is archive search?

**Two runs, same ordering on every query.** The complete UTC day contained 46,716,427 filtered reports and 105,551 service segments. The benchmark uses 160 inputs and then reverses the sequence. There were 132 distinct query strings. Each search checked the same ordered list of up to 40 results.

{speeds}

This is the ratio of total search times after the archive directory opens. The new index builds once per reader. Node 24.14.0 on a heavily loaded Apple M4. Ratios describe this workload only. Opening the directory took 9.36 s and 14.98 s. First reads in dense regions took up to 18.29 s. Repeating each of four windows gave identical reports with no additional file reads. Flight position agreed with full-track decoding. Six gaps and a deliberately damaged directory were detected.

[Timing distributions and memory](docs/runtime-check.md) · [Both timing runs](results/performance.json) · [Coverage and licensing](docs/data.md)

## 5. Reproduce the evidence

Use the [reproduction package](https://github.com/nazeeh111/Skyharmonic/releases/latest) or a checkout with Python 3.12 and Node 22 or newer.

```sh
python3 -S tools/verify.py --require-day
python3 -S tools/benchmark_report.py --check
node tests/search.cjs
node tests/refinement.cjs
node tests/turning.cjs
node tests/unheard.cjs
node tests/specificity.cjs
```

Use `python3 -S tools/workbench.py resume` to checkpoint the numerical experiments locally, or `python3 -S tools/workbench.py replay` to recompute them in memory. This CPU-intensive replay can take hours. The first two commands above validate the public ledgers and regenerate these tables in memory. To rerun the actual search timings, use `node tools/benchmark.cjs .local/data/2026-12-15.sky` with the [verified archive](docs/reproduction.md). To rebuild the point estimates and their original seal, run `node tools/refinement.cjs`. The [full guide](docs/reproduction.md) separates quick checks, numerical replay and access to the original licensed data.

**Field work remains open.** Zero of 12 development sessions and zero of 20 preregistered blind trials have been run. The targets of 12 accepted trials, median ≤250 m and P90 ≤1 km among accepted answers are aspirations. No recording, site coordinate, aircraft identity or private archive extract is part of this benchmark package.
"""


def pages():
    t,p,r=tournament(),performance(),refinement()
    comparison=specificity()
    clocks=tolerance_report.tolerance()
    return {'docs/tournament-check.md':tournament_page(t),'docs/runtime-check.md':runtime_page(p),
            'docs/refinement-check.md':refinement_page(r),'docs/turning-check.md':turning_page(turning()),'docs/assets/benchmarks.svg':chart(t),
            'docs/unheard-check.md':unheard_page(unheard()),'docs/specificity-check.md':specific_page(comparison),
            'docs/reach-check.md':reach_page(reach()),'docs/roster-check.md':roster_page(roster()),
            'docs/reference-check.md':reference_page(reference()),
            'docs/tolerance-check.md':tolerance_report.page(clocks),
            'docs/time-options-check.md':tolerance_report.tie_page(tolerance_report.time_options(),tolerance_report.exhibit()),
            'docs/assets/clock-check.svg':tolerance_report.figure(),
            'BENCHMARKS.md':overview(t,p,r,comparison,clocks)}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    actions=parser.add_mutually_exclusive_group()
    actions.add_argument('--write',action='store_true',help='Update generated reports in the reproduction tree')
    actions.add_argument('--check',action='store_true',help='Check generated reports without writing (default)')
    args=parser.parse_args()
    for name,data in pages().items():
        dest=ROOT/name
        if args.write:dest.write_text(data,encoding='utf-8')
        if not dest.is_file() or dest.read_bytes()!=data.encode():
            parser.exit(1,'Generated report is stale or missing. Check '+name+' in the reproduction tree.\n')
        print('Checked',name)


if __name__=='__main__':main()
