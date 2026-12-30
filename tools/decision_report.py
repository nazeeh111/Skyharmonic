"""Generate the decision checks from anonymous counts only."""
from __future__ import annotations
if __package__:
    from .check_reach import verify as reach
    from .check_reference import verify as reference,OFFSETS
    from .check_roster import verify as roster
else:
    from check_reach import verify as reach
    from check_reference import verify as reference,OFFSETS
    from check_roster import verify as roster

SITE='https://nazeeh111.github.io/Skyharmonic/'


def share(v):
    if v is None:return '—'
    if v==0:return '0%'
    if v==10**9:return '100%'
    if v<50_000:return '<0.01%'
    if v>=999_950_000:return '>99.99%'
    return f'{v/10**7:.2f}%'


def table(labels,rows):
    return '\n'.join('| '+' | '.join(map(str,line))+' |' for line in
                      [labels,['---']+['---:']*(len(labels)-1),*rows])


def pass_result(q):
    bad={'pass1':'Pass 1 failed','pass2':'Pass 2 failed','pass3':'Pass 3 failed','conflict':'No overlap'}
    if q['decision']!='answer':return bad[q['decision']]
    return ' / '.join([share(q['full'][0]),share(min(q['safe'])) if q['safe'] else '—'])


def reach_page(q):
    a=q['arms']
    b,c=a['b2'],a['b3']
    rows=[]
    levels=[]
    labels={'one':'One pass','b2':'Two passes','b3':'Three passes',
            'removed2':'Removed · 2','removed3':'Removed · 3','swapped2':'Swapped · 2',
            'swapped3':'Swapped · 3','slip2':'Clock fault · 2','slip3':'Clock fault · 3'}
    def failcount(r):return ' / '.join(map(str,r))
    for k,item in a.items():
        if k in ('one','b2','b3'):
            hits=item['hits']
            rows.append([labels[k],item['answers'],24-item['answers'],hits[0],hits[1],
                         hits[2] if item['robust'] else '—'])
        levels.append([labels[k],item['answers'],*(failcount(r) for r in item['full']),
                       *(failcount(r) if item['robust'] else '—' for r in item['safe'])])
    def ledger(names):
        return table(['Case']+[labels[k] for k in names],
                     [[x['seed']]+[pass_result(x['comparisons'][k]) for k in names] for x in q['rows']])
    return f"""# Could one answer survive a missing pass?

[Try it](https://nazeeh111.github.io/Skyharmonic/#reach) · [Why nine footprints suffice](reach-math.md) · [Design](reach-design.md) · [All 216 decisions](../results/reach.json) · [New channels and clock errors](reference-check.md)

**One answer must cover the same place and time together.** Choose two passes in the teaching example. The best 250 m disk and two-second tolerance cover all the model weight. Now allow either pass to disappear. The best single answer then covers just 3.04% in its weakest comparison. Selecting three passes raises that minimum to 67.15%. This is an example of model concentration, measured on a simulation.

The instrument tries every possible centre using nine repeating disk shapes and 57 five-second windows. A centre can fall between supported positions. The original answer, abstention and every possible region stay intact. The solver receives only weighted grids. An independent test sums the teaching example with exact rational arithmetic.

## Twenty-four unfamiliar triples

These cases use curved flights and a third independent flight translated to the same simulated site and clock. The estimator saw no truth keys. Answers and both candidate centres were fixed before grading. Every row starts with 24 scheduled cases. Hits require a position within 250 m and a time within two seconds, both inclusive.

{table(['Passes','Answered','Declined','Grid hits','Best full hits','Worst-deletion hits'],rows)}

The first grid point hit on **{b['hits'][0]} of {b['answers']}** two-pass answers. The centre maximizing the weakest comparison hit on **{b['hits'][2]} of {b['answers']}**. With three passes both proposed centres hit on **{c['hits'][1]} of {c['answers']}** answers. The full denominator is still 24. The two- and three-pass models both answered with usable deletion checks in {q['common']} cases. The weakest share rose in {q['more']}, fell in {q['less']} and tied in {q['equal']}. Adding a flight can cost an answer.

## Does a high score establish correctness?

Each entry in the last four columns is **count at or above the threshold / wrong among those**. Full means the best share with all passes. The last two columns use the largest minimum share over that fit and all one-pass omissions at the same centre. For an intact comparison the error refers to that specific proposed centre. Every control answer is a false association by construction. A dash means there was no deletion comparison to score.

{table(['Scenario','Answered','Full ≥50%','Full ≥90%','Minimum ≥50%','Minimum ≥90%'],levels)}

Replacing one sound with another simulated site's sound gave {a['swapped3']['answers']} false three-pass answer. It reached 90% in the complete fit. On three intact passes, the 50% minimum rule retained only {c['safe'][0][0]} of the original 24 attempts. The matcher adopts no threshold from this analysis. The tests share recordings and errors. These outcomes cannot estimate field reliability.

<details>
<summary>Every scheduled case, including failures</summary>

Read each cell as full share / highest minimum after allowing one omission. A failed pass has no usable grid. No overlap means the shared-fit gate declined. Two and three denote the number of passes. The clock fault shifts the reports of pass two by four seconds.

{ledger(['one','b2','b3'])}

{ledger(['removed2','removed3','swapped2','swapped3'])}

{ledger(['slip2','slip3'])}

</details>

## Reproduce

Run `python3 -S tools/check_reach.py`, `python3 -S -m unittest tests.test_reach` and `node tests/reach.cjs`. For full waveform regeneration use `python3 -S tools/repeat.py precision` or `node tools/reach.cjs`. The [ledger](../results/reach.json) stores errors in centimetres and milliseconds rounded upward, model shares in billionths and one commitment per case. The three errors are for the grid point, full centre and worst-deletion centre. No real site or audio enters.

Forecast commitment `{q['seal']}`
"""


