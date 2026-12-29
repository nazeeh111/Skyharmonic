"""Additional archive and simulation checks, rendered only from redacted counts."""
import json
from pathlib import Path
from layout import L,R,SPAN,ALT,INK,BOLD,MUTED,ACCENT,WARN,LINE,fmt,per
from note_figures import curve,dot

SITE='https://nazeeh111.github.io/Skyharmonic/'
DOC='https://github.com/nazeeh111/Skyharmonic/blob/main/docs/'


def sweep(d,t):
    y=d.y
    d.rectangle(L,y,SPAN,165,ALT)
    left=L+48
    width=SPAN-67
    def endpoint(j,r):
        return left+j/60*width,y+136-(r-.48)*492
    for k in (.50,.55,.60,.65):
        x,v=endpoint(0,k)
        d.text(x-9,v-4,per(k,0),8.3,BOLD,MUTED,'right')
        d.rule(x,v,x+width,v,LINE,.6)
    for j in range(0,61,15):
        x,v=endpoint(j,.48)
        if j==30:d.rule(x,y+34,x,v,LINE,.8)
        d.text(x,v+4,'0' if j==30 else f'{j-30:+d} s',8.5,BOLD,MUTED,'center')
    for m,offset,label,col,dash in [('direction',0,'Spectrum direction',ACCENT,None),('pitch',160,'Pitch only',WARN,[4,2])]:
        xy=[endpoint(j,q['scores'][m][2]/q['tests']) for j,q in enumerate(t['clocks'])]
        curve(d,xy,col,1.65,dash)
        curve(d,[(left+offset,y+17),(left+offset+23,y+17)],col,1.65,dash)
        d.text(left+offset+29,y+12,label,9,BOLD,col)
    d.y+=172
    d.md+=['**Figure 13.** Across the 61 injected errors, pitch ranges from 50.50% to 64.31%. Spectrum direction ranges from 52.99% to 66.44%. The central errors are among the hardest.','']


def flight_ranks(d,report):
    t=report['tournament']
    five=t['sizes']['5']
    d.page('Archive benchmark   /   Exact counting','What if the clock had been different?',
        'Test every clock error and every four-rival set, holding the 40 recordings fixed.')
    d.para('Use the same central 24 seconds and fixed receiver references as in the earlier spectral comparison. Perturb the supplied time by each whole second from –30 to +30. Each estimator can try all 61 corrections. Rank the paired flight against every selection of four other paths, aligned to their own event references. Count a joint hit only if the winning path is correct and the estimated start falls within two seconds.')
    d.para('When the paired path beats w others, exactly w choose 4 sets put it first. Use a frozen order for ties. For gains and losses, count rivals beaten by both rules before taking subsets. This gives 82,251 choices per clock and 200,692,440 contests. The number of recordings stays at 40.')
    labels=[('support','Time support'),('pitch','Pitch only'),('forward','Spectrum'),
            ('direction','Spectrum direction'),('peak','Combined peak'),('interval','Combined interval')]
    rows=[]
    for key,label in labels:
        _,flight,joint,clock=five['scores'][key]
        rows.append([label,per(flight/five['tests'],2),per(joint/five['tests'],2),
                     fmt(joint),per(clock/five['n'],2)])
    d.table(['Ranking rule','Flight','Both','Joint hits','Known flight'],rows,
            [154,72,70,114,104],step=17.5,highlight=(1,3))
    d.note('Flight requires support on the paired path. Known flight supplies that path and evaluates only the clock. Uniform guessing gives 20% and 1.61% for flight and both before support checks. Counting unsupported guesses as failures gives 17.94% and 1.41%.')
    sweep(d,t)
    d.note('Figure 13. Joint success versus the imposed timestamp error. Each point uses 40 clips and 3,290,040 rival sets. At the boundaries, fewer alternative placements can compete on one side of the target. Performance at a single offset can mislead.')
    d.link('Vary the candidate count and shift, then inspect one recording',SITE+'explorer.html#benchmarks')


