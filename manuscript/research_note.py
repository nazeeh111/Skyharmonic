"""Skyharmonic research note. Builds solely from this edition's public data."""
from layout import fmt,per,ACCENT,WARN
from decision_note import decisions
from benchmark_note import flight_ranks,influence_page,timing_page,local_page,turns_page,held_page,assignment_page
from note_figures import cover_diagram,velocity,orientation,recording_bands,gains,triangle,misleading,traffic_day,balanced,remaining_radii,proof_counts,cover_errors

SITE='https://nazeeh111.github.io/Skyharmonic/'
REPO='https://github.com/nazeeh111/Skyharmonic/'
DOC=REPO+'blob/main/docs/'


def cover(d,report):
    d.page('Research note   /   December 2026','One sound, two places, two clocks',
           'When can a passing aircraft distinguish where and when a recording began?',cover=True)
    cover_diagram(d)
    d.note('Figure 1. Three straight paths cross the same point at different times. A and B are 3.98 km apart. The solid and dashed traces show the pitch of the third flight at A and B. The upper pair coincides. The lower pair separates after a change of heading. All signals in this figure are generated.')
    d.sub('Abstract')
    d.para('Two crossing aircraft can leave exactly the same pitch history at different places and times. We characterize when this happens for known straight paths, a stationary receiver, unknown steady tones and a shared clock offset. Four exact samples per path suffice for the argument. Our example retains both explanations after a third crossing flight.')
    d.para('On 35 public paths, 23 admit a constructed tone at two starts under a 1% allowance. Measured pitch fits both in five cases. An integer check verifies 480 tests on 24 simulations. Three false associations admit small covers. Withheld-pass forecasts can improve on unrelated sounds. A score that wins 135 of 153 two-way exchanges recovers one of 18 links in a complete assignment.')
    d.callout('What this means for a listener','A small estimated area can coexist with a second explanation or with missing traffic. Skyharmonic now shows explicit competing positions and times, preserves gaps in support and can withhold an answer.',warn=True)
    d.note('This note leads the edition. The original 38-page archive report follows with its own numbering. The public recording tests use supplied reference positions. The location trials in this work use simulated listeners. No enrolled field sessions or blind trials have been scored.')
    d.link('Interactive figure 1  /  Turn the third flight and listen',SITE+'#twins')
    d.link('Source, proof files, redacted outcomes and reproduction instructions',REPO)


def identification(d):
    d.page('Geometry   /   Model','What four exact samples determine',
           'One stationary microphone, one known straight path and one sustained tone. The time of the first sample is unknown.')
    d.sub('The signals being compared')
    d.para('Write the horizontal flight path as o + v s at emission time s, with speed V = |v| > 0 and fixed height h > 0. A receiver at p assigns elapsed time t to absolute time t + b. The unknown clock offset b is constant across passes. The sound speed c > V and the emitted frequency F > 0 are constant within a pass. Both may initially differ between proposed explanations.')
    d.para('Closest approach occurs at s0 = v . (p - o) / V². Let r be the slant range there. Subtract s0 from emission and arrival times to get u and x. A dot denotes the ordinary inner product. With beta = V/c and k = 1 - beta², finite propagation gives')
    d.equation('x = t + b - s0 = u + sqrt(r² + V² u²) / c',
               'u = [x - sqrt(beta² x² + k r² / c²)] / k')
    d.para('The first right-hand side increases strictly in u. The second line selects the causal root. A steady source advances phase by F cycles per emission second, so its received pitch is F times the derivative of u with respect to t. Put A = F/k, B = r sqrt(k)/V and tau = s0 - b.')
    d.equation('Q(t) = (t - tau)² + B²',
               'y(t)  = A [1 - beta (t - tau) / sqrt(Q(t))]',
               "y'(t) = -K / Q(t)^(3/2),     K = A beta B² > 0")
    d.sub('Uniqueness of the curve parameters')
    d.para("If the two curves agree at four distinct times, Rolle's theorem gives three distinct times at which their derivatives agree. At those times Q1 - (K1/K2)^(2/3) Q2 vanishes. A quadratic with three distinct roots is identically zero. Both Q polynomials have leading coefficient one. This forces equal K, tau and B. Equal K and B give equal A times beta. One original pitch then gives equal A. For the same known speed V, both explanations have the same F, c and r.")
    d.callout('Three samples can fail','Use equal A and tau = 0. Take beta = 1/3 and B² = 1 for one curve, and beta = 1/2 and B² = 7/2 for the other. Both give the same values at -1, 0 and 1 s but disagree at 2 s. A common height equal to one second of travel at speed V admits both slant ranges.',warn=True)
    d.note('This is identifiability in exact arithmetic with the same assigned path and harmonic. Numerical stability with noise, track changes, unknown associations or clock drift requires separate evidence.')


def identity(d):
    d.page('Geometry   /   Exact equality','Which positions remain indistinguishable?',
           'Let p and q be positions with proposed starts b and b + T. Their displacement is z = q - p.')
    d.sub('Proposition')
    d.para('For four or more shared times per path under the preceding assumptions, equal pitch is equivalent to equal F and c on that path and the conditions below, with e = T v - z.')
    d.equation('v . e = 0                    (2o - p - q) . e = 0')
    d.para('Proof. The closest ranges and recording-relative times agree. The squared ranges are the same parabola after a time shift T. Subtract their values at s + T and s. Heights cancel.')
    d.equation('|o + v(s + T) - q|² - |o + vs - p|²',
               '    = (2o - p - q) . e + (2s + T) v . e')
    d.para('Both coefficients must vanish. Conversely, the two conditions give equal propagation delays. Arrival times differ by T at corresponding emissions. Differentiation gives equal pitch on every pass.')
    velocity(d)
    d.sub('The midpoint matters')
    d.para('With T = 0, two nonparallel velocities force z = 0. Otherwise set w = z/T. The first condition is v . w = |v|², a circle with diameter from zero to w. When v differs from w, the nonzero vector e is perpendicular to both v and the vector from the midpoint to o. The line must contain the midpoint. A path with velocity exactly w can be displaced from it.')
    d.para('Two nonparallel velocities determine w. At their intersection m, the pair m ± T w/2 works for every admissible T. A third velocity off the circle rules out every distinct pair. Any positive speed along a heading perpendicular or opposed to w suffices.')
    d.link('Proof and exact hypotheses, including the displaced-line exception',DOC+'geometry.md')


