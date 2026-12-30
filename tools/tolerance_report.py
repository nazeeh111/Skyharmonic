"""Views of the verified joint timestamp and pass deletion experiment."""
from html import escape
import json
from pathlib import Path

if __package__:
    from .check_time_options import verify as time_options,exhibit
    from .check_tolerance import verify as tolerance
    from .decision_report import share,table
else:
    from check_time_options import verify as time_options,exhibit
    from check_tolerance import verify as tolerance
    from decision_report import share,table

ROOT=Path(__file__).resolve().parents[1]
HOME='https://nazeeh111.github.io/Skyharmonic/'
NAMES={'two':'Two passes','three':'Three passes','absent':'Flight absent',
       'exchange':'Swapped sound','fault':'Wrong time'}
METHODS=['Grid point','Full centre','Omission centre','Both errors']


def teaching():
    return json.loads((ROOT/'web/assets/tolerance.json').read_bytes())


def figure():
    """All corners in this step plot are calculated from the reference file."""
    high,low=teaching()['3']
    ink='#f2f6f6'
    dim='#b5c9d3'
    mint='#82e7cd'
    pale='#a2b7e0'
    warm='#ffcf8a'
    canvas='#101a21'
    grid='#32454f'
    parts=['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630" role="img" aria-labelledby="title desc">',
           '<title id="title">Skyharmonic clock check, three simulated passes</title>',
           '<desc id="desc">Best share near one fixed place and time for every clock error. With a pass missing the example falls from '+share(low[4])+' at two seconds to '+share(low[5])+' at two and a half seconds.</desc>',
           '<rect width="1200" height="630" fill="'+canvas+'"/>',
           '<g font-family="Public Sans, sans-serif">']
    def text(x,y,s,size,fill=ink,weight=440,anchor='start'):
        parts.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{escape(str(s))}</text>')
    def line(x,y,a,b,col=grid,w=1,dash=''):
        style=' stroke-dasharray="'+dash+'"' if dash else ''
        parts.append(f'<line x1="{x}" y1="{y}" x2="{a}" y2="{b}" stroke="{col}" stroke-width="{w}"{style}/>')
    def dot(x,y,col,r=5):
        parts.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{col}" stroke="{canvas}" stroke-width="2"/>')
    x=lambda i:132+77*i
    y=lambda v:470-round(236*v/10**9,3)
    text(54,49,'SKYHARMONIC     /     CLOCK CHECK',20,mint,650)
    text(1146,49,'THREE SIMULATED PASSES',18,dim,570,'end')
    text(54,112,'How accurate must the clock be?',49,ink,630)
    text(55,154,'One place and one start must work for every allowed shift, within 250 m and two seconds.',23,dim)
    line(132,199,180,199,pale,4,'9 5')
    text(195,206,'All three passes',20,pale,550)
    line(424,199,472,199,mint,5)
    text(487,206,'Allow one missing',20,mint,550)
    for n in range(0,101,25):
        h=y(n*10**7)
        line(132,h,748,h,grid if n!=50 else '#6d7f87',1.5,'6 6' if n==50 else '')
        text(114,h+7,str(n)+'%',19,dim,480,'end')
    for i in range(0,9,2):
        text(x(i),504,'Exact' if not i else f'±{i//2} s',19,dim,480,'middle')
    for i in (4,5):
        line(x(i),234,x(i),470,'#71604b',1.8,'4 4')
    for scores,col,width,dash in [(high,pale,4,'9 5'),(low,mint,5,'')]:
        data='M '+str(x(0))+' '+str(y(scores[0]))
        for i,v in enumerate(scores[1:9],1):
            data+=f' V {y(v)} H {x(i)}'
        style=' stroke-dasharray="'+dash+'"' if dash else ''
        parts.append(f'<path d="{data}" stroke="{col}" fill="none" stroke-linejoin="round" stroke-width="{width}"{style}/>')
        for i in range(0,9):
            dot(x(i),y(scores[i]),col)
    for i in [4,5]:
        dot(x(i),y(low[i]),warm,8)
    text(440,545,'Maximum shared timestamp error',20,dim,510,'middle')
    line(797,190,797,542,grid,2)
    text(841,214,'One pass may be missing',21,mint,570)
    for row,i in enumerate([4,5]):
        top=269+128*row
        text(841,top,'Up to ±'+str(i/2)+' seconds',21,dim)
        text(839,top+61,share(low[i]),56,warm,640)
    text(841,504,'of model weight in',21,ink)
    text(841,531,'the weakest comparison',21,ink)
    line(54,571,1146,571)
    text(54,605,'Illustration on a one-second grid. Field accuracy remains unmeasured.',19,dim)
    parts.append('</g></svg>')
    return '\n'.join(parts)+'\n'