def influence(d,t):
    y=d.y
    d.rectangle(L,y,SPAN,160,ALT)
    x=L+44
    step=(SPAN-62)/40
    zero=y+78
    for level in (-4,0,4):
        v=zero-level*12
        d.rule(x,v,R-18,v,LINE if level else MUTED,.7)
        d.text(x-7,v-4,str(level),8.2,BOLD,MUTED,'right')
    for i,q in enumerate(t['records']):
        size=(q['scores']['direction'][2]-q['scores']['pitch'][2])/1e6
        h=abs(size)*12
        left=x+i*step+1.5
        if h>0:d.rectangle(left,zero-h if size>0 else zero,step-3,h,ACCENT if size>0 else WARN)
        else:dot(d,left+(step-3)/2,zero,1.5,MUTED)
        if i in [0,5,11,17,22,28,34,39]:
            d.text(left+(step-3)/2,y+143,q['id'],7.7,BOLD,MUTED,'center')
    d.text(x+23,y+9,'More joint hits with spectrum direction',8.6,BOLD,ACCENT)
    d.text(R-18,y+9,'Millions of sets',8.4,BOLD,MUTED,'right')
    d.text(R-18,y+109,'Fewer joint hits',8.6,BOLD,WARN,'right')
    d.y+=168
    d.md+=['**Figure 14.** Spectrum direction gains 4,771,224 hits on Z01 but loses 4,778,994 on Z23. The largest changes dominate the mean.','']


def influence_page(d,report):
    t=report['tournament']
    five=t['sizes']['5']
    d.page('Archive benchmark   /   Sensitivity','A single sound reverses the comparison',
           'Dropping a day and dropping a single recording can lead to opposite conclusions.')
    d.para('Combine the pitch score with the mean of the spectral and directional scores. The primary challenger sums the exponentiated combined score over supported seconds within two seconds of each proposed start. It gained 11,804,251 hits and lost 10,400,217 against pitch. The net gain of 0.70 percentage points disappears without the first recording day.')
    influence(d,t)
    d.note('Figure 14. The secondary direction score beats pitch on 12 recordings, ties on 16 and loses on 12. Z01 alone supplies more than the total gain of 4,327,284. Excluding Z01 puts direction 0.23 points behind. Z02 on the same day offsets some of this change.')
    values=[]
    for code,q in t['days'].items():
        def change(key):
            return (five['scores'][key][2]-five['scores']['pitch'][2]-q['scores'][key][2]+q['scores']['pitch'][2])/(five['tests']-q['tests'])
        values.append([code,q['n']//61,*[per(q['scores'][k][2]/q['tests'],2) for k in ('pitch','direction','interval')],
                       f"{100*change('direction'):+.2f}",f"{100*change('interval'):+.2f}"])
    d.table(['Day','Clips','Pitch','Direction','Interval','Drop, dir.','Drop, int.'],values,
            [56,48,67,85,78,88,92],step=16.5)
    d.note('Last two columns show the change from pitch, in percentage points, after omitting that day’s sounds. Rival paths stay fixed. Every day deletion favours direction, even though only B1 and B3 improved. Equal day weights give 61.70% for direction and 56.32% for pitch.')
    d.callout('Even exact agreement can fail',
      'Require pitch, direction and interval to select the same flight and second on a screened signal. They answered 56,046,653 times, with 38,571,152 joint hits. After removing the correct flight they still answered 36,857,337 times. Five unrelated paths drew 267,188,276 answers in 1,404,847,080 tests.',warn=True)
    d.link('All clips, clock errors, removed flights, swaps and wrong-time controls',DOC+'tournament-check.md')