def ambiguity(d):
    d.page('Bounds   /   Source variability','How much pitch variation hides a difference?',
           'A steady source is a strong assumption. This test asks how far the inferred tone must depart from steadiness for the observations to fit.')
    d.sub('An observed curve')
    d.para('At time i let y_i be positive measured pitch and d_i the predicted ratio of received to emitted pitch. A candidate explanation requires an unknown carrier F with every corrected frequency y_i / d_i between F(1 - a) and F(1 + a). Here a is a fractional allowance for source variation, measurement and modelling error.')
    d.equation('L = min(y_i / d_i)       U = max(y_i / d_i)',
               'a_min = (U - L) / (U + L)      F = (U + L) / 2')
    d.para('Any fit needs U/(1 + a) at most L/(1 - a). Equality gives both displayed values. Choose a separate carrier per pass. At a fixed position and clock, minimize each requirement over supplied tracks and sound speeds, then take the largest across passes. A shared position and time must survive every pass.')
    d.sub('A curve that could exist')
    d.para('For two positive motion profiles d and e, write H(d,e) for the maximum minus minimum of log(d_i / e_i) on common samples. This is the classical Hilbert projective distance on positive rays. Constant frequency scaling drops out. Ranges of sums are subadditive, so it obeys the triangle inequality.')
    d.equation('H(d,e) = range[log(d_i / e_i)]',
               'Minimum shared allowance = tanh(H(d,e) / 4)',
               'A common received curve is y_i = sqrt(d_i e_i)')
    d.para('For an observed curve, the minimum above equals tanh(H(y,d) / 2). If two explanations fit y with allowance a, the triangle inequality gives H(d,e) at most four times the inverse hyperbolic tangent of a. The geometric mean attains equality because its log ratio to either profile has exactly half the original range.')
    d.callout('Existence and measurement answer different questions','The shared curve gives a sharp worst case. A recording can lie outside both permitted bands. The test uses only sampled pitch and permits arbitrary changes inside the band. It makes no assertion about a plausible engine, the rest of the waveform or the probability of either source.')
    d.note('For two viable positions D metres apart, a single estimate misses one by at least D/2. The analogous clock bound is half the time span. These endpoints may come from different pairs. Neither bound is a confidence interval.')
    d.link('Try the place and clock witnesses',SITE+'#limits')


def turning(d):
    d.page('Design   /   Changing heading','The largest pitch gap can be the wrong target',
           'A different emitted tone can explain a large pitch gap at a single instant.')
    d.para('Let two aircraft fly east and north at 78.125 m/s through the same crossing. Put A at 1,406.25 m west and south of it, and B the same distances east and north. Shifting the start from -18 to +18 s moves each aircraft 2,812.5 m along its path. The velocity w is the sum of their two velocity vectors. A third aircraft flying at w also preserves this 36 s tie.')
    d.para('Rotate the third path about the crossing in 181 integer steps from 0 to 180 degrees at fixed speed and 1,450 m height. Use 222 quarter-second observations in 56 s. Compute the maximum difference in hertz for a 219 Hz source at 340 m/s. Separately compute the minimum common allowance, which is invariant to the choice of carrier.')
    rows=orientation(d)
    d.note('Figure 3. Horizontal axes are rotation in degrees. The solid curve on the right assumes 340 m/s. The dashed curve takes the least separation over all nine pairs of speeds from 333, 340 and 347 m/s. A high required allowance makes a common explanation harder.')
    d.table(['Turn','Peak gap','Tie at 340 m/s','Easiest tie over speeds'],
            [[str(i)+'°',fmt(rows[i][2],1)+' Hz',per(rows[i][0],3),per(rows[i][1],3)] for i in [0,45,90,97,180]],
            [62,110,153,189],highlight=(3,),step=18)
    d.para('A 97 degree turn maximizes the required allowance for each of the three fixed speeds and under the independent speed choices. At 5% the nominal curves cannot share a pitch sequence from 55 to 146 degrees inclusive. Allowing different speeds narrows this to 57 through 144 degrees. The largest instantaneous gap occurs at 180 degrees, which permits a shared sequence at 5%.')
    d.note('This optimum depends on the two locations, timing, paths and clip length. The two criteria make different assumptions about emitted pitch. The exercise uses only generated flights.')
    d.link('Change the allowance and see which turns separate the pair',SITE+'#twins')