def overview(q):
    a=q['arms']['three']
    return f"""### When timing and a missing pass both matter

[![Three simulated passes. The best worst-case share is 56.58% at ±2 seconds and 5.61% at ±2.5 seconds.](docs/assets/clock-check.png)]({HOME}#clock-test)

In a separate set of **64 new simulated sessions**, the three-pass matcher answered {a['answers']} times. A single place and start kept at least half the model weight under both ±1.5 seconds of common error and every one-pass deletion in **{a['both'][3]} of 64** sessions. The chart uses a fixed teaching example. It is separate from these sessions.

The optimized answer kept more model weight in all {a['common']} paired cases. **The grid point hit the simulated target across the full time range {a['hits'][0][1]} times. The optimized answer hit {a['hits'][3][1]} times.** The original point stays on the map. There were {sum(q['arms'][k]['answers'] for k in ('absent','exchange','fault'))} false matches across 192 deliberately invalid comparisons.

Could a better tie-break fix that drop? An [integer check](docs/time-options-check.md) found an equally good solution in only one of six lost cases. Even choosing with hindsight could give at most **7 of 15** hits while maximizing the score.

[Pick an answer before the reveal]({HOME}#clock-cases) · [Try the clock check]({HOME}#clock-test) · [All 320 decisions and controls](docs/tolerance-check.md) · [Continuous error calculation](docs/tolerance-math.md)"""