def timing_page(d,report):
    a=report['performance']
    d.page('System benchmark   /   Archived traffic','How fast can a local search be?',
           'Measure the same ordered results in a 935.6 MB day of civil flight reports.')
    d.para('Use the 15 December 2026 UTC archive. The previous search tested every one of 105,551 flight segments. A prefix index now narrows the candidates before the same checks and ordering. Build the index in memory after the user searches. Opening a region alone does not require it.')
    d.para('We compared 160 lookups and a reverse pass over the same inputs. Alternate which method runs first. Use prefixes drawn from callsigns, addresses, registrations and aircraft types, with 132 distinct queries. Check every returned identifier in order, up to the limit of 40 results. The two methods agreed throughout.')
    rows=[]
    for i,q in enumerate(a,1):
        for k,label in [('elapsed','Elapsed'),('cpu','Process CPU')]:
            old=q['queries']['scan'][k]
            new=q['queries']['indexed'][k]
            build=q['build'][k][2]
            rows.append([i,label,fmt(old[2]/1000,2),fmt(build/1000,2),fmt(new[2]/1000,2),fmt(new[1],2),fmt(q['speed'][k][1],2)+'×'])
    d.table(['Run','Measure','Scan, s','Setup, s','Index, s','P90, ms','Ratio'],rows,
             [42,112,72,76,72,72,68],step=18,left=(0,1),highlight=(0,2))
    d.note('Scan and Index give totals for 320 lookups. P90 is the 90th percentile per indexed query. Ratio divides the scan total by the indexed total plus the initial setup. The ratios exclude opening the archive. Index arrays required 5,722,832 bytes.')
    d.sub('Playback is a different cost')
    d.para('The directory used three reads totalling 4,411,807 bytes. Opening took 9.36 and 14.98 seconds. Four regional requests included one sampled window and one crossing the date line. The slowest initial request took 18.29 seconds. Every immediate repeat returned the same data with zero additional file reads. Each selected position agreed with its full track. Interpolation also withheld all six tested gaps.')
    d.sub('What the ratio cannot predict')
    d.para('We used Node 24.14.0 on a 10-core Apple M4 with 32 GiB of memory. The one-minute load average exceeded 340 at each start and end. Wall time here includes substantial scheduling delays. Two runs on one machine do not predict an individual user’s experience. Short sessions may spend most of their time building the index.')
    d.para('Fitting sound is a separate workload. A first 42-second synthetic pass took median process times of 1.34 and 1.42 seconds to rank after extracting pitch. Wall times were 44.13 and 45.90 seconds. The teaching example can use previously checked weights. Recalculate runs the search again.')
    d.link('Per-operation timing, reader checks and the local benchmark commands',DOC+'runtime-check.md')


def point_table(d,rows):
    result=[]
    for group,title,method in rows:
        v=group['scores'][method]
        result.append([title,group['answered'],*[fmt(x/100,2) for x in v['centimetres']],
                       *[fmt(x/1000,3) for x in v['milliseconds']],v['inside']])
    d.table(['Estimate','Answers','Med. m','P90 m','Med. s','P90 s','Joint'],result,
            [145,67,65,65,65,62,45],step=17,highlight=tuple(i for i,x in enumerate(rows) if x[2]=='phase'))


def local_page(d,report):
    d.page('New simulations   /   Continuous fit','Between grid positions and seconds',
           'Try a finer estimate for one supported region while keeping the original decision.')
    d.para('Take the first region’s displayed position and clock sample. Choose the lowest residual path and speed there for each pass. Keep the paths. Optimize the position, common clock and a separate effective sound speed for each pass. At every step subtract the mean corrected log frequency on each pass. The loss averages the two resulting mean squared residuals.')
    d.para('Use damped least squares with numerical derivatives and up to 24 updates. Allow one grid spacing per axis (312.5 m), two seconds and speeds of 333–347 m/s. The second estimator uses the phase derivative on isolated tonal peaks when the measurement screen passes. Check the new point against every original observation using both arrival implementations. Retain the grid point on failure.')
    d.sub('First locate the recorder, then reveal the key')
    d.para('Each of 24 new geometries has two 36-second passes eight minutes apart. Simulate the sound by bisecting the emission time. Offer one rival at the same height per pass. Repeat with varying source pitch, position and altitude errors and a timestamp bias on each pass. The local prediction seal precedes scoring. These are generated signals from a known family.')
    a=report['refinement']
    point_table(d,[(a[key],label+' / '+name,method) for key,label in [('perturbed','Perturbed'),('stable','Stable')]
                  for method,name in [('grid','grid'),('ridge','pitch'),('phase','phase')]])
    d.note('All estimates use the same answers within a condition. Distances are horizontal. Seconds give absolute clock errors. Joint counts results within both 250 m and two seconds. P90 is the observed 90th percentile by rank. Cells and clock intervals stay unchanged.')
    d.para('The perturbed phase estimate moved closer in 15 of 20 answers and farther away in five. It improved 14 of 20 positions over the pitch-only adjustment, yet its median error was larger. Three estimates touched a search boundary. Four pairs were declined. A smaller median did not rescue any additional joint misses in this group.')
    d.callout('A finer point can still be a false match',
      'Across the two conditions, ten of 48 swapped pairs returned an answer. Nine of these false matches also passed the phase adjustment. Removing the source or displacing a path by two hours yielded no combined answers.',warn=True)
    d.link('Inspect the starting probe and vary the speed or clock',SITE+'#refine')