def archive(d,report):
    a=report['allowance']
    t=a['total']
    d.page('Recordings   /   Fixed references','Could another start explain this pitch?',
           'The published Pathak recordings provide the observed tones. The known reference tracks also let us ask what a hypothetical tone could do.')
    d.para('We used the same central 24 s of 40 mono signals and the same artificial clock offsets as the earlier report. On each paired trajectory compare the nominal start with alternatives at least five seconds away within the search. Two such starts cannot both be within two seconds of a single estimate. The recording position stays fixed.')
    recording_bands(d,a['curves'])
    d.note('Figure 4. Each column is one recording. Blocks B1 to B6 are days. Dark marks satisfy the 1% allowance. Pale marks exceed it. Diagonals mark unavailable comparisons. The constructed rows use nested time spans with a common support mask. The measured rows use the original detected samples.')
    d.table(['Allowance','8 s','16 s','24 s','Measured nominal','Measured both'],
            [[per(k/1e6,2)]+[t['settings'][str(k)][name] for name in ('8','16','24','nominal','shared')]
             for k in (2500,5000,10000,20000,50000)],[86,48,48,48,139,145],step=17,highlight=(2,))
    d.para('Thirty-five comparisons have support in each of the five columns. For 24 s the median minimum common allowance is 0.7102%. The measured median at the nominal start is 1.1776%. Allowing the measured tone at both starts requires a median 1.8259%. These quantities have different meanings. They do not measure an engine characteristic.')
    d.para('Removing the single most helpful extreme reduces the nominal median to 1.1086% and increases inclusion at 1% from 15 to 17. All reported decisions use every detected sample, without that deletion. Thirty-six recordings passed the signal screen. Thirty-one also had nominal support.')
    d.note('The first three columns use 32, 64 and 94 frame centres, respectively. Increasing the observed duration cannot lower the minimum for the same alternatives and samples. Stronger separation in these data is consistent with that nesting.')
    d.link('Inspect all 40 recordings by anonymous code and change the budget',SITE+'explorer.html#allowance')


def selection(d,report):
    t=report['allowance']['total']
    d.page('Recordings   /   Selective decisions','When a narrow fit is wrong',
           'Choose one flight from five and recover an artificial start time within two seconds.')
    d.para('Use 512 random partitions of the same 40 recordings. Each query has 61 integer clock corrections. A path and second require support at every measured sample. For a voluntary answer, require the original signal screen, exactly one surviving path and at most four seconds between its earliest and latest surviving offsets. Use their midpoint as the estimate.')
    d.sub('Voluntary decisions under fixed and learned allowances')
    keys=('2500','5000','10000','20000','50000','learned')
    def entry(key):
        row=t['settings'][key]
        label='Learned' if key=='learned' else per(int(key)/1e6,2)
        return [label]+[fmt(row[v]) for v in ('answer','correct','wrong','omitted','swapped','late','reverse')]
    d.table(['Rule','Answers','Correct','Wrong','Missing','Swap','+2 h','Reverse'],
            [entry(key) for key in keys],[68,67,64,63,68,62,60,62],step=19,highlight=(2,))
    d.note('Each column uses 20,480 repeated contests. The final four columns count answers after corruption. With a two-hour shift, 13,185 contests had any supported candidate. The other conditions all had at least one. Reversal tests order and preserves a possible association.')
    d.para('At 1%, answers came from twelve recordings. Four of them contributed at least one error. Of 2,846 answers, 382 touched a search boundary and 415 had no tested point at the exact midpoint, which can lie between integer seconds or in a gap. The map preserves the actual supported seconds.')
    d.para('The learned allowance uses the nearest-rank 90th percentile of screened, supported nominal fits on the other days. This yields 2.6191% or 3.2904%, depending on the fold. It includes 28 of 31 screened nominal cases but produces 627 wrong decisions and 1,050 answers after removal. No threshold was selected for deployment.')
    d.sub('Does the maximum deviation improve ranking?')
    n=t['queries']
    d.bars([(name,t['scores'][key]['first']/n,col) for name,key,col in [
       ('Support only','support',WARN),('Order reversed','reverse',WARN),
       ('Minimum allowance','main',ACCENT),('Log RMS','rms',ACCENT)]],reference=.2)
    d.note('First choices, chance at 20%. The root mean square (RMS) deviation of log corrected pitch about its fitted mean also won on the joint task, 11,322 versus 9,172. The contests reuse the same recordings.')
    d.link('Exact support masks, negative controls and day breakdown',DOC+'allowance-check.md')


def phase(d,report):
    d.page('Measurement   /   Frequency reassignment','What the pitch tracker missed',
           'An algebraic ambiguity is useful as a test signal because we know which differences a sound processor should preserve.')
    d.para('At zero turn the simulated sources emit 237, 184 and 219 Hz. The 36 s offset spans an integer number of cycles for each. With direct propagation, a fixed initial phase per source and pressure proportional to the sine of emission phase divided by range, both positions receive the same pressure. This special construction is stronger than the pitch result.')
    d.para('We synthesized each pressure trace independently. The largest absolute difference over 688,128 pairs of floating-point samples was below 0.000000015 on this build. Separate bisection of travel time agreed with the analytic pitch within a billionth of a hertz at 10,860 test points. Those are numerical checks of generated signals.')
    d.sub('Failure and correction')
    d.para('The standard tracker follows a ridge of spectral contrast. Even a clean moving line can fall away from the local contrast maximum. We tested a derivative-window frequency reassignment around each tracked bin. With sampling rate R, local offset j in samples, anchor f and Gaussian width s in samples, form')
    d.equation('z_j = signal_j exp[-j² / (2 s²)] exp[-2 pi i f j / R]',
               'f_new = f + R / (2 pi s²) Im[ sum(j z_j) / sum(z_j) ]')
    d.para('Here i is the imaginary unit and Im takes the imaginary part. Repeat with 14, 32 and 32 ms widths. A first local limit of 5% still missed the tail of the turned example. We widened the capture window on these same examples, limiting it to two initial Fourier standard deviations or 16% of the anchor, whichever is smaller.')
    d.table(['Third flight','Tracked A','Tracked B','Reassigned A','Reassigned B'],
            [['Original heading','3.37%','3.37%','0.01%','0.01%'],
             ['Turned 90°','4.63%','13.08%','0.01%','13.31%']],
            [138,80,80,108,108],step=20)
    d.note('Minimum variation at the two exact positions and clocks, rounded up to a 0.01 percentage point step. Values above 5% were evaluated directly at the named test positions. The interactive grid truncates at 5%.')
    m=report['learning']['total']
    d.callout('The field relevance of this repair remains open',
        f"Only {m['clean']} of {m['frames']:,} archive samples met the isolated-tone test. The display option requires at least 90% of a pass to meet it. No archive pass qualified. The default matcher stays unchanged.",warn=True)
    d.link('Play the pressure signals and compare both pitch estimators',SITE+'#twins')