def page(q):
    a=q['arms']
    main=a['three']
    def reason(label,arm):
        counts=arm['counts']
        return [label,arm['answers'],64-arm['answers'],*[counts.get(k,0) for k in ('pass1','pass2','pass3','conflict')],
                arm['tests'],arm['both'][3]]
    def cell(v):
        reason={'pass1':'Pass 1','pass2':'Pass 2','pass3':'Pass 3','conflict':'Conflict'}
        if v['decision']!='answer':return reason[v['decision']]
        data=v['weights'][3][1]
        return share(data[0]) if data else 'Unavailable'
    def clock(i):return 'Exact' if not i else f'±{i/2:g} s'
    claims=table(['Condition','Fits','Declines','First','Second','Third','Conflict','Tested','Half'],[
        reason(name,a[k]) for k,name in NAMES.items()])
    levels=table(['Bound','All three','With deletions','Any positive share','Two passes','Absent','Swap','Fault'],[
        [clock(i),main['full'][i],main['both'][i],main['both_positive'][i],
         *[a[k]['both'][i] for k in ('two','absent','exchange','fault')]] for i in range(13)])
    shared=table(['Answer','Median retained','Nominal hits','Hits across ±1.5 s'],[
        [label,share(main['medians'][j]),*main['hits'][j]] for j,label in enumerate(METHODS)])
    ledger=table(['Seed',*NAMES.values()],[[r['seed'],*[cell(r['arms'][k]) for k in NAMES]] for r in q['rows']])
    example=teaching()
    demo=table(['Bound','Two','Two with deletions','Three','Three with deletions'],[
        [clock(i),*[share(y[i]) for n in ('2','3') for y in example[n]]] for i in range(13)])
    pairs=main['pairs']
    return f"""# One answer under two errors

[Try the clock check]({HOME}#clock-test) · [Design](tolerance-design.md) · [Calculation](tolerance-math.md) · [Every decision and error](../results/tolerance.json)

**{main['both'][3]} of 64** new simulated sessions retained half the model weight at ±1.5 s under both errors. The three-pass fit returned {main['answers']} answers. A total of {64-main['answers']} sessions declined. The clock diagnostic cannot rescue a refused match. At ±1.5 s the optimized centre retained more model weight than the grid point in all {main['common']} common cases. It met both physical targets throughout that interval in **{main['hits'][3][1]} cases**. The original point did so in **{main['hits'][0][1]}**.

Pick a location and a start. Keep the same answer as each pass disappears in turn and all timestamps shift together. Count weight within 250 m **and** two seconds. Take the weakest share anywhere in the continuous error interval, including the original fit. Search all places and times for the best such minimum.

## Teaching example

{demo}

In the three-pass example the weakest share changes from {share(example['3'][1][4])} to {share(example['3'][1][5])} as the allowed error grows beyond two seconds. The jumps are a property of the one-second grid. The [integer check](../tools/tolerance_exact.py) reproduced all 52 entries by comparing rational totals over 41 geometric patterns. These shares are conditional on the model. They cannot establish the accuracy of a recorder or authenticate a flight.

## All new simulations

The signal generator included a changing gain, two reflections, a filter, interference, short dropouts and quantization. Each row below begins with the same 64 seeds. The three controls deliberately remove a flight, exchange a waveform or disturb the second pass clock by four seconds. Keep any returned control answers as false matches.

{claims}

First, Second and Third identify the earliest pass that failed. A conflict means the individual passes qualified but their product failed. Tested counts complete fits with all deletion grids. Half counts one fixed answer retaining at least half of the weight even with one deletion and up to ±1.5 s of common error. Counts include every scheduled comparison, including the {sum(a[k]['answers'] for k in ('absent','exchange','fault'))} answers to the 192 deliberately invalid controls.

[See which losses a tie could rescue](time-options-check.md) · [Try the 15 cases]({HOME}#clock-cases)

## What if we demand a better clock?

{levels}

Each cell counts sessions out of 64. All three keeps every flyover. With deletions additionally considers every single omission. Any positive share counts cases with a nonzero minimum for the same joint test. The last four columns also allow a deletion. All columns except the positive count use the illustrative half-weight threshold. Changing the bound can move the optimal answer.

## Model improvement and actual hits

The following comparison uses the same **{main['common']} cases** in every row. These were the three-pass sessions for which the joint optimization found a positive minimum at ±1.5 s. Median retained gives the weakest modeled share at **each proposed answer**, accounting for both errors. Direct summation over all relevant shifts checked each share. Only the last row optimizes that quantity by design.

{shared}

For a hit across the full time range, simulated horizontal error must be at most 250 m and nominal time error at most half a second. Relative to the grid, the joint choice gained {pairs.get('miss-hit',0)} such hits and lost {pairs.get('hit-miss',0)}. It strictly raised the retained modeled share in {main['better'][0]} of {main['common']} paired cases at the reported precision. Improving an objective need not give a better estimate.

Among all {main['answers']} three-pass answers the supported grid point hit {main['all_grid'][0]} times at the nominal clock and {main['all_grid'][1]} across the full range. Among the {main['both'][3]} meeting the half-weight line, the joint centre hit {main['subset'][0]} times at the nominal clock and {main['subset'][1]} across the full range. The latter subset has a different answer rate. The study leaves every original prediction unchanged.

For the two-pass fits the original grid point hit the nominal and whole-range targets in {a['two']['hits'][0][0]} and {a['two']['hits'][0][1]} of {a['two']['common']} shared cases, respectively. The corresponding joint-centre counts were {a['two']['hits'][3][0]} and {a['two']['hits'][3][1]}. The two-pass comparison reuses the first two flyovers from each three-pass attempt.

## All 320 scheduled comparisons

Each number is the weakest modeled share for a single optimized answer at ±1.5 s. A pass label is a decline at that pass. A conflict is a joint refusal. A displayed zero is a qualified fit with no positive minimum. All five columns refer to the same generated session, with the next seed supplying the exchanged sound.

{ledger}

## Reproduce

Use `python3 -S tools/check_tolerance.py` for the public counts, `node tests/tolerance.cjs` for the independent clock and geometry checks and `python3 -S tools/repeat.py tolerance` for fresh synthesis and scoring. Run `node tools/check_nominal.cjs` to check the earlier 408 decisions and zero-error maxima. That check compares values, allowing different centres in a tie.

In the JSON each bound stores a complete and a deletion record. The four entries are weight in billionths, omitted pass (zero keeps all), signed common shift in half seconds and a Boolean for retaining half the weight. A zero share has no adverse witness. Error records give centimetres and milliseconds rounded up, followed by nominal and whole-range hit indicators. The tests use unrounded values. No actual site was enrolled. The decisions were frozen locally before scoring and no external preregistration is claimed.

Decision commitment `{q['seal']}`
"""


