"""Editable manuscript. Rebuild from public data only with python manuscript/paper.py."""
from pathlib import Path
import argparse
import csv
import json
from layout import Paper,fmt,per,ACCENT,INK,MUTED,WARN

ROOT=Path(__file__).resolve().parents[1]
DB=ROOT/'results'
URL='https://github.com/nazeeh111/Skyharmonic'
SITE='https://nazeeh111.github.io/Skyharmonic/'
POLICY={'next':'Next pass','geometry':'Geometry','uncertainty':'Uncertainty','all':'All usable'}
METHOD={'chance':'Uniform','traffic':'Traffic only','time':'Event time','endpoint':'Endpoint','curve':'Full curve'}
CONTROL={'wrong':'Wrong time','swap':'Swapped sound','missing':'Missing track'}
BENCH={'reference':'Reference','dopplerprint':'DopplerPrint','unheard':'Unheard','consensus':'Consensus'}
read=lambda file:json.loads((DB/file).read_text(encoding='utf-8'))
p=read('pathak.json')
a=p['alignment']
gate=a['held_day_gate']
w=read('witness.json')
det=read('anonymous.json')
fit=read('refit.json')
wave=read('waveforms.json')
orig=wave['shape']
sound=wave['raw']
event=read('event.json')['cohorts']
fig=read('figure-tracks.json')
fort=fig['comparison']
study=read('study.json')
sim=read('replay.json')['cohorts']
v=sim['virtual']
main=v['policy']['uncertainty']
lower=lambda x:fmt(x,1)
interval=lambda xs:'–'.join(per(x,0) for x in xs) if xs and xs[0] is not None else '—'
fr=lambda d:f"{d['answers']} / {d['n']}"
pair=lambda u:f"{u['hits']} / {u['answers']}"
cases=list(csv.DictReader((DB/'ledger.csv').open(encoding='utf8')))
full=all((DB/k).is_file() for k in ['traffic.json','background.json','background-long.json','background-ledger.csv','background-long-ledger.csv'])
if full:
    traffic=read('traffic.json')
    short=read('background.json')
    long=read('background-long.json')
    assert traffic['source_complete'] and all(not z['pilot'] and z['n']==32 for z in (short,long))


def refit(d):
    d.page('04B   /   Published vectors','Recovering all 40 measured curves',
           'The publisher released plots as vector graphics. Their drawn markers supply a way to check the reported fits without a second round of frequency selection.')
    val=fit['extraction']
    profile=fig['validation']
    knot=profile['original_comparison']
    d.para(f"Both version 2 PDFs matched the checksums on Zenodo [4]. We calibrated the grid lines against numeric tick labels and read the center of each circular marker. The {fmt(fit['points'])} points in 40 panels matched all published case counts. The second PDF reproduces the same points with a different time origin. Maximum cross-document discrepancy was {fmt(profile['max_marker_disagreement_hz'],6)} Hz.")
    d.table(['Independent comparison','Support','Largest absolute discrepancy'],[
        ['CSV versus marker times',fmt(val['points'])+' points',fmt(val['max_s']*1000,4)+' ms'],
        ['CSV versus marker frequency',fmt(val['points'])+' points',fmt(val['max_hz'],7)+' Hz'],
        ['KML versus emission time',str(knot['interior_knots'])+' knots',fmt(knot['max_time_s'],5)+' s'],
        ['KML versus horizontal range',str(knot['interior_knots'])+' knots',fmt(knot['max_horizontal_range_m'],3)+' m'],
        ['KML versus height',str(knot['interior_knots'])+' knots',fmt(knot['max_height_m'],4)+' m']],
        [203,113,198],left=(0,1,2),step=17)
    d.note('The comparison uses 12 checksum-paired cases. Conversion choices were informed by this overlap. A later test covered all 40 original curves. Error against the original KML concerns range from the supplied reference, never an estimate of the recorder location.')
    d.sub('Refit and prediction through a missing middle')
    d.para('We fit four free parameters by unweighted least squares on frequency in hertz. These were source tone, speed, closest slant distance and reception time at closest emission. We used two initial distances, selecting the converged solution with lower residual. Neither starting values nor bounds use a reference track or published fit.')
    prop=fit['propagation']
    instant=fit['instant']
    def model(name,g):
        return [name,g['fit'],fmt(g['speed_ape']['median'],2),fmt(g['slant_ape']['median'],2),
                fmt(g['rms_hz']['median'],2),fmt(g['holdout_rms_hz']['median'],2)]
    d.table(['Model','Fits','Speed, %','Slant, %','Fit RMS, Hz','Omitted RMS, Hz'],[
        model('Travel time',prop),model('Instantaneous',instant),
        ['Constant tone',40,'—','—','—',fmt(fit['constant_median_hz'],2)]],[124,42,73,70,93,112],step=18)
    d.note('Each entry is a median over cases. Speed and slant use absolute percentage error against the published aircraft measurements. The instantaneous fit sets arrival and emission times equal. The constant baseline is the mean training frequency.')
    d.para(f"Maximum differences from Method II were approximately {fmt(prop['speed_difference_kmh']['maximum'],5)} km/h and {fmt(prop['slant_difference_m']['maximum'],4)} m. Withholding the middle fifth of each duration removed {fmt(fit['held_points'])} markers. Travel time beat a constant prediction on {fit['lower_than_constant']} curves and the instantaneous fit on {fit['lower_rms_propagation']} of {fit['n_paired']}. One propagation fit reached a bound in this interpolation test and was retained.")
    d.note('Agreement verifies a numerical reproduction on the same upstream selections. It cannot validate the underlying choice of harmonic, the raw audio detector or the physical accuracy of the idealized flight model.')


def forty(d):
    d.page('05B   /   Larger comparison','Forty candidates under a shared clock',
           'The second Zenodo document gives ground paths and profiles of height and speed in a local frame. Each panel uses its own fixed, published reference.')
    data=fig['validation']
    d.para(f"We reconstructed {data['vertices']} vertices on 40 paths, including clipped endpoints. The speed and height panels are drawn in arrival time. We subtract slant distance divided by 340 m/s, then choose the alternating sequence of vertices that agrees best with interior chord speeds and midpoint times. This choice uses the plotted geometry. No frequency fit selects the vertices.")
    d.para('The largest median absolute log speed residual was 0.0022 and the largest median time discrepancy at midpoints was 0.0011 s. We required these errors to be below 0.03 and 0.20 s respectively. The published profiles lack the original out-of-window track. Their errors and coverage differ from those of full KML files.')
    d.sub('Central 24 s, all candidates aligned by clip midpoint')
    d.bars([('Correct first choice',fort['correct'],ACCENT),('Correct track absent',fort['missing_answer'],WARN),
            ('Swapped curve',fort['swapped_answer'],WARN),('Two-hour shift',fort['wrong_time_answer'],MUTED)],denom=40,reference=1)
    d.note('Figure 3. Each row uses 40 comparisons. The first bar counts correct accepted choices. The next three count false acceptances. The dashed line is one hit in 40 under a uniform choice. The swap checks a particular wrong pairing, while the omission test searches the 39 remaining profiles.')
    d.para(f"The original gate accepted {fort['paired_match']} of the 40 labeled pairs when tested alone. Searching all candidates yielded {fort['answer']} answers and {fort['correct']} correct choices, versus {fort['expected_chance_hits']:.0f} expected by chance. The median number of other passing profiles was {fmt(fort['median_accepted_alternatives'])}. The 9,999-permutation diagnostic gave p = {fort['permutation_p']:.4f}.")
    d.para(f"A two-hour shift left no temporal support. In a separate check on the known pair we injected one integer offset per curve, uniformly between –30 and +30 seconds. The recovered shift was within 2 s in {fort['jitter_within_2s']} of 40, with median absolute residual {fmt(fort['jitter_median_s'])} s. This tests internal timing recovery on plots already aligned by the publisher.")
    d.callout('The low-error rule rarely identifies absence',
              f"With the correct track removed, {fort['missing_answer']} of 40 searches still returned a match. The held-day rule retained {fort['strict_hit']} correct answer in {fort['strict_answer']} positive call, with {fort['strict_omit']} answer on missing-profile trials. A single retained success cannot establish reliability.",True)


def curve_appendix(d):
    marks=fit['cases']
    decisions=fort['cases']
    for first,appendix_letter in [(0,'D'),(20,'E')]:
        d.page('Appendix   /   '+appendix_letter,
               'Published-curve checks  '+('01–20' if first==0 else '21–40'),
               'Z codes identify the same plots in both documents. All curve and flight-profile calculations use the supplied references.')
        data=[]
        for row,paired in zip(marks[first:first+20],decisions[first:first+20],strict=True):
            assert row['id']==paired['id']
            g=row['propagation']
            label=lambda flag:'yes' if flag else '—'
            data.append([row['id'],row['points'],fmt(g['speed_ape'],1),fmt(g['slant_ape'],1),fmt(g['rms_hz'],2),
                         fmt(g['holdout_rms_hz'],2),fmt(paired['rank']),paired['accepted_rivals'],
                         label(paired['correct']),label(paired['swapped_answer']),label(paired['missing_answer'])])
        d.table(['Code','Pts','V, %','R, %','Fit','Gap','Rank','Rivals','Hit','Swap','Omit'],data,
                [47,44,49,49,50,51,42,48,39,46,49],step=18,size=9.0)
        d.note('Pts is the number of recovered frequency samples. V and R are absolute percentage errors against flight measurements. Fit and Gap give RMS in hertz for the propagation-aware model on all points and on the withheld middle fifth, respectively.')
        d.note('Rank and Rivals refer to the central 24-second comparison. Rivals counts additional candidates passing the rule. Hit requires the correct candidate to rank first and pass. Swap and Omit are false acceptances. A dash in a flag column means no.')
        if first==0:
            d.callout('All exclusions remain visible','Neither the complete fit nor the internal interpolation exercise lost a case. The time-shift control had no supported profiles, so its zero false answers carry little weight. Per-case losses, support, offsets and strict decisions are available in the public result tables.')
        else:
            d.table(['Day group','Curves','Hits','Swap calls','Omit calls','Strict hits','Strict omit'],
                    [[k,g['n'],g['correct'],g['swapped_answer'],g['missing_answer'],g['strict_hit'],g['strict_omit']]
                     for k,g in fort['by_day'].items()],[80,65,52,78,78,76,85],step=13.5,size=8.5)