def learning(d,report):
    a=report['learning']
    t=a['total']
    d.page('Learning   /   Six held-out days','Ranking well can coexist with abstention',
           'This is a controlled test of a no-match option. None of the fitted models changes the released location estimate.')
    d.para('Hold out one source day. Exclude its observations and trajectories before fitting. Train on each other supported signal twice, once with its nominal assignment and once with the paired path removed. A competing path from a training day may reappear at test. The full model takes four pitch losses and two amplitude losses.')
    d.equation('weight(path, second) = exp(intercept - weighted losses) / (61 K)',
               'weight(no match) = 1       K = number of offered paths')
    d.para('Unsupported states have zero weight. Normalize across all states. Fit nonnegative loss coefficients and a free intercept by mean log loss with a squared coefficient penalty of 0.005. A voluntary answer requires signal eligibility and over half the total weight on the winning path within two seconds of its highest-weight clock.')
    def result(name,label):
        r=t['methods'][name]
        return [label,per(r['first']/t['queries']),per(r['joint']/t['queries']),fmt(r['answer']),
                fmt(r['answer']-r['correct']),fmt(r['controls']['omitted'][0]),fmt(r['brier'],4)]
    d.table(['Model','Flight','Joint','Answers','Wrong','Removed','Loss'],
        [result(k,n) for k,n in [('support','Support only'),('ridge','Original RMS'),('phase','Reassigned RMS'),
         ('shape','Four pitch losses'),('full','All six losses'),('positive','No removal training')]],
        [125,60,59,72,62,73,63],highlight=(4,),step=17)
    d.note('Flight and Joint are forced first choices and joint hits within two seconds over 20,480 contests. Removed counts answers without the original flight. Loss is mean squared no-match probability error on balanced nominal and removal comparisons. All 35 eligible signals retained at least one competing track. A constant half probability scores 0.25.')
    d.para('All six full fits put weight on the original RMS and mean absolute pitch deviation only. The extra 24 joint hits over RMS alone conceal a loss of 456 on the largest day. The support-only model had lower no-match loss. Neither the full rule nor the original RMS model crossed the voluntary answer threshold.')
    d.callout('Training without removals changed the decision',
      'The positive-only rule answered 3,914 times, including 326 mistakes. It still answered on 1,576 removals and 1,196 swaps. One removal answer exceeded 90% model weight. Its 36 answers after a two-hour shift also count as failures.',warn=True)
    d.link('Explore the daily breakdown and alternate training rules',SITE+'explorer.html#learning')



def moving_spectrum(d,report):
    a=report['spectrum']
    m=a['total']['methods']
    d.page('Signal   /   Motion across a frequency band','Can a pattern of tones beat a single line?',
           'Adding spectrum alignment to the pitch line changed none of the joint hits. Alignment alone helped on some days and hurt on others.')
    d.para('A Doppler multiplier moves every spectral feature by the same distance on a logarithmic axis. For two frames, let d and e be the predicted multipliers. Write a and b for the normalized spectra, sampled at 256 bins per octave. Align their patterns in both directions, with zero outside the band.')
    d.equation('s = 256 log2(e/d)      C(s) = sum over k of a(k) b(k+s)',
               'Directional score = mean of C(s) - C(-s) over frame pairs')
    d.para('Identical patterns have even autocorrelation and cancel. Use 81.25 to 1,300 Hz and keep the single-line detector’s original frame times. Compare retained rows 4, 8, 16, 32 and 64 apart. A separate fit uses frequencies from 650 Hz up. The shared frame mask and possible harmonics limit independence.')
    names=[('ridge','Pitch RMS'),('forward','Direct alignment'),('direction','Directional alignment'),
           ('combined','Pitch and direction'),('upper','Upper octave'),('highband','Pitch and upper octave')]
    d.table(['Inputs','First flight','Joint hits','Gained','Lost','Loss'],
        [[title,*[fmt(m[k][f]) for f in ('first','joint','gained','lost')],fmt(m[k]['conditional'],4)]
         for k,title in names],[166,80,75,64,64,65],step=16.5,highlight=(3,))
    d.note('Same 20,480 contests and five-candidate masks as on R9. Gained and Lost count joint hits relative to pitch on those exact contests. Loss is the squared probability error for no match. All six omission-trained models declined every voluntary decision.')
    gains(d,a['days'])
    d.note('Figure 5. Directional alignment alone versus pitch RMS. Each bar counts changes in joint hits on a held-out day. The net gain is 403. Removing B1 would give a net loss of 22. This comparison reuses the same 40 recordings.')
    d.link('Explore the day effects and timing controls',SITE+'explorer.html#spectrum')
    d.link('Signal floor, leakage check, learning and all seven comparisons',DOC+'spectrum-check.md')