def tie_page(analysis,cards):
    rows=cards['rows']
    three=analysis['arms']['three']
    two=analysis['arms']['two']
    tied=next(r for r in rows if r['other'])
    best=three['possible']
    def label(q,i):
        cm,ms=q['errors'][i]
        return f"{cm/100:.2f} m / {ms/1000:.3f} s"
    ledger=table(['Case','Grid share','Best share','Grid errors','Best errors','Grid hit','Best hit','Any best hit'],[
        [q['seed'],share(q['weights'][0]),share(q['weights'][1]),label(q,0),label(q,1),
         *['Yes' if a else 'No' for a in [*q['hits'],q['hits'][1] or q['other']]]] for q in rows])
    def result(r):
        return [r['answers'],r['spatial'][3],r['timing'][3],r['possible'],r['lost'],r['loss_forced']]
    overview=table(['Passes','Fits','Within 250 m','Time holds','Any best hit','Lost','Unavoidable losses'],
                   [['Two',*result(two)],['Three',*result(three)]])
    return f"""# Can a tie-break fix the wrong answer?

[Try all 15 cases]({HOME}#clock-cases) · [Check the clock]({HOME}#clock-test) · [Derivation](time-options.md) · [Original 320 decisions](tolerance-check.md)

**At most {best} of the 15 three-pass fits could hit both targets while maximizing the weakest model share.** The original grid point hit 11 times. Even a person allowed to see the generated answer before choosing among every equal maximum could not reach 11.

This is a follow-up on the same synthetic experiments. We asked about ties **after** observing that the optimizing choice gained one hit and lost six. We made no new predictions on real recordings. A hit here requires 250 m and two seconds throughout a ±1.5 s clock error. The permissible nominal time error is therefore half a second.

## Where the losses occurred

{overview}

Within 250 m and Time holds describe the chosen model maximum. Any best hit allows an oracle to resolve ties separately for each simulation. Lost counts hits made by the original point and missed by the chosen maximum. Unavoidable losses count cases where **every** maximizing start missed the time criterion. The two-pass analysis reuses the same sessions.

For three passes the selected maximum was spatially close in {three['spatial'][3]} cases. In {three['forced']} cases every optimizing time was too far from the simulated time, at any location. In each of the remaining {best} we found an actual maximizing disk and time that met both limits. Thus the upper and lower counts agree. The oracle score is a limit on this objective for these cases, not a general limit on extracting information from sound.

### One tie matters

For simulation {tied['seed']}, the selected summary and an alternative both retained {share(tied['weights'][1])}. The selected answer had errors of {label(tied,1)}. The alternative's errors were at most {tied['other'][0]/100:.2f} m and {tied['other'][1]/1000:.3f} s. Only the latter time survives the entire clock range. Choosing it after the reveal gives no evidence for a better operational rule.

### How much does moving the clock buy?

Among three-pass fits, {three['locked']} answers could retain half of the modeled weight at the original grid point. Holding the original start and allowing any place raised that count to {three['kept']}. Allowing both to move raised it to {three['within']}. In {three['moved']} of {three['answers']} cases, no maximum kept the original grid time. These are counts of retained model weight, distinct from the hit counts above.

## Every qualifying three-pass fit

Nominal errors round up to the next centimetre and millisecond. Hit decisions use unrounded simulated errors. In the last column we require an actual equal-scoring spatial and temporal witness. The [full ledger](tolerance-check.md) retains every one of the other 49 declines and all controls.

{ledger}

## A compact reproducible check

Open [the integer certificate](../results/time-proof.json). It contains integer weights with their normalizing totals and lattice indices for generated inputs. It needs no captured audio. The full denominator includes every sample. The numerator only needs sites within twice the disk radius of at least one positive full-fit sample. No disk with positive weakest share can touch anything farther away.

At ±1.5 s the error interval has length three. If an answer falls strictly between neighbouring half-integer corrections, the three open cells at either neighbour are contained in the four it currently visits. Either move can only improve the weakest share at that place. At least one neighbour lies inside any closed one-second target interval containing the answer. The generated keys stay well inside the clock domain. It therefore suffices to test half-integer corrections inside the target interval when asking whether **any** optimal time could hit.

The checker adds integer weights under the nine proven masks and compares exact fractions. For exclusion it grants the most favourable possible location. For inclusion it tests an explicit disk centre against the generated key using rational arithmetic. It checks all 48 returned fits including the two invalid controls. The 31 two-pass fits and the 15 three-pass fits have generated positive-case keys. The two invalid controls have no valid intended answer.

```sh
python3 -S tools/check_time_options.py
python3 -S tools/check_clock_loss.py
node tests/time-options.cjs
```

The second check uses Node to regenerate the numerical keys, without generating any audio. The [time profile](../web/time-options.js) uses the maximum attainable at each proposed start. In the app, alternatives within one billionth of the largest modeled share are retained. For this follow-up every included hit has a witness matching the exact maximum. The [aggregate profiles](../results/time-options.json) and [15 interactive cases](../results/time-witness.json) are checked separately.

For a slower cold run, use `node tools/time-options.cjs` to reconstruct the profiles from generated waveforms and `python3 -S tools/check_clock_loss.py --rebuild` to reconstruct the integer certificate before checking it. Both regenerate only the inputs of sessions with a fit. The [original replay](reproduction.md) includes the declined sessions as well.
"""