def title(d):
    d.page('Research report   /   December 2026','What does an aircraft sound add to a traffic record?',
           'Skyharmonic  ·  Civil flight playback and an offline test of Doppler evidence',cover=True)
    d.sub('Abstract')
    d.para('A passing aircraft can leave both a timed position report and a change in pitch. We asked when that sound distinguishes candidate tracks after accounting for the information in the clock. We rescored two published archives, tested forward predictions at supplied references, and replayed time-limited decisions with virtual listeners. These experiments answer different questions.')
    v0=sound['cohorts']['30']['summary']
    q=event['30']['methods']
    d.para(f"With ±30 s of clock error the original clip windows distinguished all 40 passages. After aligning five candidates at their midpoints, a direct spectral comparison of the middle 24 s ranked the correct flight first in {per(v0['rates']['spectrum'])} of assignments. Peak energy timing gave {per(v0['rates']['peak'])} and chance was 20%. A separate fit using the publisher’s selected tones reached {per(q['curve']['rate'])}.")
    d.callout('Ranking and rejection differ',
        f"The automatic rule with abstention answered for only two recordings, both from one day. It was correct on {per(v0['precision'])} of its answers. In a separate comparison of measured curves and 40 original tracks, the initial rule gave {orig['correct']} correct first choices and still answered {orig['missing_answer']} times after the correct track was removed.",True)
    d.sub('Three distinct questions')
    d.table(['Question','Evidence','What can be evaluated'],[
        ['Was sound informative?','40 recorded flyovers','Association under controlled timing'],
        ['Did a method decline?','15,276 released benchmark rows','Answers, misses and corrupted inputs'],
        ['Which pass to inspect?','Virtual listeners and delayed reports','Wait, area, compute and abstention']],
        [145,167,202],left=(0,1,2),step=20)
    d.para(f"In the 20 constructed checks the uncertainty rule answered {main['answers']} times, with median error {fmt(main['median_m'])} m and P90 {fmt(main['p90_m'])} m among answers. The outcomes depend on the constructed geometry and event model. "+
           (f"On independent traffic with simulated sound it answered {short['policy']['uncertainty']['answers']} of 32 windows." if full else 'The independent full-day traffic check is in progress.'))
    d.note('Field status · Zero enrolled development sessions and zero blind field trials have been scored. There is no claim of field accuracy, external preregistration, or reliability on unknown recordings.')
    d.link('Interactive explorer and trial browser',SITE)
    d.link('Source, protocols, outcome tables and reproduction instructions',URL)


def evidence(d):
    d.page('01   /   Evidence','What each archive contributes',
           'We report each collection separately. Several denominators overlap.')
    d.sub('Two study designs')
    d.para('AircraftWitness [1, 2] evaluates localization against controls in a 20 km square. Its fresh cohort uses 300 s of clock slack. We validated published result rows and counted answers and errors, with no attempt to recover the location of any recording. The release distinguishes targeted clips, random recordings and fitted legacy cases.')
    d.para('Pathak [3, 4] supplies measurements for 40 selected flyovers in the Livermore region. We used the declared 20 × 20 km frame containing the two author-supplied references. The archive window runs from 9 May 2026 at 00:00 UTC to 18 May at 00:00 UTC, exclusive. The clips span six dates. We held the references fixed throughout.')
    d.table(['Input','Count','Operation','Boundary'],[
        ['Release score rows','15,276','Independent recount','No media processing'],
        ['Pathak table','40','Paired error, signature tests','Reported estimates'],
        ['Published vector panels','40','Refit and 40-way test','Reconstructed profiles'],
        ['Frequency plus KML',str(a['n']),'Clock and propagation fit','Given references'],
        ['Paired waveforms','40','Direct spectral comparison','Given references'],
        ['Anonymous waveforms','12','Tone detection, null tests','No joining to tracks'],
        ['Selected time bins','25','Playback at published times','Constructed geometry'],
        ['Development + check','12 + 20','Selection and scoring','Virtual listeners'],
        ['Independent traffic','32' if full else 'Pending','Consecutive 45 min windows','Simulated acoustics'],
        ['Field sessions','0','Future custody protocol','No measurements']],
        [126,54,165,169],left=(0,2,3),step=18)
    d.sub('Acquisition and scope')
    d.para('We verified the version 2 table by digest and checked all 40 slant distances against the benchmark. A credited subset [5] supplied 12 track pairs and one WAV for the first check. The anonymous detector exercise [6] overlaps that set. The full study uses all 40 passages from the original ZIPs [11].')
    d.callout('Which versions were tested?','The full experiment uses version 1 recordings and tracks with the publisher’s version 2 reference table and first-sample times. We checked every original frequency marker against version 2. The second raw ZIP was unavailable, so exact PCM identity across editions remains open.')
    d.note('All audio calculations took place offline. The release excludes waveforms, recorded spectrograms, aircraft tracks, recorder coordinates, absolute clip times and identifying metadata.')


def benchmark(d):
    d.page('02   /   Published outcomes','What survives the controls?',
           'We recomputed raw counts in 876 fresh and 14,400 end-to-end rows. Each cell gives hits within 1 km divided by answers unless stated otherwise.')
    d.sub('Fresh set · 73 clips at 24 places, per condition')
    d.table(['Method','Recorded','Wrong time','Swap','Hit places','Place rate, 95%'],
        [[label,pair(g['P']),pair(g['W']),pair(g['A']),f"{g['P']['groups_with_hit']} / 24",interval(g['P']['place_hits_wilson95'])]
         for k,label in BENCH.items() for g in [w['fresh'][k]]],[115,79,78,65,78,99],step=16)
    d.para('DopplerPrint hit four places. Reference hit two places and one under wrong time. Wilson intervals describe the fraction of places with a hit. Many clips produced no answer.')
    d.sub('End-to-end set · 1,600 packets per method and condition')
    e=w['e2e']
    d.table(['Method','Recorded','Wrong time','Swap','Missing P / W / A'],
        [[BENCH[k],pair(g['P']),pair(g['W']),pair(g['A']),' / '.join(str(g[i]['missing']) for i in 'PWA')] for k,g in e.items()],
        [113,76,90,65,170],step=18)
    d.note('P is original, W wrong time, A swapped audio. Only 997 P/W and 599 P/A pairs per method have both runs available. Missing executions are distinct from a negative detection. Statuses are in results/witness.json.')
    d.sub('Legacy comparison · 40 selected cases, 2 s protocol')
    aliases={'dopplergeist':'Dopplergeist','ours_planes':'Planes'}
    def label(name):
        return ('DopplerPrint / package' if 'PyPI' in name else 'DopplerPrint / source') if name.startswith('dopplerprint') else aliases[name.split()[0]]
    d.table(['Published method','Answers','Hits at 1 km','Median, m','P90, m','Runtime, s'],
        [[label(k),g['answers'],g['hits1km'],fmt(g['median_m']),fmt(g['p90_m']),fmt(g['median_runtime_s'],2)]
          for k,g in w['livermore_legacy_2s'].items()],[157,64,77,76,68,72],step=17)
    d.note('Runtime is the reported median on different machines. A separate 360-case table gives the center one hit, DopplerPrint 29, Reference 21 and Unheard 12. We keep cohorts separate.')
    d.callout('Chance benchmark','In 400 km² a uniform independent point has at most pi/400, or 0.785%, probability of lying within 1 km of a fixed point. Summing the chance of at least one hit over the observed clip counts gives at most 0.57 hit places in 24 if every clip gets a guess. Repeated geography and selective answering limit this analogy.')


def signatures(d):
    d.page('03   /   Published Doppler estimates','What happens when time cannot decide?',
           'The released measurements let us remove the clock advantage without locating any recorder.')
    d.sub('Error against the reported flight parameters')
    rows=[]
    for k,label in [('speed','Speed'),('slant_range','Slant range'),('height','Derived height')]:
        z=p['published'][k]
        aa,b=[z['methods'][m] for m in ('MI','MII')]
        rows.append([label,z['paired_n'],fmt(aa['paired_median_ape'],2),fmt(b['paired_median_ape'],2),
                      str(aa['missing'])+' / '+str(b['missing']),fmt(z['day_mean_improvement_pp'],2),fmt(z['sign_flip_one_sided'],4)])
    d.table(['Measure','Pairs','End, %','Curve, %','Missing E / C','Gain, pp','Flip p'],rows,[105,43,61,67,90,80,68])
    d.note('Paired median absolute percentage errors use only common observations. E denotes Method I, the endpoint method. C denotes Method II, the whole-curve fit. Gain averages the within-day mean differences over six days. The one-sided sign-flip diagnostic enumerates 64 signs per measure. Small day counts and multiple tests limit inference.')
    d.para('Reported heights depend on the known cross-track offset. We excluded them from the acoustic signature. For candidate j we compared the log speed ratio and log slant-distance ratio, scaled by 0.20 and 0.35, with smallest squared distance winning. The source estimates may reflect upstream tuning.')
    d.sub('One true passage, four distractors')
    m=p['signatures']['methods']
    d.bars([('Time alone',m['traffic_time']['tied_five_top1'],MUTED),
            ('Endpoint',m['MI']['tied_five_top1'],INK),('Full curve',m['MII']['tied_five_top1'],ACCENT),
            ('Full curve, swapped',m['MII']['tied_five_swapped_top1'],WARN)],reference=.2)
    d.note('Figure 1. Correct first choices, with dashed line at uniform chance (20%). The same tie ordering is used for each rule. Swaps rotate the acoustic measurements by one case in UTC order.')
    d.para('With the original clip starts, one seeded uniform shift in ±30 s per clip left no competing windows. All 40 time-only choices were correct. For the stress test we drew 512 partitions of the 40 records into groups of five, assigning one time to each group. These assignments reuse the same records and are statistically dependent.')
    d.para('Across partitions, the central 90% of full-curve hit fractions ranged from 67.5% to 82.5%. Without time, among all 40 choices, the full curve picked 14 correctly, the endpoint signature four and the random order one. The time-only result on the separated windows says little about a complete local traffic stream.')
    d.note('All-pairs scores and simulation seed are in results/pathak.json. The partition ranges describe sensitivity to grouping, not uncertainty over future recordings.')


def timing(d):
    d.page('03B   /   Timing sensitivity','How much is left after event timing?',
           'In a second comparison every informed rule knows the same sound arrival time. Only the spectral features vary.')
    d.para('We realigned all 40 clips at their midpoints. For each of 512 new partitions into sets of five we jittered the observed arrival uniformly within ±30 s, then repeated with an exact clock. The true profile was included in every contest. Repeated rankings of the same passages measure sensitivity to the comparison set.')
    d.sub('Which track came first?')
    u=event['30']['methods']
    z=event['0']['methods']
    labels={'clock':'Common midpoint','event':'Fitted arrival alone','endpoint':'+ Published endpoints','speed':'+ Fitted speed','slant':'+ Fitted distance','curve':'+ Both fitted values','swap':'+ Both from another pass'}
    d.table(['Information','±30 s','Exact UTC','Rescues','Harms','Mean rank'],[
        [label,per(u[key]['rate']),per(z[key]['rate']),fmt(u[key]['rescued']),fmt(u[key]['harmed']),
         fmt(u[key]['mean_rank'],2)] for key,label in labels.items()],[161,61,74,70,65,83],highlight=(5,))
    d.note('Rows beginning with + each start from fitted arrival alone. Rescues count wrong first choices that became correct and harms count the reverse, over 20,480 rankings at ±30 s. Rank 1 is best. The swapped pair comes from a disjoint set of five. It preserves the original arrival cue.')
    d.para('A nonlinear acoustic fit gives the time of arrival of the sound emitted at closest approach. Compare this with the arrival expected for each candidate at the publisher’s reference. On chords of up to 40 s, find the nearest supported point in three dimensions and add its slant distance divided by 340 m/s to its emission time.')
    d.para('For each candidate, integrate a Gaussian timing error of width 1.95 s over the clock distribution. Add the negative log likelihood to the squared log-ratio score from the previous page, scaled by one half. A shared random ordering breaks ties. Without an event time the common midpoint cannot distinguish the five profiles.')
    gain=u['curve']
    d.callout('Timing and spectral information are complementary',
        f"Adding refitted speed and slant distance improved first choices by {fmt(gain['gain_pp'],1)} percentage points under clock uncertainty and {fmt(z['curve']['gain_pp'],1)} points with exact UTC. All six source days improved. At ±30 s the range was {fmt(gain['day_gain_range_pp'][0],1)} to {fmt(gain['day_gain_range_pp'][1],1)} points.")
    d.note('Exploratory comparison. The event time itself uses sound. The original windows were already selected and the parameters were already visible. These 40 known passages cannot measure open-world rejection, independent recorder accuracy or population-level uncertainty. See docs/event-design.md and results/event.json.')