def sampling(d,report):
    a=report['limits']
    t=report['enclosure']['total']
    pairs=t['both']['levels']
    d.page('Virtual sites   /   Grids','A small region can be a sampling error',
           'Replay the same 24 generated pairs. In two scenes the planted position and second fit, yet none of the 2,248,704 sampled combinations fit at ±0.25%.')
    d.para('The 20 km square has 4,096 cells of side 312.5 m. Check each centre at all 61 integer start offsets, then add eight points per cell. A witness must fit all measured samples at one position and one start across both passes. Each pass can use its own supplied path and sound speed. Only after the search, check the planted point and second on the generating paths.')
    rows=[]
    for j,v in enumerate(pairs):
        rows.append([fmt(a['levels'][j]/100,2)+'%',v['exact'],v['centre'],v['true_cell'],v['unresolved_true'],
                     v['any'],v['unresolved_only'],v['empty']])
    d.table(['Limit','Exact','Centre','Nine','Missed','Any','Open only','Empty'],
            rows,[76,59,61,58,65,54,80,61],highlight=(1,),step=19)
    d.note('The first four counts concern the planted pair. Exact uses the injected position. Centre and Nine use the containing cell at its true second. Missed counts exact fits lost even with nine probes. The final three columns partition the 24 scenes into witnessed somewhere, unresolved only and excluded everywhere at whole seconds.')
    d.sub('How can an unsampled point survive?')
    d.para('For a motion multiplier in [l, u] and pitch y, the corrected value is between y/u and y/l. Bound these intervals throughout each square. Let A be the greatest lower endpoint and B the smallest upper endpoint. The minimum pitch allowance is at least max(0, (A - B)/(A + B)). A path failing this relaxed check can be discarded. Passing leaves the box open until a point is tested.')
    d.callout('One centre fit, six missed pairs',
      'At ±0.50%, the only centre fit missed the planted cell and second. Three of the six exact fits were recovered with nine probes. Across all scenes this gave nine witnessed cell and second pairs, with 675 more unresolved.',warn=True)
    d.para('At ±2%, four centre sets appeared to span at most 500 m and four seconds. None remained that narrow with nine points. At ±5%, two swapped sounds and one missing flight still gave narrow sampled sets. An apparent concentration alone cannot validate the source association.')
    d.link('Change the allowance on the paired simulations',SITE+'explorer.html#finite')
    d.link('Every scene, the relaxation and all controls',DOC+'limits-check.md')


def continuous_method(d):
    d.page('Virtual sites   /   Continuous time','One answer for every explanation',
           'Could one place and time be within 250 m and two seconds of every fit? The proposed centre need not itself be feasible.')
    triangle(d)
    d.note('Figure 6. A single estimate can fail a worst-case target even when the most distant pair passes the diameter test. Geometry alone can establish a lower bound.')
    d.para('Assign the tested fits p nonnegative weights w that sum to one. Let m be their weighted mean. Expanding the squares gives the identity below. The weighted variance L is a lower bound on the largest squared miss at any proposed point q.')
    d.equation('sum w |p - q|² = L + |m - q|²          L = sum w |p - m|²',
               'L after shifting weight g toward p = (1 - g) (L + g |p - m|²)')
    d.para('At each step choose a farthest point. For its squared distance D from m, use g = (D - L)/(2D) if D is positive. This maximizes the new bound on that step. Separately, the greatest distance from a trial centre to any corner of any surviving square gives an upper bound. Each iteration is useful even if it stops short of the best centre.')
    d.sub('A search that can stay undecided')
    d.para('Start with the full square and ±30 seconds. Split each spatial square in four and its time interval in two. Apply the pitch relaxation to all eight boxes. Time uncertainty a adds at most aV to the projection along a straight segment of speed V. The perpendicular distance is unchanged. Include every segment that could reach the frame and reject unsupported gaps.')
    d.para('Test the centre of each surviving box with the original motion equation. For time, use half the span of the witnesses and half the span of all remaining intervals. One excessive lower bound rules out a common answer. For a positive result require an actual witness and both upper bounds inside the targets. Otherwise continue until exclusion or a fixed computational limit.')
    d.link('Assumptions, numerical widening, stopping rule and finite limits',DOC+'continuous-design.md')




def swapped(d,report):
    a=report['continuous']
    d.page('Virtual sites   /   False precision','A tighter result after swapping the sound',
           'A tight fit alone cannot establish whether two sounds came from the same place.')
    misleading(d)
    d.note('Figure 7. Scene 111 at ±2%. Each dot shows a tested fit projected onto start shift and distance north in km. Points can overlap. The search stops on a decision. Counts do not measure confidence.')
    d.para('Both original signals were generated at one position. Every single spatial estimate misses some fit by at least 641 m. Any start misses some fit by at least 4.21 s. Keep the candidate tracks and first sound. Replace the second with the waveform from scene 112. The surviving set now fits inside 187 m and 1.56 s of a common estimate. No common recorder produced this pair.')
    def counts(k):
        v=a['total']['both'][str(k)]
        return [fmt(k/100,2)+'%',*[v[key] for key in ('found','bounded','apart','empty','open')]]
    d.table(['Limit','Witness','Bounded','Apart','Empty','Unresolved'],
            [counts(v) for v in (25,50,100,200,500)],[75,80,87,73,73,94],step=17,highlight=(1,))
    d.note('Unswapped two-pass simulations, 24 per row. Witness counts scenes with an actual fit. The final four columns partition all scenes. Bounded requires a witness and a covering radius at most 250 m in space and two seconds in time. Apart requires evidence ruling out such a cover.')
    d.para('At ±0.50% the continuous search found a fit near the planted pair in all six cases with an exact fit. Three admitted a common cover and three ruled it out. At ±2%, no genuine pair admitted a common cover, yet three of 24 swaps did. The removed-flight and two-hour controls both yielded 24 exclusions at ±2%.')
    d.note('The 480 comparisons reused familiar cases. Stop by 11 splits or 48,000 boxes, with a smaller cap for large inputs. Round spatial and clock bounds outward. Numerical safeguards were tested against separate roots. They have no formal floating-point guarantee.')
    d.link('Listen to both versions of scene 111 and inspect their fitted times',SITE+'#precision')
    d.link('Continuous comparison, generator settings and unresolved cases',DOC+'continuous-check.md')