def roster_page(q):
    labels={'support':'Time support','pitch':'Pitch','direction':'Spectrum direction'}
    def rows(which):
        for key,name in labels.items():
            v=q['main'][key][which]
            yield [name,*v[:3],*v[-2:],v[3],v[5]]
    def deletion():
        for key,name in labels.items():
            v=q['main'][key]
            yield [name,*v['removed'][6:],*v['stable']]
    def control():
        for key,cond in [('reverse','Reversed'),('late','Two hours late')]:
            for method,name in labels.items():
                z=q[key][method]
                yield [cond+' · '+name,*z['maximum'][:3],*z['limited'][:3]]
    top=q['main']['direction']['maximum']
    s=q['main']['direction']['stable']
    f=q['main']['direction']['removed']
    p=q['main']['pitch']['removed']
    return f"""# When a catalogue forces a wrong match

[Assignment exercise](https://nazeeh111.github.io/Skyharmonic/explorer.html#lineup) · [Fixed design](roster-design.md) · [Original ranking](tournament-check.md) · [All 61 rounds](../results/roster.json)

**On the same rows, independent ranking recovered more joint answers than a one-to-one assignment.** For spectrum direction the counts were {top[7]:,} versus {top[2]:,} out of {top[0]:,} selected recordings across repeated clocks. Removing a flight did not reliably make the optimizer leave its recording unassigned.

All measurements come from the same 40 published flyovers at their fixed references. These events occurred at different times. The catalogue exercise overlays their relative times. It assumes each flight can be used at most once. It does not estimate any recorder location or describe real simultaneous traffic. A recording used in 61 rounds is still one recording.

## Why compare two answer budgets?

Each round permutes both lists and gives every recording a different clock perturbation. Every recording receives each of the 61 perturbations once. Unsupported pairs are forbidden. Of 2,440 scheduled recording slots, {top[0]:,} can be assigned at maximum cardinality. At the limited budget only 20 links are requested per ordinary round. The empty slots allow missing answers. The smaller budget still forces the optimizer to fill 20 slots even when scores are poor.

**Joint** requires the correct path and a start within two seconds. **Independent** picks the best path per recording on precisely the rows that the assignment selected. **Required** counts assigned links present in every optimal solution at that budget. **Required hits** counts the joint successes among them.

### Maximum number of legal links

{table(['Score','Links','Path','Joint','Independent path','Independent joint','Required','Required hits'],rows('maximum'))}

### Limited answers

{table(['Score','Links','Path','Joint','Independent path','Independent joint','Required','Required hits'],rows('limited'))}

The solver uses one optimal allocation when alternatives tie. The mandatory-link columns remove dependence on which tied allocation was displayed. The recording rows selected by the three methods may differ. Both acoustic scores use the same frame coverage masks. The scores are rounded to integer millionths. Their raw scales are different.

## Remove every flight in turn

Each ordinary round has 40 deletion experiments, giving 2,440 affected recordings across repeated tests. The algorithm cannot see which recording lost its path. A **false link** assigns that recording another flight. A **forced row** means the affected recording must be assigned some flight in every optimum. A **forced link** means even its wrong choice of flight is unavoidable under this objective.

{table(['Score','False links','Forced rows','Forced links','Stable links','Stable path hits','Stable joint hits'],deletion())}

The pitch objective forced a wrong link in {p[8]:,} tests and spectrum direction did so in {f[8]:,}. Compare with 1,220 expected appearances for an unrelated random selection of 20 of the 40 recordings in each test. Time support often assigned the affected recording. Every such link was optional among equally good assignments.

The final three columns return to the {q['main']['direction']['limited'][0]:,} original limited-budget choices for each rule. **Stable** means required in every optimum before deletion and after deleting any of the 39 other flights. Of {s[0]:,} stable spectrum-direction links, **{s[0]-s[1]:,} had the wrong flight**. Stability alone does not justify telling a user which plane made a sound.

## Negative controls

{table(['Condition','Max links','Path','Joint','Limited links','Path','Joint'],control())}

All negative-control results compare to the original labels. A chance alignment in reversed time does not validate direction. Aggregate counts are repeated comparisons, with no claim of independent trials.

## Reproduce

Run `python3 -S tools/check_roster.py` to check the 61 round summaries. With the original [verified inputs](reproduction.md), use `python3 tools/check_roster_raw.py`. It reruns the signals and clock perturbations and checks each link by solving again with that link forbidden. This verified 169,275 link exclusions in 233,946 separate optimization calls, including tests that forbid an entire recording row.

The [aggregate ledger](../results/roster.json) has three conditions and three methods per round. The maximum and limited arrays give links, path hits, joint hits, mandatory links, mandatory path hits, mandatory joint hits and independent path and joint hits. Removed uses the first six totals across 40 deletions, followed by false links, forced rows and forced links for the affected recording. Stable gives links, path hits and joint hits. Only counts and hashes leave the offline analysis. Raw scores, recordings, coordinates and flight identifiers stay local.
"""