def alignment(d):
    d.page('04   /   Forward model','From an emitted tone to an arrival',
           'The recorded clock and the position report refer to different events. Sound takes time to reach a stationary receiver.')
    d.para('Let u be emission time, x(u) a local position relative to the published reference, R its Euclidean length, c sound speed, and delta a recording clock offset. Positive radial velocity points away. For constant source frequency f0, the predicted frequency follows the derivative of arrival time.')
    d.equation('t = u + R(u) / c + delta       R(u) = norm(x(u))',
               'f(t) / f0 = c / (c + dot(x(u), v(u)) / R(u))')
    d.para('Convert positions to a short WGS84 tangent plane and subtract the published elevation. Solve for emission time by three Newton updates on each supported chord. Velocities use finite differences on contiguous track segments. No derivative or interpolation may bridge a gap above 40 s. The model omits wind, refraction, terrain and changes in engine speed.')
    d.para('Profile a constant log source frequency on up to 96 evenly indexed ridge points. Try 61 shifts from –30 to +30 seconds in one-second steps at 333, 340 and 347 m/s. Require support of 85% or more. The loss is the root mean squared log residual plus 0.05 times the unsupported fraction. The initial gate requires loss at most 0.03 and log-frequency span above 0.06.')
    d.spectrum(study['demo'])
    d.note('Figure 2. Synthetic example only. Vertical scale in hertz, horizontal scale in arrival seconds. Gold is the predicted pitch. The input tone is 192 Hz, speed 85 m/s, perpendicular distance 1,350 m and c is 340 m/s. No recorded spectrogram is published.')
    d.sub('Waveform check at a supplied reference')
    wav=a['waveforms'][0]
    d.para(f"A 4,096 Hz mono signal gives a 0.75 s Hann window, a 0.25 s hop and 1 Hz FFT spacing. We subtract bin and frame medians. In the first subset’s paired waveform, a profiled predicted curve scored {fmt(wav['forward']['score'],3)} above adjacent frequency bands, versus {fmt(wav['reversed']['score'],3)} with the curve reversed in time. This is a single descriptive contrast.")
    d.note('The ridge detector traces a path through 55–950 Hz and fits a constant-speed curve with robust loss. It produced candidates on seven of twelve anonymous originals and on zero reversed or phase-randomized versions. These transformations test detector behavior on selected material. They cannot estimate false alarms in ambient field audio.')


def associations(d):
    d.page('05   /   Association tests','The initial 12-track comparison',
           'To remove absolute time as a clue, we compared every measured curve to every candidate trajectory using elapsed time from each clip start.')
    d.para(f"The initial rule chooses the lowest penalized loss and checks its spectral span. It returned {a['accepted']} answers for {a['n']} curves. The true track had adequate temporal support in {a['supported']} cases. On those tracks, median log RMS × 100 was {fmt(a['median_residual_pct'],2)}. The median width of offsets within 0.005 of the best loss was {fmt(a['median_clock_span_s'],1)} s.")
    yes=lambda x:'yes' if x else '—'
    data=[[u['id'],u['points'],per(u['bracket_support'],0),fmt(u['residual_pct'],2),fmt(u['penalized_loss_pct'],2),
          fmt(u['rank']),yes(u['identified']),yes(u['swapped_answer']),yes(u['missing_answer']),yes(u['held_day_missing_answer'])]
          for u in a['per_trial']]
    d.table(['Case','Pts','Support','RMS','Loss','Rank','Hit','Swap','Omit','Strict omit'],data,
            [44,46,61,52,53,44,40,46,49,79],size=9,step=16)
    d.note('RMS and loss are 100 times log-frequency error and penalized error respectively. Rank, support and residual refer to the true pair. A dash in a numerical column denotes no supported fit. In a yes/no column it denotes no. Swap and omit flag erroneous acceptances under corruption. Case codes carry no recording names.')
    d.sub('Three attempts to break the association')
    d.para(f"Shifting elapsed times by two hours gave {a['wrong_time_answers']} matches, but only {a['wrong_time_support']} comparisons retained support. Rotating the observed curves against the fixed paired tracks gave {a['swapped_answers']} accepted pairs. Removing the true candidate and ranking the rest produced {a['missing_track_answers']} false acceptances. A time check alone is an easy negative control.")
    d.para(f"With a uniformly permuted true column, the expected number of top choices was {a['expected_random']}. In 9,999 seeded permutations the plus-one tail fraction for {a['association_hits']} or more correct answers was {a['permutation_p']:.4f}. Shared days, aircraft and selection violate strong exchangeability assumptions. This is a conditional diagnostic.")
    d.callout('Exploratory rejection after inspecting the failure',
       f"Leave one of {gate['days']} dates out. Require a loss smaller than every supported mismatched pair from the other dates and a runner-up loss above 1.5 times the best. The rule retained {gate['correct']} correct answers in {gate['answers']} positive calls. It still made {gate['missing_answers']} false calls when the true track was absent. This revision requires independent evaluation.",True)


def recorded(d):
    d.page('05C   /   Direct measurement','Back to the recordings',
           'The full audio test follows the published-curve analysis. Both use the same 40 passages at known research references.')
    x=sound['signals']
    a0=wave['input_audit']
    d.para(f"The four version 1 archives [11] passed their size and MD5 checks. The {a0['track_hashes']} original KML files matched the reference hashes in AircraftWitness. All {fmt(a0['points'])} original CSV markers agree with the version 2 frequency plots within {fmt(a0['max_marker_s']*1000,4)} ms and {fmt(a0['max_marker_hz'],6)} Hz. All measured points fall inside the corresponding WAV using the version 2 sample origin.")
    d.sub('The original tracks change the controls')
    keys=['supported','paired_match','correct','swapped_answer','missing_answer','wrong_time_supported','wrong_time_answer']
    labels=['Paired track supported','Paired curve passes','Correct first choice','Swapped curve accepted','Own track removed, any answer','Two hours late, track supported','Two hours late, any answer']
    d.table(['Central 24 seconds of selected ridge','Plot profiles','Original KML'],[
        [label,fort[k],orig[k]] for label,k in zip(labels,keys)],[270,115,129],step=17)
    d.note('All rows have 40 opportunities. These comparisons use published frequency selections, allowing ±30 s and three sound speeds. Swaps are assigned to the source signal day. Restricting the plots to the interval on the page limits both support and false matches.')
    d.callout('Do not assume that a wrong time makes a match impossible',
        f"Our first run stopped when we discovered original tracks with observations two hours later. We removed the assumption, retained all later comparisons and found {orig['wrong_time_answer']} false answers among {orig['wrong_time_supported']} supported pairs. The clipped plots could never expose this failure.",True)
    d.sub('Starting from samples only')
    d.para(f"On whole recordings, the prespecified ridge detector found a candidate in {x['candidate']} of 40, versus {x['reversed']} reversed and {x['phase']} phase-randomized recordings. Among detections, median absolute errors were {fmt(x['speed_pct']['median'],1)}% in speed and {fmt(x['range_pct']['median'],1)}% in slant. These conditional errors omit every failed detection.")
    d.para(f"At the supplied clock, {x['nominal_pairs']} whole recordings had adequate temporal support. Forward spectra beat the reversed path in {x['beats_reversed']} and a static tone in {x['beats_constant']}. Median scores in the same order were {fmt(x['forward'],3)}, {fmt(x['reverse_path'],3)} and {fmt(x['constant'],3)}. These are relative contrasts, without physical amplitude calibration.")
    d.note('We compared the same admissible ratios in each fixed-track control. A frame must have a bracket no longer than 40 s and a predicted frequency multiplier between 0.50 and 1.55. Each score requires at least 80% frame support.')


def spectra(d):
    d.page('05D   /   Direct comparison','Can sound choose among five tracks?',
           'Use only the central 24 seconds of the waveform. Remove absolute time and compare aligned recording midpoints. Each candidate set contains one correct track.')
    nominal,exact=[sound['cohorts'][s] for s in ('30','0')]
    x,y=nominal['summary'],exact['summary']
    d.para('Each of 40 recordings gets one seeded integer clock error in ±30 s. Reuse the same error across 512 partitions into groups of five, then repeat with no error. The common midpoint gives a random order. The support rule counts admissible offsets. Peak time uses the loudest second. For detector misses use the same random order.')
    methods={'clock':'Common midpoint','support':'Track support only','peak':'Peak energy time','event':'Detected arrival','features':'Arrival, speed and distance','spectrum':'Spectrogram against track'}
    d.table(['First-choice rule','±30 s hits','±30 s rate','Exact hits','Exact rate'],[
        [label,fmt(x['hits'][k]),per(x['rates'][k]),fmt(y['hits'][k]),per(y['rates'][k])] for k,label in methods.items()],
        [186,85,81,81,81],highlight=(5,),step=17)
    d.note(f"Each column has {fmt(x['queries'])} rankings from 40 recorded passes. Chance is 20%. The detector found a tone in {sound['signals']['short_candidate']} central clips. On those same detections at ±30 s, timing reached {per(x['detector_time'])} and adding speed and distance reached {per(x['detector_features'])}.")
    d.para('Profile the emitted tone at 3 Hz steps from 70 through 979 Hz and test every integer shift. Sample the spectrogram every half second. Score the local five-bin maximum minus the nonnegative mean of the two flanks at ±12 Hz. Require both track support and in-band support on 80% of frames. Missing frames contribute zero.')
    d.para(f"At ±30 s the spectrum corrected {fmt(x['rescued'])} wrong peak-time rankings and lost {fmt(x['harmed'])} correct ones. The net change was {fmt(x['gain_pp'],1)} points. It was positive on {nominal['positive_days']} of six days, ranging from {fmt(nominal['gain_range_pp'][0],1)} to {fmt(nominal['gain_range_pp'][1],1)} points. Repeated candidate sets describe this archive only.")
    d.sub('Allow the system to abstain')
    d.table(['Clock','Answers','Correct','Declined','Omitted','Swaps','Late / supported'],[
        [label,fmt(r['answers']),fmt(r['correct']),fmt(r['queries']-r['answers']),fmt(r['omitted']),fmt(r['swapped']),fmt(r['late'])+' / '+fmt(r['late_supported'])]
        for label,r in [('±30 s',x),('Exact',y)]],[65,68,67,70,68,60,116],step=17)
    d.note('Require a unique winner above every off-pair score from other days. Exclude both signal and candidate on the test signal’s day when fitting that threshold. Omitted and Swaps count false answers over all groups. Late uses only groups with support two hours later. The donor belongs to a disjoint group and retains its clock and day.')
    loo=[(x['hits']['spectrum']-a0['hits']['spectrum'])/(x['queries']-a0['queries']) for a0 in nominal['days'].values()]
    d.note(f"Removing one day at a time leaves spectral accuracy between {per(min(loo))} and {per(max(loo))}. Only Z10 and Z11 from day B4 received answers, both in every grouping. That concentration limits generalization.")
    d.note('Exploratory estimates. Earlier results and the composition of the cohort were visible. Some candidate flights overlap across day splits. No field localization was attempted.')