def exact_radii(d,report):
    r=report['radius']
    a=r['total']
    d.page('Virtual sites   /   Exact geometry','When a tiny circle still says too little',
           'A circle just 39.4 m in radius covers the remaining boxes in scene 705 at ±0.25%. The search did not confirm a single compatible point there.')
    d.sub('Separate the geometric question from the acoustic one')
    d.para('Take the last completed level of each search. Find the smallest circle around the tested fits and a second one around every corner of each remaining square. The first radius bounds the required error from below. The second bounds it from above because a disc containing all four corners contains the whole square.')
    d.para('Each circle carries a short proof. Check that every point lies inside or on the circle. Find up to three boundary points whose weighted mean is its centre, with nonnegative weights summing to one. The identity on R12 then rules out any smaller disc. All coordinates here are integer grid indices. We compare squared distances as fractions.')
    remaining_radii(d,r)
    d.note('Figure 8. Four unresolved searches had tested fits. A dot marks the lower bound and a square marks the upper one. All four intervals cross the 250 m line. The other eight unresolved searches had no confirmed fit.')
    d.para(f'Of {a["n"]} searches, {a["states"]["empty"]} ended empty. Of the remaining 140, a pair fixed the outer circle in {a["outer"]["2"]} and a triple in {a["outer"]["3"]}. Seven inner circles needed a triple. In every spatial conflict a pair alone was enough to rule out the target. Time alone ruled it out in {a["clock"]} cases.')
    d.callout('Sharper numbers, the same decisions',
      'The largest changes were 19.4 m on the lower side and 72.2 m on the upper side, both in cases already separated by kilometres. The same 12 stayed open at this step. The three misleading swaps still fit inside the targets.',warn=True)
    d.note('Exact arithmetic applies to the finite geometry. The input comes from a numerical model of propagation and pitch. Its classifications and the completeness of its search have separate tests.')
    d.link('All remaining cases, support checks and replay commands',DOC+'radius-check.md')


def projections(d,report):
    a=report['projection']
    d.page('Conditional inference   /   Independent checks','Two samples can rule out a region',
           'We returned to the twelve unresolved cases, then checked all 480 comparisons. Every argument starts at the full domain or supplies two incompatible fits.')
    d.para('On a horizontal path, move the recorder by the distance and direction of one second of flight and shift its start forward one second. The pitch history is unchanged wherever supported. For velocity v, horizontal intercept A, recorder p, height h and clock b, write M for speed squared. Let X include sample time t and let Q be a signed perpendicular projection.')
    d.equation('X = v . (A - p) + M (b + t)       Q = det(v, A - p)       k = 1 - M/c²',
               'D = (1 - X sqrt(M) / sqrt(c² X² + (c² - M) (Q² + M h²))) / k')
    d.para('The frequency factor D decreases with X. At fixed X its extrema occur at the limits of |Q|. Use rectangles in these two variables to bound each factor. For received frequency f and factor between l and u, the corrected pitch lies between f/u and f/l. With allowance a, two samples exclude the rectangle if')
    d.equation('f_i l_j (1 - a) > f_j u_i (1 + a).')
    proof_counts(d,a['conditions'])
    d.note('Figure 9. Left to right, the bars show the shares with no fit, incompatible alternatives and one common cover. The numbers give counts. These 480 tests reuse 24 scenes. Every previously definite decision recurred. Of the twelve open cases, eight ended empty and four had covers.')
    d.para('An integer checker verifies segment deviations from the nominal line, bounds each square root and checks every binary split. It allowed 263 exclusions using a single pass, 13 after testing the joint domain and 72 by timing alone. Other decisions required actual fits. A separate bisection check tested 65,404 arrivals at those points.')
    d.link('Error bounds, support tests and exact comparisons',DOC+'projection-math.md')


def cover_truth(d,report):
    d.page('Conditional inference   /   Truth after locking','How close were the proposed centres?',
           'Of 192 paired or drifting tests with a common origin, 14 admitted a small enough cover. They came from ten simulated scenes.')
    d.para('We fixed the proof centres, then compared them with the generated positions and clock shifts. We knew earlier outcomes on these scenes. This is an exploratory diagnostic. The centres need only cover every compatible point within the two error targets. They need not themselves fit the pitch.')
    cover_errors(d,report['covers'])
    d.note('Figure 10. All 14 eligible covers. Segments start at zero. Errors round up to the next metre and millisecond after testing the unrounded targets. Dots mark a planted position and clock that fit the generating paths. Squares mark failure at that exact point.')
    d.para('All 14 centres were within 167 m and 0.653 s of the virtual recorder. Seven of the exact planted pairs still failed the original path and pitch test. A close estimate and a compatible true position are distinct. At ±0.25% in scene 705 the last boxes fit inside 39.4 m, yet the independent search ruled out every point.')
    d.callout('Three covers had no common truth',
       'The swapped pairs in 104, 111 and 705 at ±2% passed the same cover test. Assigning a location error would invent a shared origin. In the other 463 comparisons there was no centre to score.',warn=True)
    d.link('Inspect any of the 480 comparisons',SITE+'explorer.html#proofs')
    d.link('Every error, the proof bundle and offline verification',DOC+'projection-check.md')