def flight_changes(d):
    cases=json.loads((Path(__file__).resolve().parents[1]/'results/turning.json').read_bytes())['rows']
    y=d.y
    d.rectangle(L,y,SPAN,183,ALT)
    start=L+44
    step=(SPAN-60)/24
    def at(a):
        return y+144-a*112/700
    for k in [0,250,500,700]:
        v=at(k)
        d.text(start-7,v-4,str(k),8.4,BOLD,MUTED,'right')
        d.rule(start,v,R-15,v,LINE,.6)
    for i,r in enumerate(cases):
        u=start+(i+.5)*step
        if r['decision']=='answer':
            first,last=[at(r['errors'][k]['centimetres']/100) for k in ('phase','curve')]
            d.rule(u,first,u,last,MUTED,1)
            d.rectangle(u-2.65,first-2.65,5.3,5.3,WARN)
            dot(d,u,last,2.5,ACCENT)
        else:
            d.rectangle(u-4.8,y+139.5,9.6,9.6,ALT)
            d.rule(u-3,y+141,u+3,y+147,MUTED,1)
            d.rule(u-3,y+147,u+3,y+141,MUTED,1)
        d.text(u,y+151,str(i+1),7.6,BOLD,MUTED,'center')
    d.text(start,y+10,'Error in metres',8.5,BOLD,MUTED)
    d.rectangle(L+171,y+11,6,6,WARN)
    d.text(L+183,y+10,'Straight segments',8.6,BOLD,WARN)
    dot(d,L+293,y+14,3.2,ACCENT)
    d.text(L+302,y+10,'Smooth joins',8.6,BOLD,ACCENT)
    d.text(R-14,y+10,'×    Withheld',8.6,BOLD,MUTED,'right')
    d.text((start+R-15)/2,y+167,'Simulation number after 8200',8.5,BOLD,MUTED,'center')
    d.y+=191
    d.md+=['**Figure 15.** Absolute position error in metres before and after smoothing, by case.','',
           '| Case | Phase | Smooth |','| --- | ---: | ---: |']
    for r in cases:
        values=[fmt(r['errors'][m]['centimetres']/100,2) if 'errors' in r else '—' for m in ('phase','curve')]
        d.md.append('| '+str(r['seed'])+' | '+' | '.join(values)+' |')
    d.md.append('')


def turns_page(d,report):
    q=report['turning']
    d.page('Robustness   /   Independent generator','When the flight turns and climbs',
           'The waveform follows a continuous curve. The estimator receives only sparse, imperfect reports.')
    d.para('Solve the acoustic arrival equation by Newton iteration along a horizontal arc with constant turn rate and nonzero vertical speed. Check regularly spaced samples by bisection. The two tones drift and oscillate. Reports arrive at 3–7 s intervals with timing, position and height errors. Each rival shares the generating path’s observation times and heights.')
    d.para('Use the existing grid and local estimates. As a separate experiment, join positions by a cubic Hermite curve with tangents estimated from neighbouring slopes. Sample it at intervals of at most half a second. Keep gaps open. An adjusted point must still pass on the original straight segments.')
    point_table(d,[(q,v,k) for k,v in [('grid','Original grid'),('ridge','Local pitch'),('phase','Local phase'),('curve','Smoother path')]])
    flight_changes(d)
    d.note('Figure 15. Each vertical pair compares two estimates on the same simulated pair of flyovers. Eight pairs had no shared estimate. The first case worsens with smoothing. The next two show a refusal and an improvement.')
    d.para('Phase improved 12 of 16 positions over the grid. Smoothing improved ten over phase, but in clock error it gained eight and lost eight. The latter fails the stated criterion, which also requires more wins than losses. The original estimate can be best, as in case 8222.')
    d.callout('A clock fault that preserves motion',
       'Swapping the second sound or removing its source produced no answers in these cases. Shifting just the second flight by four seconds left eight false answers. All eight also passed the smoothing check.',warn=True)
    d.link('Inspect the first example with the four-second fault',SITE+'#clock-fault')