def sound_ledger(d):
    d.page('Appendix   /   H','Direct waveform ledger',
           'One row per recording. Day codes group passages by the publisher’s UTC day. No waveform, flight identifier or site coordinate appears here.')
    records=sound['cohorts']['30']['rows']
    rows=[]
    for a0,b in zip(sound['rows'],records,strict=True):
        assert a0['id']==b['id']
        mark=lambda cond:'Yes' if cond else '—'
        rows.append([b['id'],b['block'],mark(a0['candidate']),mark(a0['short_candidate']),b['hits']['peak'],
                    b['hits']['spectrum'],b['answers'],b['correct'],b['omitted'],b['swapped'],b['late']])
    d.table(['Code','Day','All','Cut','Peak','Spec','Calls','Hits','Omit','Mix','Late'],rows,
            [44,36,37,37,45,51,49,49,49,51,56],size=8.4,step=11.6)
    d.note('All and Cut indicate detector success on the full recording and its central 24 seconds. Peak and Spec count correct forced rankings at ±30 s. Calls and Hits count spectral acceptances and correct acceptances. Omit, Mix and Late count false answers. Each recording enters 512 rankings per condition.')
    d.note('All denominators, exact-clock controls and per-day totals are in results/waveforms.json. With the time shifted by two hours, unsupported comparisons abstain. A dash denotes a detector miss.')


def recording_appendix(d):
    r=read('recording-check.json')['counts']
    d.page('Appendix   /   I','What the first sound suggestion captures',
           'This engineering check of the 2.0 interface uses the same 40 selected recordings as Appendix H. It measures the extracted pitch, with no search for a listener or a flight.')
    d.para('We developed the detector on five UTC days (22 recordings) and froze its rules before replaying the sixth day (18 recordings). Earlier experiments had already used this corpus. The last day tests the implementation on different files within this study. It cannot establish performance on a new population.')
    d.sub('A fixed cut and a scan of the whole file')
    d.para('For each file, compare the centre 36 seconds with the first ranked suggestion from the full recording. The scan steps by 12 seconds and requires a falling tonal contour in at least a third of the frames. It ranks windows without seeing any reference labels, trajectories or recording times.')
    rows=[]
    for key,batch in [('all','All'),('reserved','Day 6')]:
        for method,name in [('clip_1_3','1.3 centre'),('clip_2','2.0 centre'),('scan_2','2.0 scan')]:
            v=r[key][method]
            rows.append([batch,name]+[v[f] for f in ('n','proposed','shape','absolute','reverse','phase')])
    d.table(['Files','Method','N','Proposed','Shape','Pitch','Reverse','Phase'],rows,
            [56,92,38,78,59,54,68,58],left=(0,1),highlight=(2,5),step=19)
    d.note('A proposal is a window to review. Shape and Pitch count agreements with the manual trace. Reverse and Phase count false proposals after reversing or randomizing the phase of each waveform. Each method uses all N files, including abstentions.')
    d.sub('How much does the frequency scale matter?')
    d.para('Require 24 or more overlapping points spanning at least 12 seconds. A match requires at least 70% of those points to agree within 3%. For Shape, remove the median log-frequency difference once per clip. For Pitch, keep absolute hertz. The two tests use the same frame times, with no temporal shift.')
    v=r['all']['scan_2']
    d.bars([('Scaled contour',v['shape'],ACCENT),('Absolute pitch',v['absolute'],WARN)],denom=v['n'])
    d.callout('A similar shape can come from another harmonic',
              'The full scan recovered more shapes on the reserved day, but also proposed one reversed recording. None of these counts measures correct locations, correct start times or the false alarm rate per hour of unselected ambient sound.',warn=True)
    d.link('Signal protocol and anonymous decisions',URL+'/blob/main/docs/recording-check.md')