def opportunities(d,report):
    a=report['choice']
    d.page('Civil traffic   /   Replay','What could perfect scheduling rescue?',
           'Try every subset of up to three usable passes, holding the estimator and gate fixed.')
    d.para('The sealed civil traffic day near SFO supplies 32 consecutive 45-minute windows. Assign a virtual position and clock correction to each. Use simulated arrivals, speeds and ranges with errors from the published comparisons. This experiment has actual flight reports but no observed audio.')
    traffic_day(d,a)
    d.note('Figure 11. Consecutive 45-minute windows on 15 December 2026 UTC. Counts and plus signs show availability and possible answers. Gray indicates zero. Initial forecasts with a six-second feed delay.')
    d.para('Inspect signals in order of completion. Under this detector the gate for each signal is independent of previous measurements. A failed attempt costs a real selector one slot but leaves the estimator unchanged. For hindsight we can drop those attempts and enumerate all singles, pairs and triples from the usable signals. At each delay repeat after refitting the path with reports received by inspection end.')
    rows=[]
    for delay in ('0','6','30'):
        for key in ('forecast','updated'):
            b=a['total'][delay][key]['bound']
            rows.append([delay+' s',key,*[fmt(b[k]) for k in ('none','tested','accepted','possible','km','near')]])
    d.table(['Delay','Geometry','None','Tested','Accepted','Windows','1 km','250 m'],rows,
            [50,87,48,59,75,77,55,63],step=17,left=(0,1),highlight=(2,))
    d.note('None counts windows with zero usable passes. Tested and Accepted count subsets. The final three columns count windows with an accepted subset, one within 1 km and one within 250 m respectively. A change in feed delay can also change forecasts and simulated readings.')
    d.callout('Many combinations can belong to just one window',
              'At six seconds, 66 of the 78 accepted subsets came from G32. Updating the paths increased accepted subsets to 197 but reduced the number of answerable windows from four to two. Every original opportunity for acceptance occurred at virtual site S4.')
    d.link('Browse every window, its selected passes and the attainable counts',SITE+'explorer.html#choice')


def policy_results(d,report):
    a=report['choice']
    d.page('Civil traffic   /   Selection','What the selectors actually achieved',
           'A failed inspection consumes one slot. At six seconds of feed delay no rule capped at three inspections returned a single answer.')
    d.para('Choose only from received forecasts while the inspection remains possible. Quality becomes visible at the end of the two minutes. Keep each reservation fixed for the updated score. The earlier Next, Geometry and Uncertainty rules are described in the archive report. The unlimited rule inspects every eligible pass.')
    d.para('Reach estimates the probability of capturing an event. Distance rewards pairs of locations over 500 m apart that can both hear it. Separation also requires predicted shapes to disagree beyond 2%. Defer can wait for a stronger visible opportunity. These are design scores on forecasts, with no new observed pitch.')
    labels=[('next','Next'),('geometry','Geometry'),('uncertainty','Uncertainty'),('reach','Reach'),
            ('distance','Distance'),('separate','Separation'),('defer','Defer'),('all','All')]
    def entry(k,title):
        p=a['total']['6']['forecast']['policies'][k]
        first=a['matched']['forecast']['all']['ranked_only']['levels'][1][k]
        new=a['matched']['updated']['all']['ranked_only']['levels'][1][k]
        assert first['k']==new['k']==8
        return [title,p['inspected'],p['inspected']-p['usable'],p['answers'],fmt(first['mean_area_km2'],1),
                fmt(new['mean_area_km2'],1),fmt(first['mean_wait_all_min'],1),fmt(first['mean_cpu_all_ms'],2)]
    d.table(['Rule','Charged','Discard','Answers','Area','Updated','Wait','CPU'],
            [entry(k,v) for k,v in labels],[98,60,64,61,54,65,57,55],step=17,highlight=(3,5))
    d.note('First three counts are actual schedules across 32 windows with original paths. Areas in km² are retrospective means forced to eight rankings per rule at 90% empirical coverage. Updated uses the same reservations with revised geometry. Mean wait in minutes and process CPU in milliseconds cover all windows with the initial forecasts.')
    d.para('Even the primary pair had no common positive answer rate. Forcing ranks includes rejected results and can select different windows. Reach and Separation gave identical published inspection diagnostics and outcomes apart from CPU. Of 3,798 jointly reachable and separated draws on the selected flights, 3,638 already passed the shape test.')
    d.para('The unrestricted estimate missed by 8.42 km and its region excluded the site. With updates, two unrestricted answers missed by 1,036 and 1,212 m. Only the former region contained the site. The seven capped rules made seven false decisions in total on swapped measurements, including two from Defer. The two-hour and missing-association controls gave no answers.')
    d.note('Only two of the 32 windows had no eligible forecast. In another 15 windows the detector or estimator rejected every opportunity. Access to more flight reports cannot by itself ensure a reliable acoustic measurement.')
    d.link('Every control, matched rates, area calculation and timing caveats',DOC+'choice-check.md')




def assignments(d,report):
    a=report['allocation']
    h=a['histograms']
    d.page('Civil traffic   /   Matched windows','The same day at four virtual sites',
           'Repeat every window at all four sites to separate time of day from position.')
    d.para('Keep traffic, clock, error draws, six-second delay and forecasts fixed within a window. Moving the listener can change the flight segment supplying the measurement. We locked all 128 predictions before scoring. All 32 original outcomes recurred.')
    labels=[('usable','A usable pass'),('answers','An accepted subset'),('km','Also within 1 km'),('near','Also within 250 m')]
    d.table(['Condition','S1','S2','S3','S4','Mixed','None','All'],
        [[v,*h[k]['sites'],h[k]['mixed'],h[k]['never'],h[k]['always']] for k,v in labels],
        [146,46,46,46,46,65,60,59],step=17.5,highlight=(1,))
    d.note('Windows per virtual site out of 32. The last three columns count windows with differing site outcomes, no qualifying sites and all four sites qualifying. Hindsight can consider every usable subset of at most three passes.')
    balanced(d,h)
    d.note('Figure 12. Each site gets eight windows. The original schedule, in amber, lies at the median. Only S4 qualified. Choosing its eight windows from 15 productive and 17 other windows yields the same distribution.')
    d.para('Start with one empty schedule. Assign each window in turn to every site still below capacity. Accumulate multiplicities by the four site totals and the number of successful windows. This counts all 99,561,092,450,391,000 balanced assignments. Their mean number of answerable windows is 3.75. In 40.81% no window can give an accepted answer within 1 km.')
    d.callout('Without hindsight, all 11 answers missed',
      'Next and Separation each answered three times. All passes answered five times. All eleven regions excluded the simulated position and each point missed by over 1 km. Some readings were reused.',warn=True)
    d.link('Trade two time windows and inspect the exact counts',SITE+'explorer.html#assignment')