def held_page(d,report):
    g=report['unheard']
    d.page('Forecast   /   Withhold a whole pass','The wrong sound can also improve',
        'Withhold the second waveform. Can a place and clock estimated from pass one predict the second?')
    d.para('Freeze a forecast from the first grid, the length of the second window and all available second-pass paths. Predict 17 changes over six seconds, spaced across each 36-second recording. Dividing the later frequency by the earlier one cancels a constant source tone. Use all three candidate sound speeds and 256 samples from the joint grid. Retain only curves with uninterrupted coverage.')
    d.para('Use a second design spread across the declared position and time window for the traffic baseline. Replace just its positions or just its clocks for two more comparisons. Freeze every ensemble before grading any pitch on that pass. A swap must keep the forecast identical. The original location estimator can decline a pass for which this forecast can still be tested.')
    d.sub('Mean loss in pitch-change percentage points')
    labels=[('stable','Stable'),('perturbed','Perturbed'),('turning','Turning')]
    rows=[]
    for key,label in labels:
        for case,name in [('intact','Original'),('swapped','Swapped')]:
            q=g[key][case]
            s=q['scores']
            rows.append([label,name,q['observed']['graded'],*[fmt(s[m],2) for m in ('traffic','place','clock','both')],
                         q['paired'][0],per(q['band']['both']/q['pairs'])])
    d.table(['Family','Sound','N','Traffic','Place','Clock','Both','Wins','Inside'],rows,
             [80,78,30,57,54,57,52,55,60],step=17,size=9.1,left=(0,1),highlight=(4,5))
    d.note('N counts graded forecasts out of 24. Wins compares Both against Traffic, holding the sound fixed. Inside is the fraction of measured changes within the central 80% band of the joint forecast. Stable and perturbed share geometry. Intervals within a pass overlap.')
    d.para('For a change y, average its absolute difference from each prediction. Subtract half the average absolute difference between ordered pairs of predictions. This is the loss form of the continuous ranked probability score. Lower is better. Use the same measured times for every method. Average over time, then across cases.')
    d.callout('A good forecast need not identify its own sound',
        'The turning cohort gained on 21 of 23 original sounds and 21 of 23 unrelated sounds. Only 166 of 391 changes fell in its central 80% band. This band concerns pitch change. It cannot establish location coverage.',warn=True)
    d.para('A separate check pairs the two grids only at identical spatial probes, allowing independent clocks. With a four-second fault, 15 of 16 comparable sets included the planted offset. Only five modes hit it and three pointed the wrong way. Zero was outside the 90% set in only two of eight false answers.')
    d.link('Inspect all measurements and clock comparisons',DOC+'unheard-check.md')