def timing_appendix(d):
    test=read('traffic-check.json')
    scan=read('scan-check.json')['automatic']
    audit=read('traffic-audit.json')
    fixed,centred=test['fixed'],test['centred']
    rows=[]
    def outcome(r):
        if not r['answered']:
            return {'no paths':'Missing','coverage':'Gap','pitch':'Signal',
                    'fit':'Fit','sweep':'Sweep'}[r['outcome']]
        if not r['retained']:return 'Other'
        return 'Inside' if r['spatial'] and r['temporal'] and r['joint'] else 'Miss'
    def report(group):
        answers=sum(r['answered'] for r in group)
        success=sum(outcome(r)=='Inside' for r in group)
        return f'{answers} / {success}'
    for f,g,h in zip(fixed,centred,scan,strict=True):
        assert f['id']==g['id']==h['id']
        rows.append([f['id'],'Yes' if f['generated'] else 'No',outcome(f),outcome(g),outcome(h),
                     fmt(g['area'],2),fmt(h['area'],2)])
    d.page('Appendix   /   J','How the window affects a match',
           'All receivers and sounds here are virtual. The candidate flights come from the archived day of 15 December 2026. These are engineering checks, separate from the selection policies in the main study.')
    d.para('Use four UTC hours at each of four public airports. Ten windows admit a source within 8 km. The other six contain a steady tone and noise. Compare a fixed 36 s clip, an assisted cut near the same aircraft’s closest approach, and the first automatic suggestion from 180 s containing the original samples.')
    d.table(['ID','Tone','Fixed','Assisted','Automatic','Assist km²','Auto km²'],rows,
            [47,42,72,79,84,78,75],left=(0,1,2,3,4),size=9.0,step=14.5)
    d.note('Signal indicates no qualifying contour or no suggested cut. Fit indicates a failed trajectory test. Inside requires that the source survives, both marginal sets contain truth and the true cell and second have shared support. Miss fails a position or time check. Other retains only unrelated paths. Areas summarize 90% of model weight.')
    groups=[fixed,centred,scan]
    d.sub('Controls and coverage')
    def rate(k,group,label):
        compared=sum(r[k]=='compared' for r in audit[label])
        return str(sum(r[k] is True for r in group))+' / '+str(compared)
    def total(k):
        return [rate(k,g,label) for g,label in zip(groups,['fixed','centred','automatic'],strict=True)]
    d.table(['Window choice','Answers / inside','Missing path','Wrong time','Swapped'],
            [[name,report(g),*(total(k)[j] for k in ['missing','wrong','swap'])]
             for j,(name,g) in enumerate(zip(['Fixed','Assisted','Automatic'],groups,strict=True))],
             [109,110,97,100,83],size=9,step=15)
    d.note('Each row uses 16 windows. The last three columns give false answers / attempted trajectory comparisons. Missing path applies to ten source windows. No proposal or no available paths can prevent a comparison. The assisted cut uses information unavailable in a blind trial. Automatic selection sees sound only.')
    d.link('Virtual timing protocol, limitations and individual decisions',URL+'/blob/main/docs/traffic-check.md')


    preview=read('traffic-preview.json')
    extra=read('transfer-check.json')['transfer']
    d.page('Appendix   /   K','A false match can survive a good fit',
           'The first scoring rule accepted an unrelated flight in each of two assisted examples after the generating flight was removed. Both also gave false answers with a two-hour shift and a cyclic swap.')
    d.para('We added a smooth alternative that does not use flight information. Fit a cubic in log pitch to the measured frames. Require the trajectory to reduce the root mean square error by at least 25% against this alternative as well as the earlier sweep controls. The original 16 windows are now development data.')
    comp=[]
    for name,q in [('Assisted','centred'),('Automatic','automatic')]:
        for version,group in [('First',preview[q]),('Revised',centred if q=='centred' else scan)]:
            comp.append([name,version]+[sum(r[k] is True for r in group) for k in ('answered','top')]+
                        [rate(k,group,q) for k in ('missing','wrong','swap')])
    d.table(['Timing','Fit rule','Answers','Top','Missing','Late','Swap'],comp,
            [100,78,72,52,73,57,60],left=(0,1),step=17)
    d.note('Each row uses 16 windows. Top counts the times the source ranked first. Missing, Late and Swap show false answers / attempted comparisons after removing the source, shifting the clock or swapping sounds. The failures that motivated the revision cannot independently validate it.')
    d.sub('Eight additional virtual windows')
    d.para('At two new hours on the same day, place a virtual receiver 500 m horizontally from a qualifying report. Select on geometry before generating the tone. Keep the window even when no such report exists. Each row lists the airport, UTC hour, presence of a source, decision and any false control answers.')
    def trace_row(i,r):
        label=['ORD','ATL','AMS','DXB'][i//2]
        marks=[v for k,v in [('missing','Omit'),('wrong','Late'),('swap','Swap')] if r[k]]
        return [r['id'],label,['04','16'][i%2],'Yes' if r['generated'] else 'No',outcome(r),
                fmt(r['area'],2),fmt(r['timeWidth']),', '.join(marks) or '-']
    d.table(['ID','Place','Hour','Tone','Result','km²','Span (s)','False controls'],
            [trace_row(i,r) for i,r in enumerate(extra)],
            [44,50,41,42,66,53,66,132],left=(0,1,3,4,7),step=15,size=9)
    attempts=', '.join(rate(k,extra,'transfer') for k in ('missing','wrong','swap'))
    d.note(f'Span is the difference between clock quantiles. Omit, Late and Swap gave {attempts} false answers / attempted comparisons respectively. All answers occurred at 16 UTC on the same archive day. The favourable geometries limit generalization.')
    d.callout('Field evidence remains open',
              'No prospective recordings, new field sites or blind trials enter these tables. A model cell can contain the simulated receiver even when an unrelated path is ranked first.',warn=True)


def posterior(d):
    d.page('06   /   Simulation model','Why a single pass can leave two regions',
           'A scalar closest distance does not give a side of the flight path. A clock offset can also trade against displacement along the path.')
    d.para('Place a virtual listener at q in a 20 × 20 km square. Discretize into 160 × 160 cells, each 125 m wide. A forecast gives direction e, left normal n, signed offset b, height h, speed v and time T of closest approach to the center. For a candidate q, the predicted emission time U and slant R are')
    d.equation('U(q) = T + dot(e, q) / v        R(q) = sqrt((dot(n, q) - b)^2 + h^2)',
               'arrival = U(q) + R(q) / c + delta + noise')
    d.para('Use a uniform prior over cells. Within a session, integrate one shared clock delta over ±30 s using the Gaussian integral after completing the square. Average the likelihood over c in {333, 340, 347} m/s. Arrival variance combines 1.8 s timing noise and a 0.75 s allowance in quadrature. This is a deliberately simple proxy for correlated errors.')
    d.region_figure(study['demo'])
    d.note('Figure 4. Synthetic 90% regions after one and two nonparallel passes. Each square spans 20 km in both directions. The cross is the virtual listener, visible here for explanation only. The mass threshold retains ties and all connected components.')
    d.para('For slant, use Gaussian width sqrt(160² + (kR)²) m, with k = 0.34 for endpoint and 0.195 for full curve. Reject an absolute log speed error above max(0.45, 2.1k). The time-only comparator receives the event timestamp and quality but no range or speed penalty. A separate traffic rule weights expected proximity with a 3.5 km Gaussian width. The uniform null uses independent digests for point and ordering.')
    d.para('The estimate is the grid mode. Reject for failed consistency, a second 8-connected region with at least 15% probability, area above 12 km², or less than half the probability within 1 km of the mode. An answer excluding truth from its 90% region is flagged even if point error is small. These thresholds are exploratory.')
    d.note('This inference exercise operates on virtual sites. It makes no estimate of a third-party recording location.')


def selection(d):
    d.page('07   /   Chronological replay','What was available at the decision?',
           'The selector has 45 minutes. It pays for an inspection before it learns whether the sound was usable.')
    d.sub('Two constructed schedules')
    d.para('A01–A25 use the actual occupied UTC bins of the 40 selected passages. Fourteen bins contain one pass, eight contain two, two contain three and one contains four. The other 263 of 288 bins have no released clip. We count them as unobserved. Quiet conditions cannot be inferred from an absent upload.')
    d.para('D01–D12 and V01–V20 resample the published signatures in a busier schedule containing explicit empty sessions. The first block uses two virtual sites. The next uses four sites, including two new ones, over five day labels. We sealed the development batch before the check batch. Reconstructible seeds and known published outcomes preclude a blind-study claim.')
    d.sub('Causal order within each simulated session')
    d.table(['Step','Information available to the decision rule'],[
        ['1    Forecast','Track geometry and send time, visible only after receipt.'],
        ['2    Deadline','Choose among the visible, unexpired forecasts. A skipped deadline expires.'],
        ['3    Inspect','Charge one attempt. Keep the sound hidden until the planned completion.'],
        ['4    Update','A discard still costs one attempt. Otherwise update all retained regions.'],
        ['5    Lock','Freeze the answer or refusal and the region before the scoring operation.']],
        [102,412],step=20,left=(0,1))
    d.para('Constructed flights have random headings and the reported cross-track distances relative to the virtual listener. Heights, speeds and estimate errors come from published passages. Arrival uses a uniform common time shift, a sound speed drawn between 333 and 347 m/s, and 1.8 s Gaussian jitter. A 13% quality rejection probability is added to the resampled schedule. Selected traffic can itself be informative by construction.')
    d.para('At a deadline, next-pass takes the earliest opportunity. Geometry favors an angle distinct from prior reservations and shorter slant. Uncertainty scores the predictive spread of arrival and log range at 256 equal-mass samples, discounts correlation, and penalizes altitude. It approximates potential information before observing quality. The all-pass arm removes the attempt cap only.')
    d.callout('Timing and cost convention','For constructed passes, commitments are 210 s before the forecast center, with completion 210 s afterward. Feed delays are 0, 6 or 30 s, with 6 s primary. Wait ends at the last completion after three inspections, or at 45 min if fewer occur. All-pass waits the full window. CPU measures the numerical replay, excluding upstream archive preparation and waveform fitting.')
    d.note('The separate background control freezes a real traffic stream independently of the virtual listener.')


def results(d):
    d.page('08   /   Policy outcomes','How often does each policy answer?',
           'Constructed evidence. Error summaries condition on accepted answers.')
    def outcome(g):
        return [fr(g),g['empty'],f"{g['inspections']} / {g['discards']}",fmt(g['median_m']),fmt(g['p90_m']),g['within_1km'],g['false_confident'],per(g['coverage'],0)]
    data=[[label]+outcome(v['policy'][k]) for k,label in POLICY.items()]
    data+= [[label]+outcome(sim[k]['policy']['uncertainty']) for k,label in [('dev','Dev · U'),('schedule','Schedule · U')]]
    d.table(['Policy','Answers','Empty','Try / drop','Med, m','P90, m','Hit','Out','Cover'],data,
            [95,66,47,73,58,60,39,33,43],step=16,highlight=(2,))
    d.note('Top four rows cover 20 virtual checks. U selects by uncertainty. Empty counts windows without eligible forecasts. Hit counts answers within 1 km. Out counts regions excluding truth. Cover is containment among accepted cases.')
    d.sub('Fixed next-pass policy, changing the evidence')
    d.table(['Method','Answers','Median, m','P90, m','Hit, 1 km','Area, km²','CPU, ms'],
            [[label,fr(g),fmt(g['median_m']),fmt(g['p90_m']),g['within_1km'],fmt(g['median_area_km2'],3),fmt(g['median_cpu_ms'],1)]
             for k,label in METHOD.items() for g in [v['methods'][k]]],[115,60,76,73,65,67,58],step=17)
    d.note('Area is the median among answers. CPU is the median across all sessions. The event-time comparator gets acoustic event timing. Its accepted subset may be easier.')
    d.sub('Delay and false confidence')
    d.table(['Delay','Next','Geometry','Uncertainty','All usable'],
           [[k+' s']+[fr(g[arm]) for arm in POLICY] for k,g in sorted(v['delay_sensitivity'].items(),key=lambda x:int(x[0]))],
            [92,100,100,120,102],step=16)
    d.para('A two-hour shift produced no accepted answer. Swapped measurements produced three, and a substitute geometry for a missing track produced two. Every one of those five accepted corrupted cases excluded the virtual truth. None is a valid identification.')
    d.callout('Aspirations remain field questions',
      f"Uncertainty selection gave {fr(main)} answers, {main['within_250m']} within 250 m, {main['within_1km']} within 1 km, and {main['over_1km']} errors above 1 km. The accepted median of {fmt(main['median_m'])} m and P90 of {fmt(main['p90_m'])} m both exceed the desired field thresholds. No simulation counts toward enrollment or field success.",True)


def rates(d):
    d.page('09   /   Matched operating points','Compare like answer rates and coverage',
           'We rank by concentration, adjusted for area and consistency, before revealing virtual truth.')
    def compare(level,labels):
        data=[]
        for k,label in labels.items():
            if k not in level:continue
            g=level[k]
            data.append([label,g['k'],fmt(g['mean_area_km2'],3),fmt(g['median_wait_min'],2),fmt(g['median_cpu_ms'],2),
                         per(g['raw_coverage'],0),fmt(g['median_m']),fmt(g['p90_m'])])
        d.table(['Rule','k','Area, km²','Wait, min','CPU, ms','Raw cov.','Med, m','P90, m'],data,
                [102,30,72,67,60,66,59,58],step=15.5)
    def target(q,k):return next(g for g in q['levels'] if next(iter(g.values()))['k']==k)
    d.sub('Accepted answers only · 12 of 20, by policy')
    compare(target(v['matched_policies'],12),POLICY)
    d.para('The common feasible ceiling is 13. Among the 12 top-ranked acceptances per rule, uncertainty used slightly less area than next-pass, with a longer wait. All-pass used the least area and more compute. The sample is small and dependent.')
    d.sub('Same next-pass policy · eight accepted answers per method')
    compare(target(v['matched_signals'],8),METHOD)
    d.note('Each method picked its own eight cases. Event times alone can carry substantial information here. Neither uniform guessing nor traffic alone passes the acceptance rule, so a strict five-method comparison has ceiling zero.')
    d.sub('Forced responses only · 12 ranks per method')
    compare(target(v['matched_methods']['ranked_only'],12),METHOD)
    d.note('Forced ranks override abstentions. Ties keep a uniform square indivisible, so 360 km² averages empty and whole-square regions.')
    d.callout('Retrospective area at 90% empirical containment','For each truth cell compute the probability mass in strictly denser cells. Take the rank at 90% of k and randomize inclusion at the boundary to achieve the target in expectation. Report mean area, median wait and median CPU on the selected k. Raw coverage is shown separately. Calibration at the corresponding rate is unavailable because the required development rank exceeds the number of eligible development cases.',True)


def clusters(d):
    d.page('10   /   Uncertainty','Results depend on the listener and day',
           'The primary rule uses full-curve measurements and selection by uncertainty. All sites and days here are virtual.')
    def groups(rows):
        d.table(['Group','Answers','Rate, 95%','Median, m','P90, m','Hit','Out','Cover, 95%'],
            [[k,fr(z),interval(z['answer_wilson95']),fmt(z['median_m']),fmt(z['p90_m']),z['within_1km'],z['false_confident'],interval(z['coverage_wilson95'])] for k,z in rows],
            [54,64,89,69,66,38,38,96],step=17)
    d.sub('By virtual site')
    groups(list(v['by_group']['site'].items()))
    d.note('The simulation reuses S1 and S2 from development. S3 and S4 have new virtual positions. All four use resampled signatures from the same archive.')
    d.sub('By virtual day block')
    groups(list(v['by_group']['day'].items()))
    d.note('Rate and cover are Wilson intervals on answers per scheduled session and contained regions per accepted answer. The hit count is within 1 km. Out flags a false-confident region. A dash denotes an undefined statistic, including coverage when no answer was returned.')
    d.sub('Leave one group out')
    vals=[]
    bounds=lambda g,t:'–'.join(fmt(x) for x in g[t]) if g[t] else '—'
    for f in ['site','day']:
        g=v['sensitivity'][f]['leave_one_out']
        vals.append([f.capitalize(),interval(g['answer_fraction']),bounds(g,'median_m'),bounds(g,'p90_m'),interval(g['coverage'])])
    d.table(['Omit one','Answer range','Median, m','P90, m','Coverage range'],vals,[85,119,93,96,121])
    d.para(f"Overall, {main['answers']} of 20 sessions returned a position (descriptive 95% interval {interval(main['answer_wilson95'])}). Accepted coverage was {per(main['coverage'])} ({interval(main['coverage_wilson95'])}). Counting all scheduled sessions, the 1 km hit rate was {per(main['within_1km']/20)} ({interval(main['hit_wilson95_all'])}).")
    d.callout('Small clusters limit generalization','Four virtual sites over five blocks provide few independent units. Leave-one-out extremes show sensitivity to a single group. They are not confidence bounds. The P90 is the empirical nearest-rank quantile and is especially unstable here.')


def background(d):
    d.page('11   /   Independent traffic','Do the choices survive continuous traffic?',
           'This second experiment removes a shortcut in the first simulation. The traffic stream is sealed before placing the four virtual listeners.')
    d.para('Use all 32 consecutive 45-minute UTC windows on 15 December 2026 around the public SFO airport reference. Keep eligible ADS-B observations with geometric height in a 150 km buffer. A straight-line forecast uses the first qualifying pair of observations 5–40 s apart. Only packets received by commitment may be selected. Sound is simulated at a virtual listener within the 20 km square.')
    d.para('The short forecast predicts 60–180 s ahead, committing 60 s before the center. An earlier 210–450 s horizon commits 210 s before the center. Both require an arrival within a centered 120 s capture, under 7 km slant and at least 150 m above the reference. The closest supported chord must be available by completion. Apply paired speed and slant error ratios drawn from the 40 published measurements, clock slack and timing jitter.')
    if not full:
        d.callout('The exploratory full-day comparison is pending','The pilot is limited to 10,000 flight segments. It motivated a shorter forecast, and its flights will also be present in the full day. An expanded analysis will remain exploratory.',True)
        d.sub('What the pilot can establish')
        d.para('The short rule produced 43 forecasts and the long rule 69. Under six seconds of injected delay, uncertainty selection spent 32 attempts on short forecasts and discarded 28. It spent 48 on the longer forecasts and discarded all 48. Both rules abstained in every window. This small partial index can exercise the timing and rejection logic. It cannot estimate a complete day’s opportunity rate.')
        d.para('Archive traffic is restricted to scheduled services with sufficient geometric position information. The rule also depends on whether a straight-line extrapolation is accurate throughout a turn or descent. The signal gate is hypothetical. Actual audibility varies with source type, propagation path, weather and ambient noise.')
        d.note('The pilot and full stream share source flights. To avoid double counting, only the complete stream will enter the independent-traffic ledger once available.')
        return
    d.sub('Six seconds of injected delay')
    rows=[]
    for study_,h in [(short,'Short'),(long,'Long')]:
        for k,label in POLICY.items():
            z=study_['policy'][k]
            rows.append([h,label,fr(z),z['empty'],z['inspections'],z['discards'],fmt(z['median_m']),z['false_confident'],fmt(z['median_wait_min'],1)])
    d.table(['Lead','Rule','Answers','Empty','Tried','Dropped','Med, m','Out','Wait, min'],rows,
        [47,87,64,50,48,61,54,40,63],left=(0,1),step=16)
    d.note(f"Short and long windows use the same {fmt(short['samples'])} filtered trajectory points. There were {fmt(short['forecasts'])} short and {fmt(long['forecasts'])} long forecasts before the deadline test. Empty refers to no eligible opportunity. Wait is over all 32 sessions. Out counts accepted regions excluding truth.")
    d.para('A pilot on 10,000 flight segments found no usable signal under the long rule. That motivated the added short rule before running the full stream. The pilot is inside the final archive. Both rules are exploratory. In the missing-track test the true association is replaced with an earlier received geometry where available. A substitute is omitted when the stream has none.')
    d.callout('Traffic was observed. Audio was generated.','The 7 km gate is a modeling choice. Archive position gaps, long extrapolation, altitude uncertainty and the transfer of selected aircraft errors to scheduled traffic can dominate the result. There is no inference that real microphones would hear the flights or that this day describes any other region.',True)


def background_results(d):
    d.page('12   /   Controls','Timing stress and missing associations',
           'Results for independent archived traffic and simulated observations. All denominators include 32 windows per condition.')
    d.sub('How much does the feed delay change selection?')
    rows=[]
    for g,label in [(short,'Short'),(long,'Long')]:
        for lag in ('0','6','30'):
            block=g['delays'][lag]
            rows.append([label,lag+' s']+[f"{block[k]['answers']} / {block[k]['inspections']}" for k in POLICY])
    d.table(['Lead','Delay','Next','Geometry','Uncertainty','All usable'],rows,[62,58,84,96,116,98],step=17)
    d.note('In this table each pair is answers / paid inspections. The all-pass arm may use more than three attempts per window. Other tables specify their own denominators.')
    d.sub('False matches with the uncertainty rule')
    rows=[]
    for key,label in CONTROL.items():
        sl=short['controls'][key]
        lg=long['controls'][key]
        rows.append([label,sl['answers'],sl['discards'],sl['inspections'],lg['answers'],lg['discards'],lg['inspections']])
    d.table(['Condition','Short ans.','Drops','Tries','Long ans.','Drops','Tries'],rows,[130,78,57,57,78,57,57],step=17)
    d.note(f"In the short rule, {short['missing_donor_windows']} windows lacked a donor for the cyclic sound swap and {short['removed_unpaired']} opportunities lacked an earlier substitute for an omitted track. Wrong times are shifted by two hours. Every answer under an imposed corruption is a false match in this experiment.")
    d.sub('Next pass with different evidence · short rule')
    d.table(['Method','Answers','Median, m','P90, m','Hit, 1 km','Out','CPU, ms'],
            [[label,fr(g),fmt(g['median_m']),fmt(g['p90_m']),g['within_1km'],g['false_confident'],fmt(g['median_cpu_ms'],2)]
             for k,label in METHOD.items() for g in [short['method'][k]]],[116,65,79,70,68,45,71],step=17)
    d.para(f"The common accepted count was at most {short['matched_policies']['max_k']} for all four policies and {short['matched_methods']['max_k']} for all five evidence rules. A ceiling of zero means there is no accepted-only operating point to compare. The JSON contains any feasible matched points and separate forced ranks. Neither can validate a field threshold.")
    d.note('All-pass error and area are conditional on acceptance. Empty windows, source-class exclusions and unusable inspections can each produce an abstention. Reducing time-to-answer by omitting those windows would change the task.')


def failure(d):
    data=read('failure.json')
    d.page('12B   /   Error analysis','A confident answer in the wrong place',
        'A retrospective check on G20, the only answer from the all-pass policy under the short forecast with a six-second delay. The listener and recordings are simulated.')
    d.para('Fourteen inspections produced eleven discards and three usable observations. The rule returned a single region with area 2.30 square kilometres. It excluded the virtual listener. The point error was 8.42 km. We kept the original forecast, choice of evidence, clock shift and scoring threshold fixed.')
    d.sub('Where did the predictions disagree?')
    d.table(['Pass','Arrival, s','Range, m','Speed, %','Added timing error, s'],[
        [i,fmt(r['arrival_residual_s'],2),fmt(r['range_residual_m']),fmt(r['speed_residual_pct'],1),fmt(r['measurement_offset_s'],2)]
        for i,r in enumerate(data['residuals'],1)],[54,88,94,92,186],step=20)
    d.note('The first three differences compare the closest supported part of the archived motion with its earlier straight-line forecast, before adding synthetic measurement errors. Negative range means the aircraft came closer than predicted. Passes follow inspection completion order.')
    d.para('On the first pass the actual track came about 9.35 km closer than forecast. All three arrivals lagged their predictions. A shared clock shift can help explain a common delay. It cannot correct the very different range residuals.')
    d.sub('Change one source of error at a time')
    rules=['observed','no_transfer_error','ideal_motion','both_ideal']
    names=['Original simulation','No measurement errors','Motion follows forecast','Both idealized']
    d.table(['Recalculation','Used','Decision','Area, km²','Covered','Error, m'],[
        [label,q['used'],'Answer' if q['answer'] else 'Decline',fmt(q['area_km2'],2),'Yes' if q['covered'] else 'No',fmt(q['error_m'])]
        for label,k in zip(names,rules) for q in [data['arms'][k]]],[153,47,80,82,77,75],left=(0,2),step=20)
    d.note('Coverage for this diagnostic asks whether the nominal region includes truth, even for a declined point estimate. In the motion intervention the simulated measurements use the original prediction at the virtual reference, retaining proportional transfer errors and the same timing noise unless both are removed.')
    d.callout('The false confidence survives cleaner sound','Removing measurement errors still leaves an 8.32 km miss. When the synthetic motion follows the forecast, the rule declines because the region is too broad. The diagnosis implicates motion mismatch in this one example. It cannot establish how often that mechanism occurs.',True)
    d.note('This analysis was designed after seeing G20 and does not change any decision. A useful development test would propagate trajectory error through the position likelihood before trusting a narrow region. Such a revision would need a new evaluation.')


def traffic_data(d):
    d.page(('13' if full else '12')+'   /   Explorer','What a reported position means',
           'The viewer distinguishes an observation, a short supported interpolation and a reporting gap. An empty map cannot establish absence.')
    d.para('The explorer retains listed airline prefixes, compatible types and unflagged addresses. It omits general aviation and can miss civil traffic or misclassify an operator. Pressure and geometric heights are distinct. Supported time sums brackets at most 45 s apart with consistent ground state and plausible displacement. Longitude and track angle follow the shorter arc.')
    d.sub('Verification on real inputs')
    d.para('Three public JFK responses retained 18 of 38, 19 of 41 and 122 of 152 records. Median position ages were 3.067, 0.952 and 0.340 s relative to the feed. File acquisition lags included operator time and ranged from 1.369 to 266 s. The first was stale. Across all responses we verified 159 reports, 143 segments and 16 breaks.')
    if full:
        ag=traffic['aggregate']
        ds=traffic['disk']
        d.para(f"After SHA-256 checks, {fmt(ag['members'])} input files contained {fmt(ag['positions_in'])} reports. The index retained {fmt(ag['positions'])} positions from {fmt(ag['aircraft'])} addresses, grouped into {fmt(ag['flights'])} service segments. There were {fmt(ag['breaks'])} unsupported intervals. Duration-weighted support within retained segments was {per(traffic['supported_fraction_by_duration'])}.")
        d.table(['Region','Candidates','Seek, ms','Repeat, ms','Disk, ms','Midpoints','Gaps'],
            [[r['region'],r['candidates'],fmt(r['first_ms'],1),fmt(r['repeat_ms'],1),fmt(t),r['interpolated_midpoints'],r['rejected_midpoints']]
            for r,t in zip(traffic['regions'],ds['window_ms'])],[124,70,58,73,57,76,56],step=17)
        d.note(f"Seek and repeat use SQLite. The browser decoder in Node opened {fmt(ds['opened_bytes'])} bytes of {fmt(ds['archive_bytes'])}, reconstructed four tracks, checked {ds['prefix_hits']} searches and rejected a damaged directory. Cached file reads took 5–1,322 ms, with no extra file bytes. All timings reflect one heavily loaded host.")
    else:
        d.para('The partial archive contains 4,407,349 reports for 10,000 segments. SQLite and the browser decoder both passed four regional checks, including the date line. The browser read 419,666 bytes of an 88,462,758-byte archive to open the directory. Twelve identity searches succeeded. A damaged directory was rejected. A complete-day census is pending.')
    d.sub('Feed selection · checked December 2026')
    d.para('adsb.lol [7] offers ODbL data, 500 keyless calls per IP per day, a free daily archive and no latency guarantee. Attribution and share-alike obligations apply to public use of adapted databases. OpenSky [8] offers conditional research access, 400 anonymous daily credits and 10 s anonymous or 5 s authenticated state resolution. A live operational application requires written permission.')
    d.para('Flightradar24 API [9] offers monthly plans at $9, $90 and $900 with credit limits and a 30-day raw storage rule. FlightAware Firehose [10] is a quoted licensed stream. Its recovery-cursor lag is distinct from aircraft observation age. Neither paid service was purchased. Regional completeness and comparable end-to-end latency remain unmeasured.')
    d.note('The Pages build requested live data only on demand. A tested browser blocked cross-origin access to the provider. The viewer offers a local JSON reader and the local server can issue direct requests. No third-party relay is used.')


def field(d):
    d.page(('14' if full else '13')+'   /   Prospective work','What would count as a field result?',
           'Enrollment, preregistration, recordings, independent custody and GPS reveal are all outstanding. This is a candidate protocol.')
    d.callout('Field evidence remains open','0 / 12 development sessions and 0 / 20 blind sessions. The aspirations are at least 12 accepted blind answers, accepted median at most 250 m and accepted P90 at most 1 km. All conditions must be reported. No simulation or published excerpt can replace a field session.',True)
    d.sub('Before inspecting recordings')
    d.para('A custodian prospectively declares one 20 × 20 km square, archive dates, UTC convention, ±30 s clock bound and 45-minute schedule. Use consenting adults at their own authorized, stationary sites only. The custodian verifies stationarity, consent, the reference datum and source clocks, handles withdrawal and excludes speech and third-party material.')
    d.para('Complete 12 development sessions first. Freeze the code, model, selection rule, calibration and no-match thresholds. Register 20 nonreplaceable sessions at four or more sites on at least three UTC days, with at least two sites absent from development. Commit the protocol and plan with an independent timestamp before collection.')
    d.sub('Blind analysis and scoring')
    d.para('Use random codes, relative positions and elapsed times inside the numerical routine. Remove file comments and identity cues, and restrict intake and reports to the local custodian. Commit each GPS reference with a per-session secret. Withhold the GPS file and site mapping from an analyst. Independent custody is essential because software cannot certify that humans remained blind.')
    d.para('Lock the batch of decisions, regions and inspection logs. Have a second custodian retain the digest before releasing GPS. Preserve no data, withdrawals, clock violations, no eligible pass, abstentions, inconsistent evidence, false confidence and errors exceeding 1 km. Report answered and all-session denominators, intervals and leave-one-site and leave-one-day sensitivity.')
    d.sub('Interpretation and limits')
    d.para('All numerical analysis runs offline. No model is involved in selecting, inferring or scoring. A separate optional command previews a fixed count-only request. Any OpenAI Responses API call would require explicit approval of the exact redacted payload. No such call was used. Do not use the system for investigating third-party locations, navigation or operational safety.')
    d.note('Conclusion · Timing can solve a curated identification problem by itself. When candidates compete in time, spectral shape can help. A low residual alone fails the missing-track test. The next empirical question is the joint frequency of usable signals, alternative tracks and calibrated abstentions in prospectively enrolled sessions.')


def references(d):
    d.page(('15' if full else '14')+'   /   References and availability','Sources and reproducibility',
           'All reported counts and plots can be read offline. Links below lead to the original publications, provider terms or specific source revisions.')
    d.link('[1] K. Atallah. AircraftWitness: How Often Aircraft Can Locate Recordings (2026).','https://arxiv.org/abs/2611.08791',
           'arXiv 2611.08791. The fresh, end-to-end and legacy cohorts use different sampling rules.')
    d.link('[2] AircraftWitness benchmark and result tables.','https://github.com/nyu-kr/aircraftwitness/tree/9dacbaaa8363a267dd5674429410fb4904f21b1c',
           'Pinned to 9dacbaaa8363. The verification checks the individual published files and all 21 method/condition totals.')
    d.link('[3] P. Pathak, D. Rakestraw and V. Singh. Aircraft speed and height from Doppler-shifted sound and flight-track data (2026).','https://arxiv.org/abs/2611.12033',
           'arXiv 2611.12033. Methods I and II supply the endpoint and fitted estimates.')
    d.link('[4] P. Pathak. Aeroplane data full analysis and raw files. Version 2, Zenodo.','https://doi.org/10.5281/zenodo.24075029',
           'DOI 10.5281/zenodo.24075029. CC BY 4.0. Transformed measurement comparisons, no redistributed source media.')
    d.link('[5] Credited version 1 subset, 12 frequency series and tracks.','https://github.com/Legendile7/aircraft-sound-geolocation/tree/3da2387ca5512dcdf76e8271ba2e145b74c07da9/examples')
    d.link('[6] Tesselate Doppler Lab. Anonymous waveform examples.','https://tesselate.ca/doppler/')
    d.link('[7] adsb.lol contributors. Live API and licenses.','https://www.adsb.lol/docs/open-data/api')
    d.link('      adsb.lol daily archives for 2026.','https://github.com/adsblol/globe_history_2026/releases')
    d.link('[8] OpenSky Network terms of use.','https://opensky-network.org/about/terms-of-use')
    d.link('[9] Flightradar24 API credit overview.','https://fr24api.flightradar24.com/docs/credit-overview')
    d.link('[10] FlightAware Firehose product FAQ.','https://support.flightaware.com/hc/en-us/articles/37737289228311-Firehose-Product-FAQ')
    d.link('[11] P. Pathak. Aeroplane data full analysis and raw files. Version 1, Zenodo.','https://doi.org/10.5281/zenodo.23424278')
    d.link('      Research mirror, archived publisher manifest and checksums',URL+'/blob/main/docs/waveform-sources.json')
    d.sub('Reproduction paths')
    d.para('The source package contains the estimator, numerical simulations, score tables, ledgers and this typesetting program. Run the dependency-free aggregate checks before obtaining any licensed inputs. The numerical path uses Python 3.12, NumPy 2.3.5, SciPy 1.17.1 and pypdf 6.21.4. Timing varies by machine. The CLI blocks Python sockets during offline computations.')
    d.link('Reproduction instructions and input digests',URL+'/blob/main/docs/reproduction.md')
    d.link('Published-figure extraction, validation and assumptions',URL+'/blob/main/docs/figure-design.md')
    d.link('Rights, costs, provider documentation and attribution',URL+'/blob/main/docs/data.md')
    d.link('Prospective field protocol and scoring procedures',URL+'/blob/main/docs/protocol/field.md')
    d.note('The map uses public-domain Natural Earth and OurAirports data. Traffic information is made available by adsb.lol under ODbL 1.0. Local code credits include Cascade, SoundMap and Second Lab. The repository contains notices and details of reuse. The project publishes no real movement database.')


def ledger(d,name,title,subtitle,rows,step=17):
    d.page('Appendix   /   '+name,title,subtitle)
    def number(r,key,decimals=0):
        return fmt(float(r[key]),decimals) if r[key] else '—'
    def row(r):
        accepted=r['answer']=='True'
        text={'no eligible pass':'No pass','no usable observation':'No signal','inconsistent observations':'Inconsistent',
              'competing regions':'Alternatives','insufficient precision':'Too broad','accepted':'Accepted'}[r['reason']]
        if accepted and r['false_confident']=='True':text='Outside'
        return [r['id'],r['site']+' / '+r['day'],r['eligible'],r['inspections']+' / '+r['discards'],text,
                number(r,'error_m'),number(r,'area_km2',2),r['modes'],fmt(float(r['wait_s'])/60,1),number(r,'cpu_ms',1)]
    d.table(['Trial','Site / day','Elig.','Try / drop','Outcome','Error','Area','Sets','Wait','CPU'],
            list(map(row,rows)),[39,59,38,59,82,49,52,37,49,50],size=8.6,step=step,left=(0,1,4))
    d.note('Six-second delay, uncertainty rule and full curve. Error in metres is shown only for an accepted answer. Area is the nominal 90% region in km², including proposals withheld as ambiguous. Sets counts connected regions. Wait is in minutes and CPU in milliseconds. Outside denotes an accepted answer whose region excluded truth.')
    d.note('An attempt consumes one slot even if discarded. No pass means no eligible opportunity. No signal means no usable measurement. Trial codes refer only to simulated sessions. All policies, delays and corrupted variants are retained in the accompanying machine-readable ledgers.')


def appendix(d):
    ledger(d,'A','Development simulations','Twelve generated sessions at two virtual listeners. These are distinct from the future development recordings.',
        [r for r in cases if r['cohort']=='dev'])
    d.sub('Signal-only diagnostic · anonymous examples')
    flag=lambda u:'candidate' if u['candidate'] else 'none'
    d.table(['Code','Original','Reversed','Random phase'],
       [[r['id']]+[flag(r[k]) for k in ('original','reversed','random_phase')] for r in det['rows']],
       [80,145,135,154],size=8.8,step=13.7)
    d.note('An anonymous W code has no published link to a trajectory. Candidate indicates only a detectable tonal path meeting the fitted-curve checks. The phase null preserves Fourier magnitudes.')
    ledger(d,'B','Virtual checks','Twenty scheduled checks at four virtual sites over five simulated day blocks. Two sites were absent during development.',
        [r for r in cases if r['cohort']=='virtual'],18)
    d.callout('All scheduled checks remain in the denominator','The two explicit quiet sessions have zero inspections and a 45-minute wait. Errors are never assigned to abstentions. The machine-readable file also contains diagnostic proposals for forced-rank analysis. Those proposals cannot count as unconditional answers.')
    ledger(d,'C','Occupied archive windows','One virtual replay for each of 25 UTC bins with a released passage. The other 263 bins are unobserved. No recorder position is inferred.',
        [r for r in cases if r['cohort']=='schedule'],16.5)
    curve_appendix(d)
    if full:
        for name,lead,fn in [('F','Short','background'),('G','Long','background-long')]:
            with (DB/(fn+'-ledger.csv')).open(encoding='utf-8') as inp:rows=list(csv.DictReader(inp))
            assert len(rows)==32
            ledger(d,name,lead+' horizon · independent traffic','Each of 32 UTC windows contains archived traffic or an explicitly retained absence of eligible traffic. Sound and listeners are simulated.',rows,13.3)


    sound_ledger(d)
    recording_appendix(d)
    if full:timing_appendix(d)
    if (DB/'prediction.json').exists():prediction_appendix(d)
    if (DB/'pairing.json').exists():place_time_appendix(d)


def prediction_appendix(d):
    # Recompute the displayed rates from the stripped records. No signal,
    # absolute timestamp or spatial reference is available to this renderer.
    ledger=read('prediction.json')['cohorts']
    exact,slack=ledger['0'],ledger['30']
    assert len(exact)==len(slack)==40
    def total(rows,col,kind='hits'):
        return sum(r[kind][col] for r in rows)
    def rate(rows,col,kind='hits'):
        return total(rows,col,kind)/sum(r['queries'] for r in rows)
    def ordered(rows,key):return total(rows,key,'ordered')
    def clocks(rows,key,bound):
        return sum(r['ordered'][key] is not None and r['ordered'][key]<=bound for r in rows)
    def answered(rows):return sum(r['ordered']['answered']>0 for r in rows)

    d.page('Appendix   /   L','Can a flight predict missing sound?',
           'A tone can fit a flight and still be predictable without one. We used the same 40 recordings and known references, with no search for a recorder.')
    d.para('Take the middle 24 seconds of each file. Hide its middle eight seconds. Discard another quarter second at each boundary so that no Fourier window crosses the split. Fit a source tone and a recorder offset on the outer samples. Predict the missing pitch from the supplied trajectory. Independently fit a cubic in log frequency to the same measured outer points.')
    d.sub('How often did the flight beat the cubic?')
    cells=[]
    for name,rows in [('Exact UTC',exact),('±30 s',slack)]:
        ds=[r['diagnostic'] for r in rows]
        counts=[sum(a['status']==v for a in ds) for v in ['ahead','ambiguous','weak','signal','track']]
        assert sum(counts)==len(ds)
        cells.append([name,*counts,sum(a.get('reverseAhead',False) for a in ds),
                      sum(a.get('otherAhead',False) for a in ds)])
    d.table(['Clock','Ahead','No lead','Weak','Signal','Track','Reverse','Swap'],cells,
            [83,54,63,52,54,52,63,56],step=19)
    d.note('Signal and Track count failures before comparison. Weak means less than half the frames supported the flight prediction. Reverse and Swap count leads after reversing the middle or substituting the next recording’s middle. Each row includes all 40 files.')
    d.para('For each of 30 held frames, measure the highest power within 1.5% of the prediction, allowing at least 2 Hz. A hit requires a 6 dB lead over the mean in dB of the two side peaks. Require at least 90% in-band predictions for each curve, hits on half the frames and a lead of 15 percentage points over the cubic.')
    d.callout('A useful check can still be easy to pass',
              'Both curves had a median of 30 hits among the 29 comparable clips. At ±30 seconds, the only flight to lead also led after reversal. A fit on this selected material cannot certify a flight or site.',warn=True)
    d.sub('What the app does differently')
    d.para('In the app, the outer fit searches the allowed area and the available paths. A cut can be chosen after hearing the complete sound. This selection can affect the result. The prediction is fixed before the reveal and does not change the original map.')
    d.link('Read the prediction protocol and anonymous outcomes',URL+'/blob/main/docs/prediction-check.md')

    d.page('Appendix   /   M','What does the order of pitch add?',
           'A different harmonic can have the same shape. We compared several moving tones with a single ordered trace under the original five-way partitions.')
    d.para('For the multi-tone score, retain up to eight peaks per frame. Divide each frequency by the predicted Doppler ratio. Deposit the strength into adjacent log-frequency bins 0.01 units apart and normalize each frame to unit length. Average within each block, with a zero for a missing frame. Choose the clock on the outer dot product. Pool the three pairwise dot products.')
    d.sub('First choices under ±30 seconds of uncertainty')
    d.bars([('Earlier spectrum',rate(slack,'spectrum'),MUTED),
            ('Outer blocks alone',rate(slack,'outside'),MUTED),
            ('Three pairs pooled',rate(slack,'pooled'),ACCENT),
            ('Middle audio reversed',rate(slack,'reversed'),WARN),
            ('Full trace in order',rate(slack,'hits','ordered'),ACCENT),
            ('Full trace reversed',rate(slack,'reversed_hits','ordered'),WARN)],reference=.20)
    d.note('Dashed mark at 20% chance. Reversing only the hidden audio preserves both outer sections. The last control reverses the order and gaps of the complete extracted trace. These interventions answer different questions.')
    d.para('The full-trace score uses all 24 seconds. At each whole-second offset, subtract log Doppler ratio from log measured frequency. Remove the mean and minimize RMS. Require 24 supported measurements and 80% of the trace. A forced ranking can still use a trace that the selective pitch screen rejects.')
    d.callout('The order mattered more than the hidden middle',
              'Reversing the middle did not reduce the pooled first-choice rate under clock uncertainty. Reversing the complete trace dropped its rate from 68.3% to 22.1%. The first 22 signals informed the choice of error measure. These are exploratory results on selected recordings.')
    d.link('Inspect the clock experiment and motion controls',URL+'/blob/main/docs/clock-design.md')

    d.page('Appendix   /   N','Which flight and which second?',
           'A correct first choice and a correct clock must occur together. Count unsupported correct paths as failures even if a tie break selects them.')
    d.para('Give each file one fixed artificial shift drawn uniformly from −30 to +30 seconds. With the paired path supplied, 4 of the 40 clocks initially fell within two seconds of the unperturbed time. After fitting, 27 did. Four had no supported fit. We cannot determine the publisher’s true clock error.')
    d.sub('Results by day at ±30 seconds')
    def group(name,rows):
        return [name,len(rows),per(rate(rows,'spectrum')),per(rate(rows,'hits','ordered')),
                per(rate(rows,'reversed_hits','ordered')),clocks(rows,'error',2),
                per(rate(rows,'joint2','ordered')),answered(rows)]
    blocks=[group(f'B{i}',[r for r in slack if r['block']=='B'+str(i)]) for i in range(1,7)]
    d.table(['Day','Files','Earlier','Order','Reverse','Time','Both','Accepted'],
            blocks+[group('All',slack)],[42,40,69,67,72,48,68,76],highlight=(6,),step=17)
    d.note('Earlier uses the previous spectral search. Order and Reverse use the full trace. Time counts files within two seconds at the given path. Both requires the right path and a clock within two seconds. Accepted counts distinct recordings with a strict answer. The last day was scored after the engineering choices.')
    d.sub('When a method may decline')
    verdicts=[]
    for title,rows in [('Exact UTC',exact),('±30 s',slack)]:
        verdicts.append([title,answered(rows)]+[f'{ordered(rows,key):,}' for key in
                         ['answered','correct','omitted','swapped','late']])
    d.table(['Clock','Files','Answers','Correct','Omit','Swap','Late'],verdicts,[86,50,79,75,66,66,58],step=18)
    d.note('Require a screened signal and a unique score above all non-pairs outside the signal day. Each condition has 20,480 choices, reusing 40 signals in 512 partitions. The two-hour control has 13,185 choices with flight support. Omit and Swap count answers to negative controls.')
    d.callout('One recording supplied every correct strict answer',
              'With ±30 seconds the ordered trace won 68.3% of forced choices. Only 55.3% also recovered time within two seconds. All 512 correct strict answers came from Z10. Two other recordings supplied 96 false answers. No location accuracy or prospective field result is implied.',warn=True)
    d.link('Inspect the per-recording clock outcomes',URL+'/blob/main/docs/clock-check.md')


def place_time_appendix(d):
    data=study['pairing']
    ex=data['example']
    groups=data['groups']
    rows=read('pairing.json')['rows']
    assert len(rows)==24 and [r['seed'] for r in rows]==[*range(101,113),*range(701,713)]
    n=len(ex['places'])*len(ex['times'])
    d.page('Appendix   /   O','Why place and time belong together',
           'A plausible place and a plausible start time can be incompatible. In this simulated flyover the feasible places move east as the assumed start moves later.')
    d.pair_charts(ex)
    d.note('Each row is the same shaded cell on both sides, ordered from east to west. Columns are start offsets in seconds. Darker marks carry more weight within each panel. Blank cells have none.')
    d.para(f"The {len(ex['places'])} shaded cells and {len(ex['times'])} whole seconds suggest {n:,} combinations. Only {len(ex['pairs'])} have weight. Together they hold {per(ex['share'])} of the fit. The sum uses all nine samples per cell and preserves the clock shared by the passes.")
    d.sub('How much of the fitted grid does each list retain?')
    d.para('Rank every cell and second by its joint weight or by multiplying the separate map and time weights. In each order, take whole tie groups until their original joint weight reaches at least 90%. Score inclusion of the generated cell and second separately.')
    body=[]
    for key,label in [('101','101–112'),('701','701–712')]:
        for view,passes in [('first','1'),('both','2')]:
            v=groups[key][view]
            a,b=v.get('joint',{}),v.get('product',{})
            body.append([label,passes,fmt(v['answers']),per(v.get('median_supported_fraction')),
                         per(v.get('median_display_share')),fmt(a.get('median_pairs'),1),
                         fmt(b.get('median_pairs'),1),str(a.get('covered',0))+' / '+str(b.get('covered',0))])
    d.table(['Cases','Passes','Fit','Supported','Mass','Joint','Product','Hits J / P'],body,
            [65,52,36,70,59,60,69,66],step=17)
    d.note('Fit counts answers out of twelve. Supported is the median fraction of displayed combinations with weight. Mass is their median share of the entire fit. Joint and Product are median list lengths over answers. Hits count true pairs with positive support in each list out of twelve.')
    d.callout('A shorter list can lose the correct pair',
              'The joint ordering ranks by the quantity used to assess compression. That gives it an advantage by design. The first group was familiar and the second uses the same generator. Neither establishes field accuracy.',warn=True)
    d.link('Explore the paired and separate weights',SITE+'explorer.html#pairs')

    d.page('Appendix   /   P','Every generated pair and swap',
           'Each case uses two simulated passes eight minutes apart. The first twelve repeat an earlier test. The next twelve use additional case numbers with the same solver.')
    def fit(v):
        if not v['answered']:return ['No fit','—','—']
        return [fmt(v['supported'])+' / '+fmt(v['possible']),per(v['share']),
                ' / '.join('hit' if v[k]['hit'] else 'miss' for k in ('joint','product'))]
    def control(v):return 'False fit' if v['answered'] else 'Pass only' if v['qualified'] else 'Decline'
    table=[[str(row['seed']),*fit(row['first']),*fit(row['both']),control(row['swapped'])] for row in rows]
    d.table(['Case','Pairs 1','Mass 1','Hits 1','Pairs 2','Mass 2','Hits 2','Swap'],table,
            [44,85,56,70,70,55,70,65],size=8.8,step=14.2,emph=(7,))
    d.note('1 uses the first pass. 2 combines both. Pairs gives supported combinations over all displayed combinations. Mass gives their share of model weight. Hits are in Joint / Product order as in Appendix O.')
    def counts(key):
        return tuple(sum(r[key][k] for r in rows) for k in ('qualified','answered'))
    swap,missing,shifted=map(counts,('swapped','missing','shifted'))
    d.para(f"Swap in the next case’s second clip, wrapping within each group. Of {swap[0]} individual fits, {swap[1]} produced a false joint answer. Pass only means the combined check declined.",size=10.1,step=13.4)
    d.note(f"Second-pass and joint fits out of 24 were {missing[0]} and {missing[1]} with the source missing, {shifted[0]} and {shifted[1]} after a two-hour shift outside coverage. All 48 sources flew lower than their alternatives. Height alone distinguished them.")
    d.callout('Case 106 paired with sound from case 107',
              'Two unrelated clips yielded 0.20 km² and a one-second span. The wrong flight’s predicted band met the 6 dB criterion in all 54 overlapping windows. The smooth curve met it in 26.',warn=True)
    d.link('Replay the false match',SITE+'#swap')


def build(out,proof=False):
    out=Path(out)
    out.parent.mkdir(exist_ok=True,parents=True)
    source=(out.parent/'Skyharmonic.md') if proof else ROOT/'manuscript/Skyharmonic.md'
    d=Paper(out,'Archive analysis and virtual trials' if full else 'Interim archive report')
    if full and 'allowance' in study:
        from research_note import research_note
        research_note(d,study)
    for section in [title,evidence,benchmark,signatures,timing,alignment,refit,associations,forty,recorded,spectra,posterior,selection,results,rates,
                    clusters,background,*([background_results,failure] if full else []),traffic_data,field,references,appendix]:
        section(d)
    d.save(source,not proof)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--proof',action='store_true',help='Check draft typesetting in tmp/pdfs without replacing release files')
    cli=parser.parse_args()
    build(ROOT/('tmp/pdfs/proof.pdf' if cli.proof else 'output/pdf/Skyharmonic.pdf'),cli.proof)