def interpretation(d):
    d.page('Discussion   /   Scope','What can one recording establish?',
           'A compatible explanation may still have little weight, and a likely one can still be wrong.')
    d.sub('What the mathematics changes')
    d.para('A flight passing east and another passing north can preserve a change in both clock and position. In the ideal assigned-path model the velocity circle gives an explicit test for this possibility. It also suggests what would break the tie. The largest pitch gap is a poor design criterion when the emitted frequency is unknown. A change in shape can be more informative.')
    d.para('Once pitch variation is allowed, grid spacing itself can hide alternatives. The interval calculation bounds a conditional set of explanations. The probability map gives weights under a different error model. Neither calculation tests whether two sounds actually share a receiver. Swapped audio can reduce both the fitted area and the worst-case spread.')
    d.sub('What the recordings establish')
    d.para('Ordered pitch and motion of the wider spectrum contain information about the supplied flights in a five-way comparison. A forced ranking can be useful even when the model has no basis to volunteer a location. The apparent advantage of the direction score is fragile across days. These clips were selected for study. The distribution of missing flights in continuous recordings is unknown.')
    d.sub('What would change the decision')
    d.para('Preserve the original estimator for prospective comparison. Evaluate changes to signal detection, time support and aircraft geometry separately from the choice of pass. Require gains at the same positive rate of accepted answers and the same empirical coverage. Include failures by site and day. Reject any claim based on polishing only the successful examples.')
    d.callout('The field study is still open',
       'No development or blind session has been run here. The plan calls for 12 development sessions followed by 20 preregistered blind trials, at least four sites and three days, including two unseen sites. Twelve accepted answers, an accepted median of 250 m or less and a 90th percentile of 1 km or less are aspirations.')
    d.para('Use consented stationary sites only. Remove location cues, lock the answer before the truth is released and retain every window, including those with no eligible pass. The exploratory app cannot provide independent consent or custody verification.')
    d.link('Enrollment, commitments, failure accounting and release of truth',DOC+'protocol/field.md')


def sources(d):
    d.page('References   /   Further reading','Inputs, methods and reproducibility',
           'The following sources complement the references in the archive report. Links lead to the original papers, public data or executable checks.')
    d.sub('Research inputs')
    d.link('Pathak, Rakestraw and Singh  /  Doppler analysis of aircraft passages',
           'https://arxiv.org/abs/2611.12033','The 40 paired reference cases, the physical model and the two published fit methods.')
    d.link('Pathak  /  Aircraft analysis data, version 2','https://zenodo.org/records/24075029',
           'Timing references, summary data and published figures. The second-edition waveform ZIP was unavailable for direct PCM identity checking.')
    d.link('Pathak  /  First-edition research archive','https://zenodo.org/records/23424278',
           'The four verified source bundles provided the 40 raw recordings and trajectories. They are not redistributed in this release.')
    d.link('AircraftWitness  /  Flight-based evidence and its failure controls','https://arxiv.org/abs/2611.08791',
           'We rescored the released outcomes and checked reference digests. No search for a third-party recording site was performed.')
    d.sub('Mathematical and measurement context')
    d.link('Alejos and Muñoz  /  Doppler phase analysis','https://arxiv.org/abs/2308.08566')
    d.link('Martín and colleagues  /  Acoustic Doppler tracking and spectral stretch','https://doi.org/10.1016/j.ast.2012.11.011')
    d.link('Auger and Flandrin  /  Time-frequency reassignment','https://www.acousticslab.org/learnmoresra/files/augerflandrin1995ieee43.pdf')
    d.link('Nielsen and Sun  /  Geometry of positive rays','https://proceedings.mlr.press/v221/nielsen23a.html')
    d.link('Bertsekas and Rhodes  /  State estimation under bounded uncertainty','https://web.mit.edu/dimitrib/www/RecursiveStateEstimation.pdf')
    d.link('Welzl  /  Smallest enclosing disks','https://www.ibr.cs.tu-bs.de/courses/ws2122/ag/otherstuff/smallest-disk-welzl.pdf')
    d.sub('What can be checked offline')
    d.para('The scorer recounts the public outcomes and exact schedule counts without access to a site, a recording or a network. The reproduction package includes the synthetic generators, numerical tests and manuscript source. Repeating the signal comparisons requires the separately obtained, verified research inputs.')
    d.link('Reproduction and edition notes',DOC+'reproduction.md')
    d.link('Algebraic checks and their limits',REPO+'tree/main/proof')
    d.link('Data terms, attribution, coverage and latency',DOC+'data.md')
    d.note('The next section preserves the earlier archive analysis with its original numbering. The new comparisons reuse its cohorts. Do not add the study sizes together.')


def research_note(d,report):
    d.pdf.setTitle('Skyharmonic | One sound, two places, two clocks')
    d.begin_part('Identifiability and the choice of a pass','R')
    cover(d,report)
    identification(d)
    identity(d)
    ambiguity(d)
    turning(d)
    archive(d,report)
    selection(d,report)
    phase(d,report)
    learning(d,report)
    moving_spectrum(d,report)
    sampling(d,report)
    continuous_method(d)
    swapped(d,report)
    exact_radii(d,report)
    projections(d,report)
    cover_truth(d,report)
    opportunities(d,report)
    policy_results(d,report)
    assignments(d,report)
    flight_ranks(d,report)
    influence_page(d,report)
    local_page(d,report)
    turns_page(d,report)
    held_page(d,report)
    assignment_page(d,report)
    decisions(d,report)
    timing_page(d,report)
    interpretation(d)
    sources(d)
    d.begin_part('Archive analysis and virtual trials')