def pairing_chart(d,q):
    y=d.y
    d.rectangle(L,y,SPAN,177,ALT)
    n=q['n']
    start=L+16
    step=135/n
    for i,j,v in q['margins']:
        for a,b,k in ((i,j,0),(j,i,1)):
            colour=ACCENT if v[k]>0 else WARN if v[k]<0 else MUTED
            d.rectangle(start+b*step,y+14+a*step,step-.62,step-.62,colour)
    for k in range(n):d.rectangle(start+k*step,y+14+k*step,step-.62,step-.62,LINE)
    x=start+154
    d.text(x,y+14,'Two scores on the same case pairs',11,BOLD,INK)
    for i,(key,name) in enumerate([('marginal','Above diagonal    /    Separate intervals'),
                                   ('coherent','Below diagonal    /    Whole curves')]):
        v=q['methods'][key]['all']
        share=(v[0]+.5*v[1])/sum(v)
        top=y+40+i*42
        d.text(x,top,name,9.1,BOLD,MUTED)
        d.rectangle(x,top+15,210,9,LINE)
        d.rectangle(x,top+15,210*share,9,ACCENT)
        d.rule(x+105,top+12,x+105,top+27,INK,1)
        d.text(R-23,top+9,per(share,2),15,BOLD,ACCENT,'right')
    d.rectangle(x,y+132,8,8,ACCENT)
    d.text(x+14,y+132,'Original wins',8.6,BOLD,INK)
    d.rectangle(x+93,y+132,8,8,WARN)
    d.text(x+107,y+132,'Swap wins',8.6,BOLD,INK)
    d.text(x+190,y+132,'Tick = chance (50%)',8.5,BOLD,MUTED)
    d.text(start,y+157,'Axes follow the same case order. Read two mirrored squares to compare one pair.',9,BOLD,MUTED)
    d.y+=184
    d.md+=['**Figure 16.** Original and swapped assignments above and below the diagonal use the same pairs. The table gives counts. The published score matrix permits exact reconstruction.','']


def assignment_page(d,report):
    groups=report['specificity']
    q=groups['new']
    d.page('Recognition   /   Exchange the sounds','Which forecast belongs to which sound?',
           'A two-way exchange cancels any fixed advantage for an easy sound or an easy forecast.')
    d.para('Given two forecasts and two sounds, add the two correct scores. Subtract the sum after exchanging the sounds. Each total contains both forecasts and both sounds once. Any additive contribution from a row or column of the score matrix cancels. A positive margin selects the original pairing. Ties get half credit.')
    d.para('The first rule uses the loss reduction over traffic for each interval separately. The second keeps all changes from a single path, position, speed and clock together. For each curve, exponentiate minus twice its mean squared log-ratio error divided by 0.022 squared. Take the logarithm after averaging over complete curves. Compare that log support with traffic alone. The scale is a model convention.')
    pairing_chart(d,q)
    d.note('Figure 16. A new set of turning flights. The earlier 24 cases motivated the comparison. The second group used new generator seeds and a fixed rule. Every forecast within a group was locked before grading second-pass measurements.')
    def line(key,name):
        v=groups[key]
        def matches(m,kind):
            a,b,c=v['methods'][m][kind]
            return fmt(a+b*.5)+' / '+fmt(a+b+c)
        return [name,v['n'],matches('marginal','all'),matches('coherent','all'),
                matches('marginal','disjoint'),matches('coherent','disjoint')]
    d.table(['Group','Used','Interval','Curve','Disjoint, I','Disjoint, C'],
            [line('discovery','Earlier'),line('new','New')],[100,66,90,85,90,90],step=18,highlight=(1,))
    d.note('Correct assignments / total. Used counts scorable cases out of 24. The last columns pair adjacent cases in the original roster without reuse. All other pairs overlap, so the number of pairs cannot stand in for sample size.')
    m=q['methods']['coherent']
    first=sum(v==[1,1] for v in m['row_ranks'])
    ok='passed' if q['consistent'] else 'did not pass'
    d.callout('Discriminating a pair is easier than finding the source',
        f"The new comparison {ok} the requirement of a positive change overall and after excluding any one case. Whole-curve gain placed the correct sound strictly first for {first} of {q['n']} forecasts when every usable sound competed. This experiment supplies no field accuracy estimate.",warn=True)
    direct=q['methods']['log']
    d.note(f"Without subtracting traffic-only support, the secondary curve score chose {direct['all'][0]} of {q['pairs']} new pairs correctly, including {direct['disjoint'][0]} of {q['fixed']} disjoint pairs. The gain comparison above was the planned test.")
    d.link('Choose two cases and inspect the exchange',SITE+'explorer.html#exchange')