def reference_page(q):
    groups=q['groups']
    labels={'plain2':'Original · 2','plain3':'Original · 3','echo2':'Altered · 2','echo3':'Altered · 3'}
    def chronology(v):return ' / '.join(map(str,v))
    rows=[[labels[k],v['answers'],48-v['answers'],v['grid'][1],v['full'][1],v['robust'],v['safe'][1],
           v['selected'],v['subset'][1]] for k,v in groups.items()]
    common=[[n,v['n'],chronology(v['original']),chronology(v['altered']),v['eligible']] for n,v in q['common'].items()]
    target=groups['echo3']
    shifts=[[labels[k],chronology(v['grid']),chronology(v['full']),chronology(v['safe']),chronology(v['subset'])]
            for k,v in groups.items()]
    def averages():
        for d,values in zip(OFFSETS,target['sum_bounds'],strict=True):
            yield [f'±{d} s',*[f"{u/(target['answers']*1e7):.2f}%" if target['answers'] else '—' for u in values]]
    def item(q):
        if q['decision']!='answer':return q['decision']
        return ' / '.join(['hit' if row and row[3] else 'miss' if row else '—' for row in q['errors']])+' · '+share(q['floor'])
    ledger=[[r['seed'],*(item(r['rows'][k]) for k in labels)] for r in q['rows']]
    return f"""# The clocks can agree and still be wrong

[Try a common error]({SITE}#clock-bias) · [Design before scoring](reference-design.md) · [Earlier trials](reach-check.md) · [Every decision](../results/reference.json)

**A common timestamp bias cannot be diagnosed by better pitch fitting alone.** If the true time of every aircraft observation and the true recording start all move three seconds in the same direction, their differences stay the same. The same flight positions enter the acoustic calculation and the same samples reach the recorder. Leave each reported timestamp unchanged under a corresponding bias. These worlds look identical to the solver. Their extreme start times differ by six seconds, so a single start estimate cannot be within two seconds of both.

This is a controlled ambiguity. It does not claim that real flight services have a three-second error. Receiving an accurate observation late is different from receiving an inaccurate timestamp.

## New waveforms and altered audio

Repeat the three-flight construction on 48 new generated sessions. Alter a copy with two echoes, a filter, mild saturation and quantization. Keep the original aircraft, times and sounds underneath. Freeze all 192 decisions before grading. The channel change is a reproducible stress test. It does not represent a measured phone or microphone.

{table(['Condition','Answers','Declines','Grid hits','Full hits','Omission checks','Omission hits','≥50%','Hits ≥50%'],rows)}

Each row starts from 48 attempts. A hit needs both 250 m and two seconds. Full and omission refer to the centres that maximize the covered weight in the complete fit or in the weakest fit including all one-pass omissions. A declined omission supplies no score. The final two columns count the subset retaining at least half the weight even under omission, followed by hits within it. With three altered passes the rule retained **{target['selected']} of 48** attempts. All {target['subset'][1]} retained choices hit both targets at the nominal clock. The unfiltered grid already hit on all {target['answers']} answers, including the ones this filter would remove. The omission centre lost one hit. This experiment supplies no evidence that the filter improves accuracy here. It is not applied to the app’s answers.

### Same answering cases in both channels

{table(['Passes','Common answers','Original hits','Altered hits','Both checks available'],common)}

The three hit counts refer to the grid point, full centre and omission centre in order. The last column reports cases for which both omission centres were available. The two channels and both pass counts reuse sessions.

## Which true clock would the answer hit?

Each cell gives the hit count for true offsets of **−3 / 0 / +3 seconds** from the original reference. The results at zero repeat the original labels. Each row repeats the same observations under alternate time labels.

{table(['Condition','Grid','Full','Omission','Subset ≥50%'],shifts)}

The shifted hypotheses stay within the ±30 s search interval because the original simulated corrections lie within ±27 seconds. The verifier checks that no single answer hits both extremes.

## A continuous clock check on a discrete grid

Fix the place supplied by the best full disk. For a chosen start, find the least weight inside the disk and within two seconds as the shared bias moves over every possible value in the selected range. Then maximize this minimum over all starts at that place. Finally ignore the place restriction to obtain a ceiling for any single answer. Preserve the original total even when a shifted sample crosses the declared edge. These are conditional weight summaries, never corrections or empirical success probabilities.

{table(['Bound','Keep start','Best start here','Any place, upper bound'],averages())}

Averages over {target['answers']} complete answers for three altered passes. The interval is continuous. No grid of trial biases is used to choose the worst one.

### Why the bound changes abruptly

The original weights occur at integer seconds. A closed two-second tolerance covers five integers when centred on an integer. For a centre strictly between j and j + 1, it covers only j − 1 through j + 2. At the breakpoints the covered set includes the sets on either side. A positive-length interval therefore takes its minimum on at least one open cell it intersects.

A possible bias of ±b spans 2b seconds. It intersects at least the next whole number of open cells above or equal to 2b. To maximize the minimum, test consecutive blocks of that many cells. A bias interval centred on the block midpoint fits inside it. Removing extra cells cannot reduce a minimum. At the boundaries of the declared window the extra outer cells contain no additional weight. A block can slide toward the interior until its midpoint is in the allowed range. At zero bias, test integer starts directly.

If b exceeds two seconds, the two extreme tolerance windows no longer overlap. Their weights sum to at most one, so a single answer cannot keep more than half in the worse extreme. More generally, for positive b one can pack the rounded-up value of b / 2 disjoint windows. The ceiling is the reciprocal of that count. At b exactly two seconds a boundary sample can still belong to both extreme windows.

<details>
<summary>All 48 sessions at the nominal clock</summary>

Each cell lists the three joint outcomes in order, followed by the minimum share. Pass numbers identify the failed grid. A conflict means the joint gate declined. The full [machine-readable record](../results/reference.json) includes each bias bound and alternate clock.

{table(['Case',*labels.values()],ledger)}

</details>

## Reproduce

Use `python3 -S tools/check_reference.py`, `python3 -S -m unittest tests.test_reference` and `node tests/reference.cjs`. A second calculation evaluates boundary events and the intervening open intervals in 400 numerical checks. Rebuild predictions using `python3 -S tools/repeat.py clocks` or `node tools/reference.cjs`. Each error row contains centimetres, milliseconds and three hit indicators for the alternate clocks. Fractions are stored in billionths. No source file contains field observations.

Forecast commitment `{q['seal']}`
"""
