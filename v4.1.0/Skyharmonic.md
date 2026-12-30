# One sound, two places, two clocks

When can a passing aircraft distinguish where and when a recording began?

**Figure 1.** Two paths cross at right angles. At the original third heading A and B have identical pitch curves. A 90 degree turn separates the two predictions. Both use 219 Hz and 340 m/s.

Figure 1. Three straight paths cross the same point at different times. A and B are 3.98 km apart. The solid and dashed traces show the pitch of the third flight at A and B. The upper pair coincides. The lower pair separates after a change of heading. All signals in this figure are generated.

### Abstract

Two crossing aircraft can leave exactly the same pitch history at different places and times. We characterize when this happens for known straight paths, a stationary receiver, unknown steady tones and a shared clock offset. Four exact samples per path suffice for the argument. Our example retains both explanations after a third crossing flight.

On 35 public paths, 23 admit a constructed tone at two starts under a 1% allowance. Measured pitch fits both in five cases. An integer check verifies 480 tests on 24 simulations. Three false associations admit small covers. Withheld-pass forecasts can improve on unrelated sounds. A score that wins 135 of 153 two-way exchanges recovers one of 18 links in a complete assignment.

> **What this means for a listener**
>
> A small estimated area can coexist with a second explanation or with missing traffic. Skyharmonic now shows explicit competing positions and times, preserves gaps in support and can withhold an answer.

This note leads the edition. The original 38-page archive report follows with its own numbering. The public recording tests use supplied reference positions. The location trials in this work use simulated listeners. No enrolled field sessions or blind trials have been scored.

[Interactive figure 1  /  Turn the third flight and listen](https://nazeeh111.github.io/Skyharmonic/#twins)

[Source, proof files, redacted outcomes and reproduction instructions](https://github.com/nazeeh111/Skyharmonic/)

## What four exact samples determine

One stationary microphone, one known straight path and one sustained tone. The time of the first sample is unknown.

### The signals being compared

Write the horizontal flight path as o + v s at emission time s, with speed V = |v| > 0 and fixed height h > 0. A receiver at p assigns elapsed time t to absolute time t + b. The unknown clock offset b is constant across passes. The sound speed c > V and the emitted frequency F > 0 are constant within a pass. Both may initially differ between proposed explanations.

Closest approach occurs at s0 = v . (p - o) / V². Let r be the slant range there. Subtract s0 from emission and arrival times to get u and x. A dot denotes the ordinary inner product. With beta = V/c and k = 1 - beta², finite propagation gives

```
x = t + b - s0 = u + sqrt(r² + V² u²) / c
u = [x - sqrt(beta² x² + k r² / c²)] / k
```

The first right-hand side increases strictly in u. The second line selects the causal root. A steady source advances phase by F cycles per emission second, so its received pitch is F times the derivative of u with respect to t. Put A = F/k, B = r sqrt(k)/V and tau = s0 - b.

```
Q(t) = (t - tau)² + B²
y(t)  = A [1 - beta (t - tau) / sqrt(Q(t))]
y'(t) = -K / Q(t)^(3/2),     K = A beta B² > 0
```

### Uniqueness of the curve parameters

If the two curves agree at four distinct times, Rolle's theorem gives three distinct times at which their derivatives agree. At those times Q1 - (K1/K2)^(2/3) Q2 vanishes. A quadratic with three distinct roots is identically zero. Both Q polynomials have leading coefficient one. This forces equal K, tau and B. Equal K and B give equal A times beta. One original pitch then gives equal A. For the same known speed V, both explanations have the same F, c and r.

> **Three samples can fail**
>
> Use equal A and tau = 0. Take beta = 1/3 and B² = 1 for one curve, and beta = 1/2 and B² = 7/2 for the other. Both give the same values at -1, 0 and 1 s but disagree at 2 s. A common height equal to one second of travel at speed V admits both slant ranges.

This is identifiability in exact arithmetic with the same assigned path and harmonic. Numerical stability with noise, track changes, unknown associations or clock drift requires separate evidence.

## Which positions remain indistinguishable?

Let p and q be positions with proposed starts b and b + T. Their displacement is z = q - p.

### Proposition

For four or more shared times per path under the preceding assumptions, equal pitch is equivalent to equal F and c on that path and the conditions below, with e = T v - z.

```
v . e = 0                    (2o - p - q) . e = 0
```

Proof. The closest ranges and recording-relative times agree. The squared ranges are the same parabola after a time shift T. Subtract their values at s + T and s. Heights cancel.

```
|o + v(s + T) - q|² - |o + vs - p|²
    = (2o - p - q) . e + (2s + T) v . e
```

Both coefficients must vanish. Conversely, the two conditions give equal propagation delays. Arrival times differ by T at corresponding emissions. Differentiation gives equal pitch on every pass.

**Figure 2.** In velocity space east, north and their sum w lie on the same circle through zero. The third velocity turned by 90 degrees lies outside it.

### The midpoint matters

With T = 0, two nonparallel velocities force z = 0. Otherwise set w = z/T. The first condition is v . w = |v|², a circle with diameter from zero to w. When v differs from w, the nonzero vector e is perpendicular to both v and the vector from the midpoint to o. The line must contain the midpoint. A path with velocity exactly w can be displaced from it.

Two nonparallel velocities determine w. At their intersection m, the pair m ± T w/2 works for every admissible T. A third velocity off the circle rules out every distinct pair. Any positive speed along a heading perpendicular or opposed to w suffices.

[Proof and exact hypotheses, including the displaced-line exception](https://github.com/nazeeh111/Skyharmonic/blob/main/docs/geometry.md)

## How much pitch variation hides a difference?

A steady source is a strong assumption. This test asks how far the inferred tone must depart from steadiness for the observations to fit.

### An observed curve

At time i let y_i be positive measured pitch and d_i the predicted ratio of received to emitted pitch. A candidate explanation requires an unknown carrier F with every corrected frequency y_i / d_i between F(1 - a) and F(1 + a). Here a is a fractional allowance for source variation, measurement and modelling error.

```
L = min(y_i / d_i)       U = max(y_i / d_i)
a_min = (U - L) / (U + L)      F = (U + L) / 2
```

Any fit needs U/(1 + a) at most L/(1 - a). Equality gives both displayed values. Choose a separate carrier per pass. At a fixed position and clock, minimize each requirement over supplied tracks and sound speeds, then take the largest across passes. A shared position and time must survive every pass.

### A curve that could exist

For two positive motion profiles d and e, write H(d,e) for the maximum minus minimum of log(d_i / e_i) on common samples. This is the classical Hilbert projective distance on positive rays. Constant frequency scaling drops out. Ranges of sums are subadditive, so it obeys the triangle inequality.

```
H(d,e) = range[log(d_i / e_i)]
Minimum shared allowance = tanh(H(d,e) / 4)
A common received curve is y_i = sqrt(d_i e_i)
```

For an observed curve, the minimum above equals tanh(H(y,d) / 2). If two explanations fit y with allowance a, the triangle inequality gives H(d,e) at most four times the inverse hyperbolic tangent of a. The geometric mean attains equality because its log ratio to either profile has exactly half the original range.

> **Existence and measurement answer different questions**
>
> The shared curve gives a sharp worst case. A recording can lie outside both permitted bands. The test uses only sampled pitch and permits arbitrary changes inside the band. It makes no assertion about a plausible engine, the rest of the waveform or the probability of either source.

For two viable positions D metres apart, a single estimate misses one by at least D/2. The analogous clock bound is half the time span. These endpoints may come from different pairs. Neither bound is a confidence interval.

[Try the place and clock witnesses](https://nazeeh111.github.io/Skyharmonic/#limits)

## The largest pitch gap can be the wrong target

A different emitted tone can explain a large pitch gap at a single instant.

Let two aircraft fly east and north at 78.125 m/s through the same crossing. Put A at 1,406.25 m west and south of it, and B the same distances east and north. Shifting the start from -18 to +18 s moves each aircraft 2,812.5 m along its path. The velocity w is the sum of their two velocity vectors. A third aircraft flying at w also preserves this 36 s tie.

Rotate the third path about the crossing in 181 integer steps from 0 to 180 degrees at fixed speed and 1,450 m height. Use 222 quarter-second observations in 56 s. Compute the maximum difference in hertz for a 219 Hz source at 340 m/s. Separately compute the minimum common allowance, which is invariant to the choice of carrier.

**Figure 3.** Over 181 integer rotations the greatest instantaneous difference occurs at 180 degrees. The strongest shape distinction occurs at 97 degrees. The solid shape curve assumes 340 m/s and the dashed curve allows three sound speeds separately.

Figure 3. Horizontal axes are rotation in degrees. The solid curve on the right assumes 340 m/s. The dashed curve takes the least separation over all nine pairs of speeds from 333, 340 and 347 m/s. A high required allowance makes a common explanation harder.

| Turn | Peak gap | Tie at 340 m/s | Easiest tie over speeds |
| --- | --- | --- | --- |
| 0° | 0.0 Hz | 0.000% | 0.000% |
| 45° | 46.4 Hz | 4.044% | 3.953% |
| 90° | 103.4 Hz | 6.790% | 6.589% |
| 97° | 110.4 Hz | 6.836% | 6.645% |
| 180° | 150.4 Hz | 3.712% | 3.638% |

A 97 degree turn maximizes the required allowance for each of the three fixed speeds and under the independent speed choices. At 5% the nominal curves cannot share a pitch sequence from 55 to 146 degrees inclusive. Allowing different speeds narrows this to 57 through 144 degrees. The largest instantaneous gap occurs at 180 degrees, which permits a shared sequence at 5%.

This optimum depends on the two locations, timing, paths and clip length. The two criteria make different assumptions about emitted pitch. The exercise uses only generated flights.

[Change the allowance and see which turns separate the pair](https://nazeeh111.github.io/Skyharmonic/#twins)

## Could another start explain this pitch?

The published Pathak recordings provide the observed tones. The known reference tracks also let us ask what a hypothetical tone could do.

We used the same central 24 s of 40 mono signals and the same artificial clock offsets as the earlier report. On each paired trajectory compare the nominal start with alternatives at least five seconds away within the search. Two such starts cannot both be within two seconds of a single estimate. The recording position stays fixed.

**Figure 4.** At ±1%, counts in row order are 33, 23, 15 and 5 of 35 supported comparisons. Each column is a recording. Five missing comparisons are retained.

Figure 4. Each column is one recording. Blocks B1 to B6 are days. Dark marks satisfy the 1% allowance. Pale marks exceed it. Diagonals mark unavailable comparisons. The constructed rows use nested time spans with a common support mask. The measured rows use the original detected samples.

| Allowance | 8 s | 16 s | 24 s | Measured nominal | Measured both |
| --- | --- | --- | --- | --- | --- |
| 0.25% | 20 | 13 | 9 | 0 | 0 |
| 0.50% | 28 | 17 | 14 | 0 | 0 |
| 1.00% | 33 | 27 | 23 | 15 | 5 |
| 2.00% | 35 | 33 | 30 | 27 | 20 |
| 5.00% | 35 | 35 | 35 | 33 | 31 |

Thirty-five comparisons have support in each of the five columns. For 24 s the median minimum common allowance is 0.7102%. The measured median at the nominal start is 1.1776%. Allowing the measured tone at both starts requires a median 1.8259%. These quantities have different meanings. They do not measure an engine characteristic.

Removing the single most helpful extreme reduces the nominal median to 1.1086% and increases inclusion at 1% from 15 to 17. All reported decisions use every detected sample, without that deletion. Thirty-six recordings passed the signal screen. Thirty-one also had nominal support.

The first three columns use 32, 64 and 94 frame centres, respectively. Increasing the observed duration cannot lower the minimum for the same alternatives and samples. Stronger separation in these data is consistent with that nesting.

[Inspect all 40 recordings by anonymous code and change the budget](https://nazeeh111.github.io/Skyharmonic/explorer.html#allowance)

## When a narrow fit is wrong

Choose one flight from five and recover an artificial start time within two seconds.

Use 512 random partitions of the same 40 recordings. Each query has 61 integer clock corrections. A path and second require support at every measured sample. For a voluntary answer, require the original signal screen, exactly one surviving path and at most four seconds between its earliest and latest surviving offsets. Use their midpoint as the estimate.

### Voluntary decisions under fixed and learned allowances

| Rule | Answers | Correct | Wrong | Missing | Swap | +2 h | Reverse |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0.25% | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 0.50% | 197 | 0 | 197 | 197 | 225 | 0 | 0 |
| 1.00% | 2,846 | 2,346 | 500 | 2,041 | 2,128 | 0 | 0 |
| 2.00% | 2,553 | 1,610 | 943 | 1,927 | 1,773 | 0 | 157 |
| 5.00% | 49 | 0 | 49 | 364 | 336 | 104 | 741 |
| Learned | 1,474 | 847 | 627 | 1,050 | 1,003 | 296 | 106 |

Each column uses 20,480 repeated contests. The final four columns count answers after corruption. With a two-hour shift, 13,185 contests had any supported candidate. The other conditions all had at least one. Reversal tests order and preserves a possible association.

At 1%, answers came from twelve recordings. Four of them contributed at least one error. Of 2,846 answers, 382 touched a search boundary and 415 had no tested point at the exact midpoint, which can lie between integer seconds or in a gap. The map preserves the actual supported seconds.

The learned allowance uses the nearest-rank 90th percentile of screened, supported nominal fits on the other days. This yields 2.6191% or 3.2904%, depending on the fold. It includes 28 of 31 screened nominal cases but produces 627 wrong decisions and 1,050 answers after removal. No threshold was selected for deployment.

### Does the maximum deviation improve ranking?

| Condition | Rate |
| --- | --- |
| Support only | 20.4% |
| Order reversed | 23.0% |
| Minimum allowance | 65.9% |
| Log RMS | 68.3% |

First choices, chance at 20%. The root mean square (RMS) deviation of log corrected pitch about its fitted mean also won on the joint task, 11,322 versus 9,172. The contests reuse the same recordings.

[Exact support masks, negative controls and day breakdown](https://github.com/nazeeh111/Skyharmonic/blob/main/docs/allowance-check.md)

## What the pitch tracker missed

An algebraic ambiguity is useful as a test signal because we know which differences a sound processor should preserve.

At zero turn the simulated sources emit 237, 184 and 219 Hz. The 36 s offset spans an integer number of cycles for each. With direct propagation, a fixed initial phase per source and pressure proportional to the sine of emission phase divided by range, both positions receive the same pressure. This special construction is stronger than the pitch result.

We synthesized each pressure trace independently. The largest absolute difference over 688,128 pairs of floating-point samples was below 0.000000015 on this build. Separate bisection of travel time agreed with the analytic pitch within a billionth of a hertz at 10,860 test points. Those are numerical checks of generated signals.

### Failure and correction

The standard tracker follows a ridge of spectral contrast. Even a clean moving line can fall away from the local contrast maximum. We tested a derivative-window frequency reassignment around each tracked bin. With sampling rate R, local offset j in samples, anchor f and Gaussian width s in samples, form

```
z_j = signal_j exp[-j² / (2 s²)] exp[-2 pi i f j / R]
f_new = f + R / (2 pi s²) Im[ sum(j z_j) / sum(z_j) ]
```

Here i is the imaginary unit and Im takes the imaginary part. Repeat with 14, 32 and 32 ms widths. A first local limit of 5% still missed the tail of the turned example. We widened the capture window on these same examples, limiting it to two initial Fourier standard deviations or 16% of the anchor, whichever is smaller.

| Third flight | Tracked A | Tracked B | Reassigned A | Reassigned B |
| --- | --- | --- | --- | --- |
| Original heading | 3.37% | 3.37% | 0.01% | 0.01% |
| Turned 90° | 4.63% | 13.08% | 0.01% | 13.31% |

Minimum variation at the two exact positions and clocks, rounded up to a 0.01 percentage point step. Values above 5% were evaluated directly at the named test positions. The interactive grid truncates at 5%.

> **The field relevance of this repair remains open**
>
> Only 25 of 2,961 archive samples met the isolated-tone test. The display option requires at least 90% of a pass to meet it. No archive pass qualified. The default matcher stays unchanged.

[Play the pressure signals and compare both pitch estimators](https://nazeeh111.github.io/Skyharmonic/#twins)

## Ranking well can coexist with abstention

This is a controlled test of a no-match option. None of the fitted models changes the released location estimate.

Hold out one source day. Exclude its observations and trajectories before fitting. Train on each other supported signal twice, once with its nominal assignment and once with the paired path removed. A competing path from a training day may reappear at test. The full model takes four pitch losses and two amplitude losses.

```
weight(path, second) = exp(intercept - weighted losses) / (61 K)
weight(no match) = 1       K = number of offered paths
```

Unsupported states have zero weight. Normalize across all states. Fit nonnegative loss coefficients and a free intercept by mean log loss with a squared coefficient penalty of 0.005. A voluntary answer requires signal eligibility and over half the total weight on the winning path within two seconds of its highest-weight clock.

| Model | Flight | Joint | Answers | Wrong | Removed | Loss |
| --- | --- | --- | --- | --- | --- | --- |
| Support only | 20.4% | 0.6% | 0 | 0 | 0 | 0.2476 |
| Original RMS | 68.3% | 55.3% | 0 | 0 | 0 | 0.2840 |
| Reassigned RMS | 68.0% | 45.6% | 0 | 0 | 0 | 0.2885 |
| Four pitch losses | 68.1% | 55.4% | 0 | 0 | 0 | 0.2824 |
| All six losses | 68.1% | 55.4% | 0 | 0 | 0 | 0.2824 |
| No removal training | 68.1% | 55.4% | 3,914 | 326 | 1,576 | 0.4122 |

Flight and Joint are forced first choices and joint hits within two seconds over 20,480 contests. Removed counts answers without the original flight. Loss is mean squared no-match probability error on balanced nominal and removal comparisons. All 35 eligible signals retained at least one competing track. A constant half probability scores 0.25.

All six full fits put weight on the original RMS and mean absolute pitch deviation only. The extra 24 joint hits over RMS alone conceal a loss of 456 on the largest day. The support-only model had lower no-match loss. Neither the full rule nor the original RMS model crossed the voluntary answer threshold.

> **Training without removals changed the decision**
>
> The positive-only rule answered 3,914 times, including 326 mistakes. It still answered on 1,576 removals and 1,196 swaps. One removal answer exceeded 90% model weight. Its 36 answers after a two-hour shift also count as failures.

[Explore the daily breakdown and alternate training rules](https://nazeeh111.github.io/Skyharmonic/explorer.html#learning)

## Can a pattern of tones beat a single line?

Adding spectrum alignment to the pitch line changed none of the joint hits. Alignment alone helped on some days and hurt on others.

A Doppler multiplier moves every spectral feature by the same distance on a logarithmic axis. For two frames, let d and e be the predicted multipliers. Write a and b for the normalized spectra, sampled at 256 bins per octave. Align their patterns in both directions, with zero outside the band.

```
s = 256 log2(e/d)      C(s) = sum over k of a(k) b(k+s)
Directional score = mean of C(s) - C(-s) over frame pairs
```

Identical patterns have even autocorrelation and cancel. Use 81.25 to 1,300 Hz and keep the single-line detector’s original frame times. Compare retained rows 4, 8, 16, 32 and 64 apart. A separate fit uses frequencies from 650 Hz up. The shared frame mask and possible harmonics limit independence.

| Inputs | First flight | Joint hits | Gained | Lost | Loss |
| --- | --- | --- | --- | --- | --- |
| Pitch RMS | 13,986 | 11,322 | 0 | 0 | 0.2840 |
| Direct alignment | 14,402 | 11,253 | 1,233 | 1,302 | 0.2651 |
| Directional alignment | 14,104 | 11,725 | 1,299 | 896 | 0.2539 |
| Pitch and direction | 13,986 | 11,322 | 0 | 0 | 0.2841 |
| Upper octave | 9,294 | 6,049 | 1,460 | 6,733 | 0.2747 |
| Pitch and upper octave | 13,986 | 11,322 | 0 | 0 | 0.2842 |

Same 20,480 contests and five-candidate masks as on R9. Gained and Lost count joint hits relative to pitch on those exact contests. Loss is the squared probability error for no match. All six omission-trained models declined every voluntary decision.

**Figure 5.** B1 lost 87 and gained 512. B2 lost 44 and gained 52. B3 lost 0 and gained 146. B4 lost 23 and gained 0. B5 lost 137 and gained 48. B6 lost 605 and gained 541.

Figure 5. Directional alignment alone versus pitch RMS. Each bar counts changes in joint hits on a held-out day. The net gain is 403. Removing B1 would give a net loss of 22. This comparison reuses the same 40 recordings.

[Explore the day effects and timing controls](https://nazeeh111.github.io/Skyharmonic/explorer.html#spectrum)

[Signal floor, leakage check, learning and all seven comparisons](https://github.com/nazeeh111/Skyharmonic/blob/main/docs/spectrum-check.md)

## A small region can be a sampling error

Replay the same 24 generated pairs. In two scenes the planted position and second fit, yet none of the 2,248,704 sampled combinations fit at ±0.25%.

The 20 km square has 4,096 cells of side 312.5 m. Check each centre at all 61 integer start offsets, then add eight points per cell. A witness must fit all measured samples at one position and one start across both passes. Each pass can use its own supplied path and sound speed. Only after the search, check the planted point and second on the generating paths.

| Limit | Exact | Centre | Nine | Missed | Any | Open only | Empty |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0.25% | 2 | 0 | 0 | 2 | 0 | 11 | 13 |
| 0.50% | 6 | 0 | 3 | 3 | 5 | 6 | 13 |
| 1.00% | 9 | 4 | 8 | 1 | 9 | 2 | 13 |
| 2.00% | 10 | 9 | 10 | 0 | 10 | 2 | 12 |
| 5.00% | 10 | 10 | 10 | 0 | 11 | 8 | 5 |

The first four counts concern the planted pair. Exact uses the injected position. Centre and Nine use the containing cell at its true second. Missed counts exact fits lost even with nine probes. The final three columns partition the 24 scenes into witnessed somewhere, unresolved only and excluded everywhere at whole seconds.

### How can an unsampled point survive?

For a motion multiplier in [l, u] and pitch y, the corrected value is between y/u and y/l. Bound these intervals throughout each square. Let A be the greatest lower endpoint and B the smallest upper endpoint. The minimum pitch allowance is at least max(0, (A - B)/(A + B)). A path failing this relaxed check can be discarded. Passing leaves the box open until a point is tested.

> **One centre fit, six missed pairs**
>
> At ±0.50%, the only centre fit missed the planted cell and second. Three of the six exact fits were recovered with nine probes. Across all scenes this gave nine witnessed cell and second pairs, with 675 more unresolved.

At ±2%, four centre sets appeared to span at most 500 m and four seconds. None remained that narrow with nine points. At ±5%, two swapped sounds and one missing flight still gave narrow sampled sets. An apparent concentration alone cannot validate the source association.

[Change the allowance on the paired simulations](https://nazeeh111.github.io/Skyharmonic/explorer.html#finite)

[Every scene, the relaxation and all controls](https://github.com/nazeeh111/Skyharmonic/blob/main/docs/limits-check.md)

## One answer for every explanation

Could one place and time be within 250 m and two seconds of every fit? The proposed centre need not itself be feasible.

**Figure 6.** An equilateral triangle with side 450 m has enclosing radius 259.8 m. Every two vertices can be covered within 250 m. All three cannot.

Figure 6. A single estimate can fail a worst-case target even when the most distant pair passes the diameter test. Geometry alone can establish a lower bound.

Assign the tested fits p nonnegative weights w that sum to one. Let m be their weighted mean. Expanding the squares gives the identity below. The weighted variance L is a lower bound on the largest squared miss at any proposed point q.

```
sum w |p - q|² = L + |m - q|²          L = sum w |p - m|²
L after shifting weight g toward p = (1 - g) (L + g |p - m|²)
```

At each step choose a farthest point. For its squared distance D from m, use g = (D - L)/(2D) if D is positive. This maximizes the new bound on that step. Separately, the greatest distance from a trial centre to any corner of any surviving square gives an upper bound. Each iteration is useful even if it stops short of the best centre.

### A search that can stay undecided

Start with the full square and ±30 seconds. Split each spatial square in four and its time interval in two. Apply the pitch relaxation to all eight boxes. Time uncertainty a adds at most aV to the projection along a straight segment of speed V. The perpendicular distance is unchanged. Include every segment that could reach the frame and reject unsupported gaps.

Test the centre of each surviving box with the original motion equation. For time, use half the span of the witnesses and half the span of all remaining intervals. One excessive lower bound rules out a common answer. For a positive result require an actual witness and both upper bounds inside the targets. Otherwise continue until exclusion or a fixed computational limit.

[Assumptions, numerical widening, stopping rule and finite limits](https://github.com/nazeeh111/Skyharmonic/blob/main/docs/continuous-design.md)

## A tighter result after swapping the sound

A tight fit alone cannot establish whether two sounds came from the same place.

**Figure 7.** Original pair has 15 tested fits. Second sound swapped has 380 tested fits. The swapped set is much narrower along the time and north axes.

Figure 7. Scene 111 at ±2%. Each dot shows a tested fit projected onto start shift and distance north in km. Points can overlap. The search stops on a decision. Counts do not measure confidence.

Both original signals were generated at one position. Every single spatial estimate misses some fit by at least 641 m. Any start misses some fit by at least 4.21 s. Keep the candidate tracks and first sound. Replace the second with the waveform from scene 112. The surviving set now fits inside 187 m and 1.56 s of a common estimate. No common recorder produced this pair.

| Limit | Witness | Bounded | Apart | Empty | Unresolved |
| --- | --- | --- | --- | --- | --- |
| 0.25% | 6 | 5 | 0 | 17 | 2 |
| 0.50% | 7 | 3 | 4 | 16 | 1 |
| 1.00% | 10 | 1 | 8 | 14 | 1 |
| 2.00% | 10 | 0 | 10 | 14 | 0 |
| 5.00% | 11 | 0 | 11 | 13 | 0 |

Unswapped two-pass simulations, 24 per row. Witness counts scenes with an actual fit. The final four columns partition all scenes. Bounded requires a witness and a covering radius at most 250 m in space and two seconds in time. Apart requires evidence ruling out such a cover.

At ±0.50% the continuous search found a fit near the planted pair in all six cases with an exact fit. Three admitted a common cover and three ruled it out. At ±2%, no genuine pair admitted a common cover, yet three of 24 swaps did. The removed-flight and two-hour controls both yielded 24 exclusions at ±2%.

The 480 comparisons reused familiar cases. Stop by 11 splits or 48,000 boxes, with a smaller cap for large inputs. Round spatial and clock bounds outward. Numerical safeguards were tested against separate roots. They have no formal floating-point guarantee.

[Listen to both versions of scene 111 and inspect their fitted times](https://nazeeh111.github.io/Skyharmonic/#precision)

[Continuous comparison, generator settings and unresolved cases](https://github.com/nazeeh111/Skyharmonic/blob/main/docs/continuous-check.md)

## When a tiny circle still says too little

A circle just 39.4 m in radius covers the remaining boxes in scene 705 at ±0.25%. The search did not confirm a single compatible point there.

### Separate the geometric question from the acoustic one

Take the last completed level of each search. Find the smallest circle around the tested fits and a second one around every corner of each remaining square. The first radius bounds the required error from below. The second bounds it from above because a disc containing all four corners contains the whole square.

Each circle carries a short proof. Check that every point lies inside or on the circle. Find up to three boundary points whose weighted mean is its centre, with nonnegative weights summing to one. The identity on R12 then rules out any smaller disc. All coordinates here are integer grid indices. We compare squared distances as fractions.

**Figure 8.** Four remaining intervals straddle 250 m. Lower bounds use the tested fits, upper bounds use all remaining corners. 104 Pitch drift 2% from 232.7 to 280.5 m. 108 Two passes 1% from 162.3 to 264.4 m. 701 Pitch drift 2% from 166.6 to 260.6 m. 706 Two passes 0.25% from 19.5 to 260.4 m.

Figure 8. Four unresolved searches had tested fits. A dot marks the lower bound and a square marks the upper one. All four intervals cross the 250 m line. The other eight unresolved searches had no confirmed fit.

Of 480 searches, 340 ended empty. Of the remaining 140, a pair fixed the outer circle in 91 and a triple in 49. Seven inner circles needed a triple. In every spatial conflict a pair alone was enough to rule out the target. Time alone ruled it out in 91 cases.

> **Sharper numbers, the same decisions**
>
> The largest changes were 19.4 m on the lower side and 72.2 m on the upper side, both in cases already separated by kilometres. The same 12 stayed open at this step. The three misleading swaps still fit inside the targets.

Exact arithmetic applies to the finite geometry. The input comes from a numerical model of propagation and pitch. Its classifications and the completeness of its search have separate tests.

[All remaining cases, support checks and replay commands](https://github.com/nazeeh111/Skyharmonic/blob/main/docs/radius-check.md)

## Two samples can rule out a region

We returned to the twelve unresolved cases, then checked all 480 comparisons. Every argument starts at the full domain or supplies two incompatible fits.

On a horizontal path, move the recorder by the distance and direction of one second of flight and shift its start forward one second. The pitch history is unchanged wherever supported. For velocity v, horizontal intercept A, recorder p, height h and clock b, write M for speed squared. Let X include sample time t and let Q be a signed perpendicular projection.

```
X = v . (A - p) + M (b + t)       Q = det(v, A - p)       k = 1 - M/c²
D = (1 - X sqrt(M) / sqrt(c² X² + (c² - M) (Q² + M h²))) / k
```

The frequency factor D decreases with X. At fixed X its extrema occur at the limits of |Q|. Use rectangles in these two variables to bound each factor. For received frequency f and factor between l and u, the corrected pitch lies between f/u and f/l. With allowance a, two samples exclude the rectangle if

```
f_i l_j (1 - a) > f_j u_i (1 + a).
```

**Figure 9.** Counts per test, in order of exclusion, incompatible fits and a common cover. First pass 22, 50, 0. Both passes 76, 33, 11. Pitch drift 51, 18, 3. Track missing 70, 2, 0. Sound swap 57, 12, 3. Time shift 72, 0, 0. The bars show fractions within each test.

Figure 9. Left to right, the bars show the shares with no fit, incompatible alternatives and one common cover. The numbers give counts. These 480 tests reuse 24 scenes. Every previously definite decision recurred. Of the twelve open cases, eight ended empty and four had covers.

An integer checker verifies segment deviations from the nominal line, bounds each square root and checks every binary split. It allowed 263 exclusions using a single pass, 13 after testing the joint domain and 72 by timing alone. Other decisions required actual fits. A separate bisection check tested 65,404 arrivals at those points.

[Error bounds, support tests and exact comparisons](https://github.com/nazeeh111/Skyharmonic/blob/main/docs/projection-math.md)

## How close were the proposed centres?

Of 192 paired or drifting tests with a common origin, 14 admitted a small enough cover. They came from ten simulated scenes.

We fixed the proof centres, then compared them with the generated positions and clock shifts. We knew earlier outcomes on these scenes. This is an exploratory diagnostic. The centres need only cover every compatible point within the two error targets. They need not themselves fit the pitch.

**Figure 10.** Upper bounds on distance and clock error for each proposed centre with a common origin. 102 Pair 0.25% 19 m and 65 ms. Planted point incompatible. 102 Pair 0.5% 19 m and 65 ms. Planted fit. 104 Drift 2% 53 m and 106 ms. Planted fit. 108 Pair 1% 57 m and 32 ms. Planted fit. 108 Drift 2% 46 m and 17 ms. Planted point incompatible. 111 Pair 0.25% 12 m and 76 ms. Planted point incompatible. 112 Pair 0.25% 34 m and 50 ms. Planted fit. 701 Pair 1% 167 m and 610 ms. Planted point incompatible. 701 Drift 2% 133 m and 375 ms. Planted point incompatible. 702 Pair 0.25% 11 m and 3 ms. Planted fit. 705 Pair 0.5% 122 m and 653 ms. Planted fit. 706 Pair 0.25% 34 m and 181 ms. Planted point incompatible. 709 Pair 0.25% 6 m and 14 ms. Planted point incompatible. 709 Pair 0.5% 36 m and 250 ms. Planted fit.

Figure 10. All 14 eligible covers. Segments start at zero. Errors round up to the next metre and millisecond after testing the unrounded targets. Dots mark a planted position and clock that fit the generating paths. Squares mark failure at that exact point.

All 14 centres were within 167 m and 0.653 s of the virtual recorder. Seven of the exact planted pairs still failed the original path and pitch test. A close estimate and a compatible true position are distinct. At ±0.25% in scene 705 the last boxes fit inside 39.4 m, yet the independent search ruled out every point.

> **Three covers had no common truth**
>
> The swapped pairs in 104, 111 and 705 at ±2% passed the same cover test. Assigning a location error would invent a shared origin. In the other 463 comparisons there was no centre to score.

[Inspect any of the 480 comparisons](https://nazeeh111.github.io/Skyharmonic/explorer.html#proofs)

[Every error, the proof bundle and offline verification](https://github.com/nazeeh111/Skyharmonic/blob/main/docs/projection-check.md)

## What could perfect scheduling rescue?

Try every subset of up to three usable passes, holding the estimator and gate fixed.

The sealed civil traffic day near SFO supplies 32 consecutive 45-minute windows. Assign a virtual position and clock correction to each. Use simulated arrivals, speeds and ranges with errors from the published comparisons. This experiment has actual flight reports but no observed audio.

**Figure 11.** Eligible, usable, any accepted combination and accepted within 1 km, chronologically at six seconds of delay. The four answerable windows are G08, G20, G28 and G32. Only G08 and G32 have a close answer.

Figure 11. Consecutive 45-minute windows on 15 December 2026 UTC. Counts and plus signs show availability and possible answers. Gray indicates zero. Initial forecasts with a six-second feed delay.

Inspect signals in order of completion. Under this detector the gate for each signal is independent of previous measurements. A failed attempt costs a real selector one slot but leaves the estimator unchanged. For hindsight we can drop those attempts and enumerate all singles, pairs and triples from the usable signals. At each delay repeat after refitting the path with reports received by inspection end.

| Delay | Geometry | None | Tested | Accepted | Windows | 1 km | 250 m |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 s | forecast | 16 | 688 | 149 | 5 | 2 | 0 |
| 0 s | updated | 15 | 982 | 299 | 4 | 2 | 1 |
| 6 s | forecast | 17 | 526 | 78 | 4 | 2 | 0 |
| 6 s | updated | 16 | 752 | 197 | 2 | 1 | 0 |
| 30 s | forecast | 11 | 500 | 59 | 7 | 1 | 0 |
| 30 s | updated | 11 | 677 | 50 | 6 | 0 | 0 |

None counts windows with zero usable passes. Tested and Accepted count subsets. The final three columns count windows with an accepted subset, one within 1 km and one within 250 m respectively. A change in feed delay can also change forecasts and simulated readings.

> **Many combinations can belong to just one window**
>
> At six seconds, 66 of the 78 accepted subsets came from G32. Updating the paths increased accepted subsets to 197 but reduced the number of answerable windows from four to two. Every original opportunity for acceptance occurred at virtual site S4.

[Browse every window, its selected passes and the attainable counts](https://nazeeh111.github.io/Skyharmonic/explorer.html#choice)

## What the selectors actually achieved

A failed inspection consumes one slot. At six seconds of feed delay no rule capped at three inspections returned a single answer.

Choose only from received forecasts while the inspection remains possible. Quality becomes visible at the end of the two minutes. Keep each reservation fixed for the updated score. The earlier Next, Geometry and Uncertainty rules are described in the archive report. The unlimited rule inspects every eligible pass.

Reach estimates the probability of capturing an event. Distance rewards pairs of locations over 500 m apart that can both hear it. Separation also requires predicted shapes to disagree beyond 2%. Defer can wait for a stronger visible opportunity. These are design scores on forecasts, with no new observed pitch.

| Rule | Charged | Discard | Answers | Area | Updated | Wait | CPU |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Next | 86 | 75 | 0 | 211.7 | 69.8 | 17.9 | 4.68 |
| Geometry | 85 | 76 | 0 | 278.0 | 251.1 | 19.6 | 3.73 |
| Uncertainty | 85 | 77 | 0 | 279.6 | 257.2 | 18.7 | 4.13 |
| Reach | 86 | 74 | 0 | 285.5 | 237.3 | 19.5 | 6.31 |
| Distance | 86 | 74 | 0 | 285.5 | 237.3 | 19.4 | 6.07 |
| Separation | 86 | 74 | 0 | 285.5 | 237.3 | 19.5 | 5.89 |
| Defer | 85 | 73 | 0 | 205.8 | 70.4 | 19.3 | 6.02 |
| All | 341 | 292 | 1 | 275.1 | 88.3 | 45.0 | 17.69 |

First three counts are actual schedules across 32 windows with original paths. Areas in km² are retrospective means forced to eight rankings per rule at 90% empirical coverage. Updated uses the same reservations with revised geometry. Mean wait in minutes and process CPU in milliseconds cover all windows with the initial forecasts.

Even the primary pair had no common positive answer rate. Forcing ranks includes rejected results and can select different windows. Reach and Separation gave identical published inspection diagnostics and outcomes apart from CPU. Of 3,798 jointly reachable and separated draws on the selected flights, 3,638 already passed the shape test.

The unrestricted estimate missed by 8.42 km and its region excluded the site. With updates, two unrestricted answers missed by 1,036 and 1,212 m. Only the former region contained the site. The seven capped rules made seven false decisions in total on swapped measurements, including two from Defer. The two-hour and missing-association controls gave no answers.

Only two of the 32 windows had no eligible forecast. In another 15 windows the detector or estimator rejected every opportunity. Access to more flight reports cannot by itself ensure a reliable acoustic measurement.

[Every control, matched rates, area calculation and timing caveats](https://github.com/nazeeh111/Skyharmonic/blob/main/docs/choice-check.md)

## The same day at four virtual sites

Repeat every window at all four sites to separate time of day from position.

Keep traffic, clock, error draws, six-second delay and forecasts fixed within a window. Moving the listener can change the flight segment supplying the measurement. We locked all 128 predictions before scoring. All 32 original outcomes recurred.

| Condition | S1 | S2 | S3 | S4 | Mixed | None | All |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A usable pass | 14 | 6 | 7 | 26 | 25 | 3 | 4 |
| An accepted subset | 0 | 0 | 0 | 15 | 15 | 17 | 0 |
| Also within 1 km | 0 | 0 | 0 | 3 | 3 | 29 | 0 |
| Also within 250 m | 0 | 0 | 0 | 0 | 0 | 32 | 0 |

Windows per virtual site out of 32. The last three columns count windows with differing site outcomes, no qualifying sites and all four sites qualifying. Hindsight can consider every usable subset of at most three passes.

**Figure 12.** Fraction of balanced schedules by number of windows with an accepted subset, in order from zero through eight. 0.23%, 2.77%, 12.35%, 26.77%, 30.89%, 19.41%, 6.47%, 1.04%, 0.06%. The original allocation had four.

Figure 12. Each site gets eight windows. The original schedule, in amber, lies at the median. Only S4 qualified. Choosing its eight windows from 15 productive and 17 other windows yields the same distribution.

Start with one empty schedule. Assign each window in turn to every site still below capacity. Accumulate multiplicities by the four site totals and the number of successful windows. This counts all 99,561,092,450,391,000 balanced assignments. Their mean number of answerable windows is 3.75. In 40.81% no window can give an accepted answer within 1 km.

> **Without hindsight, all 11 answers missed**
>
> Next and Separation each answered three times. All passes answered five times. All eleven regions excluded the simulated position and each point missed by over 1 km. Some readings were reused.

[Trade two time windows and inspect the exact counts](https://nazeeh111.github.io/Skyharmonic/explorer.html#assignment)

## What if the clock had been different?

Test every clock error and every four-rival set, holding the 40 recordings fixed.

Use the same central 24 seconds and fixed receiver references as in the earlier spectral comparison. Perturb the supplied time by each whole second from –30 to +30. Each estimator can try all 61 corrections. Rank the paired flight against every selection of four other paths, aligned to their own event references. Count a joint hit only if the winning path is correct and the estimated start falls within two seconds.

When the paired path beats w others, exactly w choose 4 sets put it first. Use a frozen order for ties. For gains and losses, count rivals beaten by both rules before taking subsets. This gives 82,251 choices per clock and 200,692,440 contests. The number of recordings stays at 40.

| Ranking rule | Flight | Both | Joint hits | Known flight |
| --- | --- | --- | --- | --- |
| Time support | 21.70% | 1.78% | 3,578,205 | 7.17% |
| Pitch only | 67.95% | 53.36% | 107,086,345 | 65.98% |
| Spectrum | 68.65% | 50.51% | 101,365,193 | 63.36% |
| Spectrum direction | 69.29% | 55.51% | 111,413,629 | 68.03% |
| Combined peak | 69.32% | 54.65% | 109,680,920 | 65.78% |
| Combined interval | 68.08% | 54.06% | 108,490,379 | 66.43% |

Flight requires support on the paired path. Known flight supplies that path and evaluates only the clock. Uniform guessing gives 20% and 1.61% for flight and both before support checks. Counting unsupported guesses as failures gives 17.94% and 1.41%.

**Figure 13.** Across the 61 injected errors, pitch ranges from 50.50% to 64.31%. Spectrum direction ranges from 52.99% to 66.44%. The central errors are among the hardest.

Figure 13. Joint success versus the imposed timestamp error. Each point uses 40 clips and 3,290,040 rival sets. At the boundaries, fewer alternative placements can compete on one side of the target. Performance at a single offset can mislead.

[Vary the candidate count and shift, then inspect one recording](https://nazeeh111.github.io/Skyharmonic/explorer.html#benchmarks)

## A single sound reverses the comparison

Dropping a day and dropping a single recording can lead to opposite conclusions.

Combine the pitch score with the mean of the spectral and directional scores. The primary challenger sums the exponentiated combined score over supported seconds within two seconds of each proposed start. It gained 11,804,251 hits and lost 10,400,217 against pitch. The net gain of 0.70 percentage points disappears without the first recording day.

**Figure 14.** Spectrum direction gains 4,771,224 hits on Z01 but loses 4,778,994 on Z23. The largest changes dominate the mean.

Figure 14. The secondary direction score beats pitch on 12 recordings, ties on 16 and loses on 12. Z01 alone supplies more than the total gain of 4,327,284. Excluding Z01 puts direction 0.23 points behind. Z02 on the same day offsets some of this change.

| Day | Clips | Pitch | Direction | Interval | Drop, dir. | Drop, int. |
| --- | --- | --- | --- | --- | --- | --- |
| B1 | 3 | 24.52% | 49.98% | 45.77% | +0.27 | -0.97 |
| B2 | 2 | 73.01% | 72.09% | 70.12% | +2.32 | +0.89 |
| B3 | 3 | 83.34% | 94.05% | 83.25% | +1.46 | +0.76 |
| B4 | 3 | 49.18% | 47.22% | 46.57% | +2.49 | +0.97 |
| B5 | 11 | 60.63% | 60.12% | 58.67% | +3.17 | +1.71 |
| B6 | 18 | 47.23% | 46.74% | 47.22% | +4.32 | +1.28 |

Last two columns show the change from pitch, in percentage points, after omitting that day’s sounds. Rival paths stay fixed. Every day deletion favours direction, even though only B1 and B3 improved. Equal day weights give 61.70% for direction and 56.32% for pitch.

> **Even exact agreement can fail**
>
> Require pitch, direction and interval to select the same flight and second on a screened signal. They answered 56,046,653 times, with 38,571,152 joint hits. After removing the correct flight they still answered 36,857,337 times. Five unrelated paths drew 267,188,276 answers in 1,404,847,080 tests.

[All clips, clock errors, removed flights, swaps and wrong-time controls](https://github.com/nazeeh111/Skyharmonic/blob/main/docs/tournament-check.md)

## Between grid positions and seconds

Try a finer estimate for one supported region while keeping the original decision.

Take the first region’s displayed position and clock sample. Choose the lowest residual path and speed there for each pass. Keep the paths. Optimize the position, common clock and a separate effective sound speed for each pass. At every step subtract the mean corrected log frequency on each pass. The loss averages the two resulting mean squared residuals.

Use damped least squares with numerical derivatives and up to 24 updates. Allow one grid spacing per axis (312.5 m), two seconds and speeds of 333–347 m/s. The second estimator uses the phase derivative on isolated tonal peaks when the measurement screen passes. Check the new point against every original observation using both arrival implementations. Retain the grid point on failure.

### First locate the recorder, then reveal the key

Each of 24 new geometries has two 36-second passes eight minutes apart. Simulate the sound by bisecting the emission time. Offer one rival at the same height per pass. Repeat with varying source pitch, position and altitude errors and a timestamp bias on each pass. The local prediction seal precedes scoring. These are generated signals from a known family.

| Estimate | Answers | Med. m | P90 m | Med. s | P90 s | Joint |
| --- | --- | --- | --- | --- | --- | --- |
| Perturbed / grid | 20 | 66.88 | 147.85 | 0.390 | 0.791 | 20 |
| Perturbed / pitch | 20 | 31.97 | 90.09 | 0.177 | 0.438 | 20 |
| Perturbed / phase | 20 | 34.37 | 88.41 | 0.175 | 0.425 | 20 |
| Stable / grid | 22 | 60.23 | 161.28 | 0.291 | 0.791 | 21 |
| Stable / pitch | 22 | 5.74 | 13.61 | 0.032 | 0.092 | 22 |
| Stable / phase | 22 | 1.30 | 3.33 | 0.007 | 0.020 | 22 |

All estimates use the same answers within a condition. Distances are horizontal. Seconds give absolute clock errors. Joint counts results within both 250 m and two seconds. P90 is the observed 90th percentile by rank. Cells and clock intervals stay unchanged.

The perturbed phase estimate moved closer in 15 of 20 answers and farther away in five. It improved 14 of 20 positions over the pitch-only adjustment, yet its median error was larger. Three estimates touched a search boundary. Four pairs were declined. A smaller median did not rescue any additional joint misses in this group.

> **A finer point can still be a false match**
>
> Across the two conditions, ten of 48 swapped pairs returned an answer. Nine of these false matches also passed the phase adjustment. Removing the source or displacing a path by two hours yielded no combined answers.

[Inspect the starting probe and vary the speed or clock](https://nazeeh111.github.io/Skyharmonic/#refine)

## When the flight turns and climbs

The waveform follows a continuous curve. The estimator receives only sparse, imperfect reports.

Solve the acoustic arrival equation by Newton iteration along a horizontal arc with constant turn rate and nonzero vertical speed. Check regularly spaced samples by bisection. The two tones drift and oscillate. Reports arrive at 3–7 s intervals with timing, position and height errors. Each rival shares the generating path’s observation times and heights.

Use the existing grid and local estimates. As a separate experiment, join positions by a cubic Hermite curve with tangents estimated from neighbouring slopes. Sample it at intervals of at most half a second. Keep gaps open. An adjusted point must still pass on the original straight segments.

| Estimate | Answers | Med. m | P90 m | Med. s | P90 s | Joint |
| --- | --- | --- | --- | --- | --- | --- |
| Original grid | 16 | 103.78 | 476.46 | 0.390 | 2.774 | 13 |
| Local pitch | 16 | 78.01 | 363.27 | 0.340 | 2.122 | 14 |
| Local phase | 16 | 76.61 | 389.89 | 0.360 | 2.285 | 14 |
| Smoother path | 16 | 54.16 | 164.10 | 0.294 | 1.001 | 15 |

**Figure 15.** Absolute position error in metres before and after smoothing, by case.

| Case | Phase | Smooth |
| --- | ---: | ---: |
| 8201 | 30.61 | 45.95 |
| 8202 | — | — |
| 8203 | 97.00 | 58.18 |
| 8204 | 136.00 | 86.45 |
| 8205 | 73.89 | 93.49 |
| 8206 | 79.32 | 42.36 |
| 8207 | — | — |
| 8208 | 389.89 | 359.34 |
| 8209 | 30.27 | 16.80 |
| 8210 | — | — |
| 8211 | — | — |
| 8212 | 141.68 | 141.67 |
| 8213 | 37.70 | 26.64 |
| 8214 | 391.80 | 163.11 |
| 8215 | — | — |
| 8216 | 136.69 | 164.10 |
| 8217 | — | — |
| 8218 | — | — |
| 8219 | — | — |
| 8220 | 30.22 | 50.13 |
| 8221 | 27.71 | 22.57 |
| 8222 | 79.81 | 65.09 |
| 8223 | 15.65 | 16.92 |
| 8224 | 30.74 | 31.96 |

Figure 15. Each vertical pair compares two estimates on the same simulated pair of flyovers. Eight pairs had no shared estimate. The first case worsens with smoothing. The next two show a refusal and an improvement.

Phase improved 12 of 16 positions over the grid. Smoothing improved ten over phase, but in clock error it gained eight and lost eight. The latter fails the stated criterion, which also requires more wins than losses. The original estimate can be best, as in case 8222.

> **A clock fault that preserves motion**
>
> Swapping the second sound or removing its source produced no answers in these cases. Shifting just the second flight by four seconds left eight false answers. All eight also passed the smoothing check.

[Inspect the first example with the four-second fault](https://nazeeh111.github.io/Skyharmonic/#clock-fault)

## The wrong sound can also improve

Withhold the second waveform. Can a place and clock estimated from pass one predict the second?

Freeze a forecast from the first grid, the length of the second window and all available second-pass paths. Predict 17 changes over six seconds, spaced across each 36-second recording. Dividing the later frequency by the earlier one cancels a constant source tone. Use all three candidate sound speeds and 256 samples from the joint grid. Retain only curves with uninterrupted coverage.

Use a second design spread across the declared position and time window for the traffic baseline. Replace just its positions or just its clocks for two more comparisons. Freeze every ensemble before grading any pitch on that pass. A swap must keep the forecast identical. The original location estimator can decline a pass for which this forecast can still be tested.

### Mean loss in pitch-change percentage points

| Family | Sound | N | Traffic | Place | Clock | Both | Wins | Inside |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Stable | Original | 24 | 6.85 | 5.03 | 6.87 | 4.91 | 23 | 50.5% |
| Stable | Swapped | 24 | 6.87 | 5.12 | 6.90 | 5.04 | 22 | 50.2% |
| Perturbed | Original | 23 | 6.88 | 5.10 | 6.91 | 4.94 | 22 | 49.6% |
| Perturbed | Swapped | 23 | 6.84 | 5.14 | 6.87 | 5.01 | 21 | 49.1% |
| Turning | Original | 23 | 6.73 | 5.47 | 6.69 | 5.03 | 21 | 42.5% |
| Turning | Swapped | 23 | 6.99 | 5.80 | 6.94 | 5.51 | 21 | 47.8% |

N counts graded forecasts out of 24. Wins compares Both against Traffic, holding the sound fixed. Inside is the fraction of measured changes within the central 80% band of the joint forecast. Stable and perturbed share geometry. Intervals within a pass overlap.

For a change y, average its absolute difference from each prediction. Subtract half the average absolute difference between ordered pairs of predictions. This is the loss form of the continuous ranked probability score. Lower is better. Use the same measured times for every method. Average over time, then across cases.

> **A good forecast need not identify its own sound**
>
> The turning cohort gained on 21 of 23 original sounds and 21 of 23 unrelated sounds. Only 166 of 391 changes fell in its central 80% band. This band concerns pitch change. It cannot establish location coverage.

A separate check pairs the two grids only at identical spatial probes, allowing independent clocks. With a four-second fault, 15 of 16 comparable sets included the planted offset. Only five modes hit it and three pointed the wrong way. Zero was outside the 90% set in only two of eight false answers.

[Inspect all measurements and clock comparisons](https://github.com/nazeeh111/Skyharmonic/blob/main/docs/unheard-check.md)

## Which forecast belongs to which sound?

A two-way exchange cancels any fixed advantage for an easy sound or an easy forecast.

Given two forecasts and two sounds, add the two correct scores. Subtract the sum after exchanging the sounds. Each total contains both forecasts and both sounds once. Any additive contribution from a row or column of the score matrix cancels. A positive margin selects the original pairing. Ties get half credit.

The first rule uses the loss reduction over traffic for each interval separately. The second keeps all changes from a single path, position, speed and clock together. For each curve, exponentiate minus twice its mean squared log-ratio error divided by 0.022 squared. Take the logarithm after averaging over complete curves. Compare that log support with traffic alone. The scale is a model convention.

**Figure 16.** Original and swapped assignments above and below the diagonal use the same pairs. The table gives counts. The published score matrix permits exact reconstruction.

Figure 16. A new set of turning flights. The earlier 24 cases motivated the comparison. The second group used new generator seeds and a fixed rule. Every forecast within a group was locked before grading second-pass measurements.

| Group | Used | Interval | Curve | Disjoint, I | Disjoint, C |
| --- | --- | --- | --- | --- | --- |
| Earlier | 23 | 202 / 253 | 220 / 253 | 9 / 11 | 9 / 11 |
| New | 18 | 112 / 153 | 135 / 153 | 5 / 6 | 5 / 6 |

Correct assignments / total. Used counts scorable cases out of 24. The last columns pair adjacent cases in the original roster without reuse. All other pairs overlap, so the number of pairs cannot stand in for sample size.

> **Discriminating a pair is easier than finding the source**
>
> The new comparison passed the requirement of a positive change overall and after excluding any one case. Whole-curve gain placed the correct sound strictly first for 2 of 18 forecasts when every usable sound competed. This experiment supplies no field accuracy estimate.

Without subtracting traffic-only support, the secondary curve score chose 148 of 153 new pairs correctly, including 6 of 6 disjoint pairs. The gain comparison above was the planned test.

[Choose two cases and inspect the exchange](https://nazeeh111.github.io/Skyharmonic/explorer.html#exchange)

## Every pair can win and the set can lose

A simultaneous assignment must give each sound to a different forecast. A local exchange cannot detect a longer cycle of errors.

Consider three rows of scores, one per forecast. Larger is better. Giving each forecast its own sound scores zero. Exchanging any two sounds scores minus one. Yet moving every sound around the cycle scores six. The original assignment wins every two-way test and loses every link in the best complete assignment.

| Forecast | A | B | C |
| --- | ---: | ---: | ---: |
| A | 0 | 2 | -3 |
| B | -3 | 0 | 2 |
| C | 2 | -3 | 0 |

Figure 17. The three-forecast example is separate from the simulation on the right. With whole-curve gain one link is vertical and correct. All four thick, sloped links survive every permitted deletion. All four are wrong.

### Forbid a link, then remove two other items

Number the sounds by their assigned forecast. An edge from i to j costs the score lost when i takes the sound assigned to j. An optimal solution has no negative cycle. The cheapest cycle through i measures the cost of excluding its link. Deleting forecast r and the sound assigned to s instead requires a shortest path from s to r. An originally required link can change if a shortest path runs through it.

| Score | Hits / 23 | Stable | Wrong | Hits / 18 | Stable | Wrong |
| --- | --- | --- | --- | --- | --- | --- |
| Interval gain | 4 | 5 | 5 | 4 | 3 | 0 |
| Curve gain | 10 | 6 | 4 | 1 | 4 | 4 |
| Direct interval | 2 | 6 | 5 | 7 | 5 | 2 |
| Direct curve | 12 | 3 | 0 | 7 | 2 | 1 |

The first three counts use the earlier group. The last three use the newer group. Wrong counts errors among stable links. A random complete permutation has one correct link in expectation. A second solver checked 58,838 assignments including exclusions.

[Force a different assignment and follow the changes](https://nazeeh111.github.io/Skyharmonic/explorer.html#lineup)

## What happens when the right flight disappears?

A deterministic answer can be essential to an optimization problem and still identify the wrong signal.

Rotate 61 clock shifts across 40 published recordings at fixed references. Independently permute paths and sounds. Use each path at most once. The first row per score assigns as many sounds as possible. The second requests 20 links.

### Compare independent ranking on exactly the same rows

| Score | Links | Flight | Joint | Independent | Required |
| --- | --- | --- | --- | --- | --- |
| Time support | 2,196 | 55 | 4 | 6 | 51 |
| Time support | 1,220 | 30 | 2 | 1 | 0 |
| Pitch | 2,196 | 756 | 623 | 796 | 2,196 |
| Pitch | 1,220 | 535 | 535 | 555 | 1,220 |
| Spectrum direction | 2,196 | 824 | 698 | 771 | 2,196 |
| Spectrum direction | 1,220 | 549 | 540 | 555 | 1,220 |

Totals reuse the same 40 signals across 61 rounds. Flight means the correct path. Joint also requires time within two seconds. Independent gives joint hits by ranking each chosen row separately. Required counts links in every optimum after rounding scores to millionths.

For each of 2,440 deletions per method, remove one candidate and solve again with the same limited answer count. Test whether the affected sound gets a false link, and whether the link is required in every optimum. For each original link also inspect the 39 deletions preserving it.

| Score | False links | Required false | Stable | Wrong stable |
| --- | --- | --- | --- | --- |
| Time support | 1,217 | 0 | 0 | 0 |
| Pitch | 982 | 982 | 849 | 454 |
| Spectrum direction | 1,187 | 1,187 | 885 | 393 |

False links count assignments of the sound whose own path was removed. Stable counts original links required before and after deleting any other path. Affected sounds and original links have different denominators.

> **Do not use stability as a substitute for verification**
>
> Of 885 stable spectrum-direction links, 393 had the wrong flight. With its true flight absent, the affected recording received a required wrong link in 1,187 tests. Selecting 20 of 40 recordings randomly would include the affected one 1,220 times in expectation.

Both acoustic rules gave zero joint hits with reversed motion or paths two hours late. A second run checked 169,275 link exclusions on these familiar recordings.

[Design, controls and every aggregate outcome](https://github.com/nazeeh111/Skyharmonic/blob/main/docs/roster-check.md)

## Nine disk shapes suffice on the sample grid

A proposed centre can lie between the samples it covers.

For each proposed answer, count the original grid weight within 250 m and two seconds of that same answer. Divide by the total weight. Then repeat after leaving out each pass. Choose one centre to maximize the lowest of these fractions, including the complete comparison. Declined fits stay declined.

Figure 18. Three of the nine maximal footprints. The square lattice has 192 positions on a side, spaced 104.17 m apart. The radius is exactly 12/5 lattice units. An off-centre disk can include samples a centred one misses.

For two or more sites, slide a covering disk until two reach its boundary. The 68 oriented separations give 41 patterns up to translation. Exact integer tests remove those included in larger copies. A centred disk and eight signed permutations of the offset (9/25, 7/25) suffice, along with 57 five-second windows.

### Twenty-four new simulated triples

| Cases | Answered | Declined | Grid hits | Full hits | Omission hits |
| --- | --- | --- | --- | --- | --- |
| One pass | 20 | 4 | 1 | 2 | — |
| Two passes | 10 | 14 | 7 | 8 | 9 |
| Three passes | 7 | 17 | 5 | 7 | 7 |

Hits require both 250 m and two seconds. Full maximizes the original weight. Omission maximizes the weakest share across all fits. The match decision is unchanged. A third generated flight was translated to the same stationary recorder and clock.

> **A third pass can help and can cost an answer**
>
> The weakest share rose in all seven common answers. Only four of 24 retained half the weight after every omission. One false three-pass match from a swap still covered at least 90% of the full weight.

[Test an answer in the browser](https://nazeeh111.github.io/Skyharmonic/#reach)

[Derivation, exact geometric checks and 216 comparisons](https://github.com/nazeeh111/Skyharmonic/blob/main/docs/reach-check.md)

## The clocks can agree and still be wrong

An error shared by every flight is invisible to a comparison between flights.

Translate the true start of a recording and all true flight times by the same amount. Every relative time in the propagation equation stays fixed. Under an opposite shift in the reported time reference, the input tables, recorded waveform and nominal start remain identical. This symmetry holds for curved trajectories and any number of passes.

Figure 19. Each tick in a horizontal band marks one possible true start. The band extends two seconds to either side. The extreme bands are disjoint. This thought experiment supplies no estimate of a real provider clock error.

### Which answer withstands a shared bias?

Keep the weights and move the reference over every bias between minus b and plus b seconds. For a given start, compute the lowest share inside its two-second tolerance. Then choose the start that makes this minimum largest. Do this once within the selected disk and again without any spatial restriction. The second calculation bounds the result at every possible location.

An integer start covers five integer clock samples. Between consecutive integers the sample window covers only four. A positive bias interval has its minimum in an open cell. It intersects at least the rounded-up value of 2b consecutive cells. Testing each such block at its midpoint suffices. At a boundary, moving an external block inward cannot lower the optimum because the external samples have zero weight.

> **A ceiling that more flights cannot remove**
>
> When b exceeds two seconds the worst share cannot exceed half the model weight. Otherwise two disjoint timing windows would together contain more than the available total. When b exceeds four seconds, three disjoint windows reduce the ceiling to one third.

A delayed message with a valid timestamp poses a different problem. Delays change which samples are available to a live decision. A common time error changes what every timestamp means.

[Move the shared reference and inspect the bound](https://nazeeh111.github.io/Skyharmonic/#clock-bias)

## A new set of recordings and clock labels

Forty-eight synthetic sessions provide a paired comparison under a fixed change to the recording channel.

Use another 48 generated triples. Add two echoes, a filter, mild saturation and twelve-bit quantization to a copy. Compare two and three passes in each channel. Freeze all 192 decisions before grading any of their centres. Both channels share their flight paths and true place. The channel change models no particular device.

| Condition | Answers | Declines | Grid | Full | Omit | Kept | Kept hits |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Original, two | 21 | 27 | 19 | 19 | 18 | 0 | 0 |
| Original, three | 12 | 36 | 12 | 11 | 12 | 11 | 11 |
| Altered, two | 19 | 29 | 18 | 18 | 16 | 0 | 0 |
| Altered, three | 12 | 36 | 12 | 12 | 11 | 10 | 10 |

Grid, Full and Omit count joint hits within 250 m and two seconds at the nominal clock. Kept requires at least half the weight under every one-pass omission and the full fit. A failed check does not qualify. Kept hits uses the omission centre.

> **What the half-weight test retained**
>
> On the altered three-pass sessions it kept 10 of 48 attempts. 10 were joint hits. The grid already hit on all 12 answers. The omission centre hit 11, so the comparison gives no reason to replace the grid. All 36 declines remain in the denominator.

### Three possible clocks for the same inputs

| Condition | Earlier | Nominal | Later | Both extremes |
| --- | --- | --- | --- | --- |
| Original, two | 1 | 19 | 0 | 0 |
| Original, three | 0 | 11 | 1 | 0 |
| Altered, two | 1 | 18 | 0 | 0 |
| Altered, three | 0 | 12 | 1 | 0 |

Hits for the full centre. True clocks differ from the original by minus three, zero or plus three seconds. No answer can hit both extremes. Repeated measurements on a session do not increase the number of independent trials.

Both three-pass channels answered in 11 cases. On those common cases the original full centre hit 10 times. The altered version hit 11 times. Different selection rates can hide that distinction.

The clock experiment conditions on fixed grid weights. The calculations cannot show whether any physical clock is wrong, identify an actual device or validate location accuracy in the field.

[All scheduled outcomes, channel changes and error bounds](https://github.com/nazeeh111/Skyharmonic/blob/main/docs/reference-check.md)

## How accurate must the clock be?

Choose one location and one start before learning which pass is unreliable or how far the clock is off.

At each candidate answer, count the weight within 250 m and two seconds. Shift every time by the same amount, then repeat for every possible single omission. Each comparison has its own denominator. Find the answer with the best minimum over the original fit, the deletions and every allowed shift.

| Shared error | All three | Allow one missing |
| --- | --- | --- |
| Exact | 100% | 67.15% |
| ±0.5 s | 100% | 67.15% |
| ±1 s | 100% | 67.15% |
| ±1.5 s | 89.20% | 61.88% |
| ±2 s | 89.03% | 56.58% |
| ±2.5 s | 10.97% | 5.61% |
| ±3 s | 10.80% | 5.27% |
| ±3.5 s | 0% | 0% |
| ±4 s | 0% | 0% |
| ±4.5 s | 0% | 0% |
| ±5 s | 0% | 0% |
| ±5.5 s | 0% | 0% |
| ±6 s | 0% | 0% |

Figure 20. Three simulated flyovers. Dots give the value at the boundary itself. With one missing pass the best share drops from 56.58% at ±2 s to 5.61% just beyond it. These jumps reflect the sampled one-second grid. They do not measure physical clock stability.

### Every shift in the interval matters

For an error bound d above zero, the effective time centre moves through an interval of length 2d. Between consecutive integers j and j + 1 the same four seconds qualify, from j − 1 through j + 2. At an integer the included set contains both adjacent sets. Thus a minimum occurs in an open interval. Checking only the two extreme errors could miss a gap in the middle.

Round 2d up to a whole number L. Any allowed interval crosses at least L such cells. Conversely the midpoint of a run of L cells realizes that run. Keep only midpoints in the original ±30 s domain. For each disk take the weakest grid share in each cell, then find the length-L run with the highest minimum. The same nine disk shapes suffice because including more samples cannot reduce any share.

### Checking the answer

An increasing stack tracks spans above each level, covering all twelve positive bounds in one scan. The zero-error case keeps five consecutive seconds. The app directly checks each winning answer against the dense grids. A second calculation using integer sums and all 41 disk patterns reproduced 52 teaching values to one part in a billion.

[Try the clock check](https://nazeeh111.github.io/Skyharmonic/#clock-test)

[Derivation, edge cases and independent calculations](https://github.com/nazeeh111/Skyharmonic/blob/main/docs/tolerance-math.md)

## Two errors in 64 new simulations

The generated signals include two reflections, varying gain, interference, dropouts and quantization.

The controls omit a flight, swap a waveform or shift the second flight clock by four seconds. We froze all 320 decisions locally before grading. No field data entered this experiment.

| Condition | Fits | Declines | Tested | Exact | ±1.5 s | ±2 s |
| --- | --- | --- | --- | --- | --- | --- |
| Two passes | 31 | 33 | 31 | 0 | 0 | 0 |
| Three passes | 15 | 49 | 15 | 10 | 6 | 4 |
| Flight absent | 1 | 63 | 1 | 0 | 0 | 0 |
| Swapped sound | 0 | 64 | 0 | 0 | 0 | 0 |
| Wrong time | 1 | 63 | 1 | 1 | 0 | 0 |

Each row starts with 64 cases. Tested requires all deletion fits. The last columns count cases retaining half the weight under both errors. A returned control match is false.

### Compare answers at the same response rate

The same 15 three-pass fits had positive minima at ±1.5 s. Full and Omission choose centres at the nominal clock. Both errors accounts for timing and deletions together.

| Answer | Median retained | Nominal hits | Hits across ±1.5 s |
| --- | --- | --- | --- |
| Grid point | 28.93% | 15 | 11 |
| Full centre | 28.93% | 15 | 12 |
| Omission centre | 22.56% | 13 | 8 |
| Both errors | 43.34% | 14 | 6 |

Each fraction is the weakest modeled share. Nominal hits need errors within 250 m and two seconds. Hits across all shifts require nominal time error within half a second.

> **Model concentration and actual hits**
>
> Optimizing both errors raised the weakest share in all 15 cases. Against the simulated key it gained 1 whole-interval hit and lost 6 relative to the grid. We retain the original answer.

Among the 6 three-pass cases retaining half the weight at ±1.5 s, the joint centre hit 6 times at nominal timing and 3 across the interval. Conditioning on that subset changes the answer rate. These counts cannot establish calibration in the field.

[All decisions, missing data, negative controls and error magnitudes](https://github.com/nazeeh111/Skyharmonic/blob/main/docs/tolerance-check.md)

## Can a different tie-break recover the hits?

After seeing the six lost hits, we checked every start time that could attain the same score. This follow-up reuses the original fits.

At ±1.5 s, the allowed error interval spans three seconds. At a half-integer start it visits three open cells. Between two half integers it visits four. Moving to either neighbouring half integer never reduces the retained weight at the same place. At least one of those neighbours lies inside any one-second target interval containing the proposed start.

| Passes | Fits | Spatial hits | Time hits | Any best hit | Losses | Forced |
| --- | --- | --- | --- | --- | --- | --- |
| Two | 31 | 25 | 11 | 11 | 13 | 13 |
| Three | 15 | 14 | 6 | 7 | 6 | 5 |

Spatial and time hits describe the chosen maximum. Any best hit permits a different tie choice for each case after seeing the key. Forced counts lost grid hits that no tie can restore.

### Where the six original hits went

| Simulation | Best share | Grid error | Best error | All best times |
| --- | --- | --- | --- | --- |
| 31213 | 78.64% | 0.204 s | 0.704 s | Time excluded |
| 31214 | 29.34% | 0.155 s | 0.655 s | A tied hit |
| 31228 | 70.04% | 0.141 s | 0.641 s | Time excluded |
| 31231 | 35.16% | 0.269 s | 0.769 s | Time excluded |
| 31239 | 74.34% | 0.139 s | 0.639 s | Time excluded |
| 31264 | 24.54% | 0.089 s | 0.589 s | Time excluded |

Nominal time errors round up to a millisecond. Only half a second remains for nominal error when two seconds must cover the full ±1.5 s range. All six selected centres were within 250 m.

For every possible half-integer start we summed integer weights over the nine disk patterns. A time exclusion allows any place. For every remaining case a concrete maximizing disk also met the spatial target. We retained every denominator. A positive disk cannot include points more than two radii from every full-fit sample, which keeps the certificate small.

> **One rescue is the most that hindsight allows**
>
> Case 31214 has an equally scoring solution within 72.33 m and 0.346 s. Even perfect selection among ties could therefore give only 7 hits, compared with 11 for the original point. This limit applies to this objective and these simulated cases.

[Choose an answer before revealing the simulated errors](https://nazeeh111.github.io/Skyharmonic/#clock-cases)

[Integer certificate, all fitted cases and verification commands](https://github.com/nazeeh111/Skyharmonic/blob/main/docs/time-options-check.md)

## How fast can a local search be?

Measure the same ordered results in a 935.6 MB day of civil flight reports.

Use the 15 December 2026 UTC archive. The previous search tested every one of 105,551 flight segments. A prefix index now narrows the candidates before the same checks and ordering. Build the index in memory after the user searches. Opening a region alone does not require it.

We compared 160 lookups and a reverse pass over the same inputs. Alternate which method runs first. Use prefixes drawn from callsigns, addresses, registrations and aircraft types, with 132 distinct queries. Check every returned identifier in order, up to the limit of 40 results. The two methods agreed throughout.

| Run | Measure | Scan, s | Setup, s | Index, s | P90, ms | Ratio |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Elapsed | 68.16 | 0.98 | 3.20 | 14.80 | 16.34× |
| 1 | Process CPU | 3.67 | 0.13 | 0.20 | 1.74 | 11.08× |
| 2 | Elapsed | 80.99 | 3.35 | 4.04 | 9.92 | 10.96× |
| 2 | Process CPU | 3.62 | 0.17 | 0.19 | 1.83 | 10.01× |

Scan and Index give totals for 320 lookups. P90 is the 90th percentile per indexed query. Ratio divides the scan total by the indexed total plus the initial setup. The ratios exclude opening the archive. Index arrays required 5,722,832 bytes.

### Playback is a different cost

The directory used three reads totalling 4,411,807 bytes. Opening took 9.36 and 14.98 seconds. Four regional requests included one sampled window and one crossing the date line. The slowest initial request took 18.29 seconds. Every immediate repeat returned the same data with zero additional file reads. Each selected position agreed with its full track. Interpolation also withheld all six tested gaps.

### What the ratio cannot predict

We used Node 24.14.0 on a 10-core Apple M4 with 32 GiB of memory. The one-minute load average exceeded 340 at each start and end. Wall time here includes substantial scheduling delays. Two runs on one machine do not predict an individual user’s experience. Short sessions may spend most of their time building the index.

Fitting sound is a separate workload. A first 42-second synthetic pass took median process times of 1.34 and 1.42 seconds to rank after extracting pitch. Wall times were 44.13 and 45.90 seconds. The teaching example can use previously checked weights. Recalculate runs the search again.

[Per-operation timing, reader checks and the local benchmark commands](https://github.com/nazeeh111/Skyharmonic/blob/main/docs/runtime-check.md)

## What can one recording establish?

A compatible explanation may still have little weight, and a likely one can still be wrong.

### What the mathematics changes

A flight passing east and another passing north can preserve a change in both clock and position. In the ideal assigned-path model the velocity circle gives an explicit test for this possibility. It also suggests what would break the tie. The largest pitch gap is a poor design criterion when the emitted frequency is unknown. A change in shape can be more informative.

Once pitch variation is allowed, grid spacing itself can hide alternatives. The interval calculation bounds a conditional set of explanations. The probability map gives weights under a different error model. Neither calculation tests whether two sounds actually share a receiver. Swapped audio can reduce both the fitted area and the worst-case spread.

### What the recordings establish

Ordered pitch and motion of the wider spectrum contain information about the supplied flights in a five-way comparison. A forced ranking can be useful even when the model has no basis to volunteer a location. The apparent advantage of the direction score is fragile across days. These clips were selected for study. The distribution of missing flights in continuous recordings is unknown.

### What would change the decision

Preserve the original estimator for prospective comparison. Evaluate changes to signal detection, time support and aircraft geometry separately from the choice of pass. Require gains at the same positive rate of accepted answers and the same empirical coverage. Include failures by site and day. Reject any claim based on polishing only the successful examples.

> **The field study is still open**
>
> No development or blind session has been run here. The plan calls for 12 development sessions followed by 20 preregistered blind trials, at least four sites and three days, including two unseen sites. Twelve accepted answers, an accepted median of 250 m or less and a 90th percentile of 1 km or less are aspirations.

Use consented stationary sites only. Remove location cues, lock the answer before the truth is released and retain every window, including those with no eligible pass. The exploratory app cannot provide independent consent or custody verification.

[Enrollment, commitments, failure accounting and release of truth](https://github.com/nazeeh111/Skyharmonic/blob/main/docs/protocol/field.md)

## Inputs, methods and reproducibility

The following sources complement the references in the archive report. Links lead to the original papers, public data or executable checks.

### Research inputs

[Pathak, Rakestraw and Singh  /  Doppler analysis of aircraft passages](https://arxiv.org/abs/2611.12033)

The 40 paired reference cases, the physical model and the two published fit methods.

[Pathak  /  Aircraft analysis data, version 2](https://zenodo.org/records/24075029)

Timing references, summary data and published figures. The second-edition waveform ZIP was unavailable for direct PCM identity checking.

[Pathak  /  First-edition research archive](https://zenodo.org/records/23424278)

The four verified source bundles provided the 40 raw recordings and trajectories. They are not redistributed in this release.

[AircraftWitness  /  Flight-based evidence and its failure controls](https://arxiv.org/abs/2611.08791)

We rescored the released outcomes and checked reference digests. No search for a third-party recording site was performed.

### Mathematical and measurement context

[Alejos and Muñoz  /  Doppler phase analysis](https://arxiv.org/abs/2308.08566)

[Martín and colleagues  /  Acoustic Doppler tracking and spectral stretch](https://doi.org/10.1016/j.ast.2012.11.011)

[Auger and Flandrin  /  Time-frequency reassignment](https://www.acousticslab.org/learnmoresra/files/augerflandrin1995ieee43.pdf)

[Nielsen and Sun  /  Geometry of positive rays](https://proceedings.mlr.press/v221/nielsen23a.html)

[Bertsekas and Rhodes  /  State estimation under bounded uncertainty](https://web.mit.edu/dimitrib/www/RecursiveStateEstimation.pdf)

[Welzl  /  Smallest enclosing disks](https://www.ibr.cs.tu-bs.de/courses/ws2122/ag/otherstuff/smallest-disk-welzl.pdf)

### What can be checked offline

The scorer recounts the public outcomes and exact schedule counts without access to a site, a recording or a network. The reproduction package includes the synthetic generators, numerical tests and manuscript source. Repeating the signal comparisons requires the separately obtained, verified research inputs.

[Reproduction and edition notes](https://github.com/nazeeh111/Skyharmonic/blob/main/docs/reproduction.md)

[Algebraic checks and their limits](https://github.com/nazeeh111/Skyharmonic/tree/main/proof)

[Data terms, attribution, coverage and latency](https://github.com/nazeeh111/Skyharmonic/blob/main/docs/data.md)

The next section preserves the earlier archive analysis with its original numbering. The new comparisons reuse its cohorts. Do not add the study sizes together.

# What does an aircraft sound add to a traffic record?

Skyharmonic  ·  Civil flight playback and an offline test of Doppler evidence

### Abstract

A passing aircraft can leave both a timed position report and a change in pitch. We asked when that sound distinguishes candidate tracks after accounting for the information in the clock. We rescored two published archives, tested forward predictions at supplied references, and replayed time-limited decisions with virtual listeners. These experiments answer different questions.

With ±30 s of clock error the original clip windows distinguished all 40 passages. After aligning five candidates at their midpoints, a direct spectral comparison of the middle 24 s ranked the correct flight first in 59.9% of assignments. Peak energy timing gave 20.4% and chance was 20%. A separate fit using the publisher’s selected tones reached 77.7%.

> **Ranking and rejection differ**
>
> The automatic rule with abstention answered for only two recordings, both from one day. It was correct on 56.3% of its answers. In a separate comparison of measured curves and 40 original tracks, the initial rule gave 15 correct first choices and still answered 38 times after the correct track was removed.

### Three distinct questions

| Question | Evidence | What can be evaluated |
| --- | --- | --- |
| Was sound informative? | 40 recorded flyovers | Association under controlled timing |
| Did a method decline? | 15,276 released benchmark rows | Answers, misses and corrupted inputs |
| Which pass to inspect? | Virtual listeners and delayed reports | Wait, area, compute and abstention |

In the 20 constructed checks the uncertainty rule answered 14 times, with median error 360 m and P90 1,034 m among answers. The outcomes depend on the constructed geometry and event model. On independent traffic with simulated sound it answered 0 of 32 windows.

Field status · Zero enrolled development sessions and zero blind field trials have been scored. There is no claim of field accuracy, external preregistration, or reliability on unknown recordings.

[Interactive explorer and trial browser](https://nazeeh111.github.io/Skyharmonic/)

[Source, protocols, outcome tables and reproduction instructions](https://github.com/nazeeh111/Skyharmonic)

## What each archive contributes

We report each collection separately. Several denominators overlap.

### Two study designs

AircraftWitness [1, 2] evaluates localization against controls in a 20 km square. Its fresh cohort uses 300 s of clock slack. We validated published result rows and counted answers and errors, with no attempt to recover the location of any recording. The release distinguishes targeted clips, random recordings and fitted legacy cases.

Pathak [3, 4] supplies measurements for 40 selected flyovers in the Livermore region. We used the declared 20 × 20 km frame containing the two author-supplied references. The archive window runs from 9 May 2026 at 00:00 UTC to 18 May at 00:00 UTC, exclusive. The clips span six dates. We held the references fixed throughout.

| Input | Count | Operation | Boundary |
| --- | --- | --- | --- |
| Release score rows | 15,276 | Independent recount | No media processing |
| Pathak table | 40 | Paired error, signature tests | Reported estimates |
| Published vector panels | 40 | Refit and 40-way test | Reconstructed profiles |
| Frequency plus KML | 12 | Clock and propagation fit | Given references |
| Paired waveforms | 40 | Direct spectral comparison | Given references |
| Anonymous waveforms | 12 | Tone detection, null tests | No joining to tracks |
| Selected time bins | 25 | Playback at published times | Constructed geometry |
| Development + check | 12 + 20 | Selection and scoring | Virtual listeners |
| Independent traffic | 32 | Consecutive 45 min windows | Simulated acoustics |
| Field sessions | 0 | Future custody protocol | No measurements |

### Acquisition and scope

We verified the version 2 table by digest and checked all 40 slant distances against the benchmark. A credited subset [5] supplied 12 track pairs and one WAV for the first check. The anonymous detector exercise [6] overlaps that set. The full study uses all 40 passages from the original ZIPs [11].

> **Which versions were tested?**
>
> The full experiment uses version 1 recordings and tracks with the publisher’s version 2 reference table and first-sample times. We checked every original frequency marker against version 2. The second raw ZIP was unavailable, so exact PCM identity across editions remains open.

All audio calculations took place offline. The release excludes waveforms, recorded spectrograms, aircraft tracks, recorder coordinates, absolute clip times and identifying metadata.

## What survives the controls?

We recomputed raw counts in 876 fresh and 14,400 end-to-end rows. Each cell gives hits within 1 km divided by answers unless stated otherwise.

### Fresh set · 73 clips at 24 places, per condition

| Method | Recorded | Wrong time | Swap | Hit places | Place rate, 95% |
| --- | --- | --- | --- | --- | --- |
| Reference | 3 / 30 | 1 / 32 | 0 / 31 | 2 / 24 | 2%–26% |
| DopplerPrint | 4 / 16 | 0 / 10 | 0 / 7 | 4 / 24 | 7%–36% |
| Unheard | 1 / 15 | 0 / 16 | 0 / 11 | 1 / 24 | 1%–20% |
| Consensus | 2 / 4 | 0 / 1 | 0 / 1 | 2 / 24 | 2%–26% |

DopplerPrint hit four places. Reference hit two places and one under wrong time. Wilson intervals describe the fraction of places with a hit. Many clips produced no answer.

### End-to-end set · 1,600 packets per method and condition

| Method | Recorded | Wrong time | Swap | Missing P / W / A |
| --- | --- | --- | --- | --- |
| DopplerPrint | 0 / 7 | 0 / 0 | 0 / 0 | 292 / 603 / 1001 |
| Reference | 2 / 13 | 0 / 4 | 1 / 3 | 291 / 603 / 1001 |
| Unheard | 1 / 20 | 1 / 7 | 0 / 1 | 293 / 603 / 1001 |

P is original, W wrong time, A swapped audio. Only 997 P/W and 599 P/A pairs per method have both runs available. Missing executions are distinct from a negative detection. Statuses are in results/witness.json.

### Legacy comparison · 40 selected cases, 2 s protocol

| Published method | Answers | Hits at 1 km | Median, m | P90, m | Runtime, s |
| --- | --- | --- | --- | --- | --- |
| Dopplergeist | 34 | 4 | 6,706 | 16,053 | 272.61 |
| DopplerPrint / package | 38 | 19 | 1,355 | 12,995 | 6.11 |
| DopplerPrint / source | 39 | 20 | 901 | 11,250 | 8.48 |
| Planes | 35 | 23 | 290 | 12,156 | 9.00 |

Runtime is the reported median on different machines. A separate 360-case table gives the center one hit, DopplerPrint 29, Reference 21 and Unheard 12. We keep cohorts separate.

> **Chance benchmark**
>
> In 400 km² a uniform independent point has at most pi/400, or 0.785%, probability of lying within 1 km of a fixed point. Summing the chance of at least one hit over the observed clip counts gives at most 0.57 hit places in 24 if every clip gets a guess. Repeated geography and selective answering limit this analogy.

## What happens when time cannot decide?

The released measurements let us remove the clock advantage without locating any recorder.

### Error against the reported flight parameters

| Measure | Pairs | End, % | Curve, % | Missing E / C | Gain, pp | Flip p |
| --- | --- | --- | --- | --- | --- | --- |
| Speed | 40 | 17.89 | 5.93 | 0 / 0 | 8.95 | 0.0156 |
| Slant range | 40 | 30.19 | 17.19 | 0 / 0 | 7.82 | 0.0469 |
| Derived height | 26 | 33.13 | 17.82 | 13 / 7 | 10.97 | 0.0312 |

Paired median absolute percentage errors use only common observations. E denotes Method I, the endpoint method. C denotes Method II, the whole-curve fit. Gain averages the within-day mean differences over six days. The one-sided sign-flip diagnostic enumerates 64 signs per measure. Small day counts and multiple tests limit inference.

Reported heights depend on the known cross-track offset. We excluded them from the acoustic signature. For candidate j we compared the log speed ratio and log slant-distance ratio, scaled by 0.20 and 0.35, with smallest squared distance winning. The source estimates may reflect upstream tuning.

### One true passage, four distractors

| Condition | Rate |
| --- | --- |
| Time alone | 19.2% |
| Endpoint | 51.0% |
| Full curve | 75.0% |
| Full curve, swapped | 24.6% |

Figure 1. Correct first choices, with dashed line at uniform chance (20%). The same tie ordering is used for each rule. Swaps rotate the acoustic measurements by one case in UTC order.

With the original clip starts, one seeded uniform shift in ±30 s per clip left no competing windows. All 40 time-only choices were correct. For the stress test we drew 512 partitions of the 40 records into groups of five, assigning one time to each group. These assignments reuse the same records and are statistically dependent.

Across partitions, the central 90% of full-curve hit fractions ranged from 67.5% to 82.5%. Without time, among all 40 choices, the full curve picked 14 correctly, the endpoint signature four and the random order one. The time-only result on the separated windows says little about a complete local traffic stream.

All-pairs scores and simulation seed are in results/pathak.json. The partition ranges describe sensitivity to grouping, not uncertainty over future recordings.

## How much is left after event timing?

In a second comparison every informed rule knows the same sound arrival time. Only the spectral features vary.

We realigned all 40 clips at their midpoints. For each of 512 new partitions into sets of five we jittered the observed arrival uniformly within ±30 s, then repeated with an exact clock. The true profile was included in every contest. Repeated rankings of the same passages measure sensitivity to the comparison set.

### Which track came first?

| Information | ±30 s | Exact UTC | Rescues | Harms | Mean rank |
| --- | --- | --- | --- | --- | --- |
| Common midpoint | 20.3% | 20.3% | 1,449 | 2,717 | 2.99 |
| Fitted arrival alone | 26.5% | 63.9% | 0 | 0 | 2.70 |
| + Published endpoints | 54.6% | 73.5% | 7,831 | 2,080 | 1.88 |
| + Fitted speed | 69.3% | 82.7% | 9,961 | 1,204 | 1.43 |
| + Fitted distance | 60.6% | 80.0% | 8,620 | 1,635 | 1.63 |
| + Both fitted values | 77.7% | 85.8% | 11,393 | 912 | 1.29 |
| + Both from another pass | 24.2% | 50.2% | 3,193 | 3,668 | 2.82 |

Rows beginning with + each start from fitted arrival alone. Rescues count wrong first choices that became correct and harms count the reverse, over 20,480 rankings at ±30 s. Rank 1 is best. The swapped pair comes from a disjoint set of five. It preserves the original arrival cue.

A nonlinear acoustic fit gives the time of arrival of the sound emitted at closest approach. Compare this with the arrival expected for each candidate at the publisher’s reference. On chords of up to 40 s, find the nearest supported point in three dimensions and add its slant distance divided by 340 m/s to its emission time.

For each candidate, integrate a Gaussian timing error of width 1.95 s over the clock distribution. Add the negative log likelihood to the squared log-ratio score from the previous page, scaled by one half. A shared random ordering breaks ties. Without an event time the common midpoint cannot distinguish the five profiles.

> **Timing and spectral information are complementary**
>
> Adding refitted speed and slant distance improved first choices by 51.2 percentage points under clock uncertainty and 21.9 points with exact UTC. All six source days improved. At ±30 s the range was 40.6 to 77.6 points.

Exploratory comparison. The event time itself uses sound. The original windows were already selected and the parameters were already visible. These 40 known passages cannot measure open-world rejection, independent recorder accuracy or population-level uncertainty. See docs/event-design.md and results/event.json.

## From an emitted tone to an arrival

The recorded clock and the position report refer to different events. Sound takes time to reach a stationary receiver.

Let u be emission time, x(u) a local position relative to the published reference, R its Euclidean length, c sound speed, and delta a recording clock offset. Positive radial velocity points away. For constant source frequency f0, the predicted frequency follows the derivative of arrival time.

```
t = u + R(u) / c + delta       R(u) = norm(x(u))
f(t) / f0 = c / (c + dot(x(u), v(u)) / R(u))
```

Convert positions to a short WGS84 tangent plane and subtract the published elevation. Solve for emission time by three Newton updates on each supported chord. Velocities use finite differences on contiguous track segments. No derivative or interpolation may bridge a gap above 40 s. The model omits wind, refraction, terrain and changes in engine speed.

Profile a constant log source frequency on up to 96 evenly indexed ridge points. Try 61 shifts from –30 to +30 seconds in one-second steps at 333, 340 and 347 m/s. Require support of 85% or more. The loss is the root mean squared log residual plus 0.05 times the unsupported fraction. The initial gate requires loss at most 0.03 and log-frequency span above 0.06.

Synthetic spectrogram spanning 100–300 Hz and 0–60 seconds, with the predicted arrival frequency.

Figure 2. Synthetic example only. Vertical scale in hertz, horizontal scale in arrival seconds. Gold is the predicted pitch. The input tone is 192 Hz, speed 85 m/s, perpendicular distance 1,350 m and c is 340 m/s. No recorded spectrogram is published.

### Waveform check at a supplied reference

A 4,096 Hz mono signal gives a 0.75 s Hann window, a 0.25 s hop and 1 Hz FFT spacing. We subtract bin and frame medians. In the first subset’s paired waveform, a profiled predicted curve scored 1.593 above adjacent frequency bands, versus 0.261 with the curve reversed in time. This is a single descriptive contrast.

The ridge detector traces a path through 55–950 Hz and fits a constant-speed curve with robust loss. It produced candidates on seven of twelve anonymous originals and on zero reversed or phase-randomized versions. These transformations test detector behavior on selected material. They cannot estimate false alarms in ambient field audio.

## Recovering all 40 measured curves

The publisher released plots as vector graphics. Their drawn markers supply a way to check the reported fits without a second round of frequency selection.

Both version 2 PDFs matched the checksums on Zenodo [4]. We calibrated the grid lines against numeric tick labels and read the center of each circular marker. The 14,349 points in 40 panels matched all published case counts. The second PDF reproduces the same points with a different time origin. Maximum cross-document discrepancy was 0.000229 Hz.

| Independent comparison | Support | Largest absolute discrepancy |
| --- | --- | --- |
| CSV versus marker times | 3,763 points | 0.0330 ms |
| CSV versus marker frequency | 3,763 points | 0.0000663 Hz |
| KML versus emission time | 105 knots | 0.01693 s |
| KML versus horizontal range | 105 knots | 6.052 m |
| KML versus height | 105 knots | 0.0446 m |

The comparison uses 12 checksum-paired cases. Conversion choices were informed by this overlap. A later test covered all 40 original curves. Error against the original KML concerns range from the supplied reference, never an estimate of the recorder location.

### Refit and prediction through a missing middle

We fit four free parameters by unweighted least squares on frequency in hertz. These were source tone, speed, closest slant distance and reception time at closest emission. We used two initial distances, selecting the converged solution with lower residual. Neither starting values nor bounds use a reference track or published fit.

| Model | Fits | Speed, % | Slant, % | Fit RMS, Hz | Omitted RMS, Hz |
| --- | --- | --- | --- | --- | --- |
| Travel time | 40 | 5.93 | 17.19 | 2.78 | 3.32 |
| Instantaneous | 40 | 5.91 | 15.43 | 2.87 | 3.17 |
| Constant tone | 40 | — | — | — | 17.99 |

Each entry is a median over cases. Speed and slant use absolute percentage error against the published aircraft measurements. The instantaneous fit sets arrival and emission times equal. The constant baseline is the mean training frequency.

Maximum differences from Method II were approximately 0.00049 km/h and 0.0101 m. Withholding the middle fifth of each duration removed 3,148 markers. Travel time beat a constant prediction on 40 curves and the instantaneous fit on 19 of 40. One propagation fit reached a bound in this interpolation test and was retained.

Agreement verifies a numerical reproduction on the same upstream selections. It cannot validate the underlying choice of harmonic, the raw audio detector or the physical accuracy of the idealized flight model.

## The initial 12-track comparison

To remove absolute time as a clue, we compared every measured curve to every candidate trajectory using elapsed time from each clip start.

The initial rule chooses the lowest penalized loss and checks its spectral span. It returned 12 answers for 12 curves. The true track had adequate temporal support in 10 cases. On those tracks, median log RMS × 100 was 0.82. The median width of offsets within 0.005 of the best loss was 7.5 s.

| Case | Pts | Support | RMS | Loss | Rank | Hit | Swap | Omit | Strict omit |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C01 | 123 | 100% | 0.79 | 0.79 | 1 | yes | yes | yes | — |
| C02 | 147 | 100% | 3.22 | 3.22 | 2 | — | yes | yes | — |
| C03 | 108 | 100% | 0.47 | 0.47 | 1 | yes | yes | yes | — |
| C04 | 403 | 100% | 1.26 | 1.26 | 1 | yes | — | — | — |
| C05 | 309 | 100% | 0.50 | 0.50 | 1 | yes | — | yes | yes |
| C06 | 235 | 100% | 0.72 | 0.72 | 1 | yes | — | — | — |
| C07 | 381 | — | — | — | — | — | — | yes | — |
| C08 | 341 | — | — | — | — | — | — | yes | — |
| C09 | 295 | 100% | 2.13 | 2.13 | 5 | — | — | yes | — |
| C10 | 451 | 100% | 0.84 | 0.84 | 1 | yes | yes | yes | — |
| C11 | 541 | 100% | 1.33 | 1.33 | 1 | yes | yes | yes | — |
| C12 | 429 | 100% | 0.73 | 0.73 | 1 | yes | — | yes | yes |

RMS and loss are 100 times log-frequency error and penalized error respectively. Rank, support and residual refer to the true pair. A dash in a numerical column denotes no supported fit. In a yes/no column it denotes no. Swap and omit flag erroneous acceptances under corruption. Case codes carry no recording names.

### Three attempts to break the association

Shifting elapsed times by two hours gave 0 matches, but only 2 comparisons retained support. Rotating the observed curves against the fixed paired tracks gave 5 accepted pairs. Removing the true candidate and ranking the rest produced 10 false acceptances. A time check alone is an easy negative control.

With a uniformly permuted true column, the expected number of top choices was 1.0. In 9,999 seeded permutations the plus-one tail fraction for 8 or more correct answers was 0.0001. Shared days, aircraft and selection violate strong exchangeability assumptions. This is a conditional diagnostic.

> **Exploratory rejection after inspecting the failure**
>
> Leave one of 5 dates out. Require a loss smaller than every supported mismatched pair from the other dates and a runner-up loss above 1.5 times the best. The rule retained 3 correct answers in 3 positive calls. It still made 2 false calls when the true track was absent. This revision requires independent evaluation.

## Forty candidates under a shared clock

The second Zenodo document gives ground paths and profiles of height and speed in a local frame. Each panel uses its own fixed, published reference.

We reconstructed 565 vertices on 40 paths, including clipped endpoints. The speed and height panels are drawn in arrival time. We subtract slant distance divided by 340 m/s, then choose the alternating sequence of vertices that agrees best with interior chord speeds and midpoint times. This choice uses the plotted geometry. No frequency fit selects the vertices.

The largest median absolute log speed residual was 0.0022 and the largest median time discrepancy at midpoints was 0.0011 s. We required these errors to be below 0.03 and 0.20 s respectively. The published profiles lack the original out-of-window track. Their errors and coverage differ from those of full KML files.

### Central 24 s, all candidates aligned by clip midpoint

| Condition | Rate |
| --- | --- |
| Correct first choice | 42.5% |
| Correct track absent | 95.0% |
| Swapped curve | 80.0% |
| Two-hour shift | 0.0% |

Figure 3. Each row uses 40 comparisons. The first bar counts correct accepted choices. The next three count false acceptances. The dashed line is one hit in 40 under a uniform choice. The swap checks a particular wrong pairing, while the omission test searches the 39 remaining profiles.

The original gate accepted 39 of the 40 labeled pairs when tested alone. Searching all candidates yielded 40 answers and 17 correct choices, versus 1 expected by chance. The median number of other passing profiles was 36. The 9,999-permutation diagnostic gave p = 0.0001.

A two-hour shift left no temporal support. In a separate check on the known pair we injected one integer offset per curve, uniformly between –30 and +30 seconds. The recovered shift was within 2 s in 29 of 40, with median absolute residual 1 s. This tests internal timing recovery on plots already aligned by the publisher.

> **The low-error rule rarely identifies absence**
>
> With the correct track removed, 38 of 40 searches still returned a match. The held-day rule retained 1 correct answer in 1 positive call, with 1 answer on missing-profile trials. A single retained success cannot establish reliability.

## Back to the recordings

The full audio test follows the published-curve analysis. Both use the same 40 passages at known research references.

The four version 1 archives [11] passed their size and MD5 checks. The 40 original KML files matched the reference hashes in AircraftWitness. All 14,349 original CSV markers agree with the version 2 frequency plots within 0.0382 ms and 0.000166 Hz. All measured points fall inside the corresponding WAV using the version 2 sample origin.

### The original tracks change the controls

| Central 24 seconds of selected ridge | Plot profiles | Original KML |
| --- | --- | --- |
| Paired track supported | 40 | 36 |
| Paired curve passes | 39 | 35 |
| Correct first choice | 17 | 15 |
| Swapped curve accepted | 32 | 30 |
| Own track removed, any answer | 38 | 38 |
| Two hours late, track supported | 0 | 7 |
| Two hours late, any answer | 0 | 2 |

All rows have 40 opportunities. These comparisons use published frequency selections, allowing ±30 s and three sound speeds. Swaps are assigned to the source signal day. Restricting the plots to the interval on the page limits both support and false matches.

> **Do not assume that a wrong time makes a match impossible**
>
> Our first run stopped when we discovered original tracks with observations two hours later. We removed the assumption, retained all later comparisons and found 2 false answers among 7 supported pairs. The clipped plots could never expose this failure.

### Starting from samples only

On whole recordings, the prespecified ridge detector found a candidate in 23 of 40, versus 0 reversed and 0 phase-randomized recordings. Among detections, median absolute errors were 9.8% in speed and 21.2% in slant. These conditional errors omit every failed detection.

At the supplied clock, 34 whole recordings had adequate temporal support. Forward spectra beat the reversed path in 34 and a static tone in 34. Median scores in the same order were 1.694, 0.245 and 0.205. These are relative contrasts, without physical amplitude calibration.

We compared the same admissible ratios in each fixed-track control. A frame must have a bracket no longer than 40 s and a predicted frequency multiplier between 0.50 and 1.55. Each score requires at least 80% frame support.

## Can sound choose among five tracks?

Use only the central 24 seconds of the waveform. Remove absolute time and compare aligned recording midpoints. Each candidate set contains one correct track.

Each of 40 recordings gets one seeded integer clock error in ±30 s. Reuse the same error across 512 partitions into groups of five, then repeat with no error. The common midpoint gives a random order. The support rule counts admissible offsets. Peak time uses the loudest second. For detector misses use the same random order.

| First-choice rule | ±30 s hits | ±30 s rate | Exact hits | Exact rate |
| --- | --- | --- | --- | --- |
| Common midpoint | 4,159 | 20.3% | 4,159 | 20.3% |
| Track support only | 4,320 | 21.1% | 4,139 | 20.2% |
| Peak energy time | 4,180 | 20.4% | 3,694 | 18.0% |
| Detected arrival | 4,344 | 21.2% | 6,690 | 32.7% |
| Arrival, speed and distance | 6,788 | 33.1% | 7,988 | 39.0% |
| Spectrogram against track | 12,272 | 59.9% | 15,010 | 73.3% |

Each column has 20,480 rankings from 40 recorded passes. Chance is 20%. The detector found a tone in 25 central clips. On those same detections at ±30 s, timing reached 21.7% and adding speed and distance reached 40.8%.

Profile the emitted tone at 3 Hz steps from 70 through 979 Hz and test every integer shift. Sample the spectrogram every half second. Score the local five-bin maximum minus the nonnegative mean of the two flanks at ±12 Hz. Require both track support and in-band support on 80% of frames. Missing frames contribute zero.

At ±30 s the spectrum corrected 9,857 wrong peak-time rankings and lost 1,765 correct ones. The net change was 39.5 points. It was positive on 6 of six days, ranging from 32.0 to 60.2 points. Repeated candidate sets describe this archive only.

### Allow the system to abstain

| Clock | Answers | Correct | Declined | Omitted | Swaps | Late / supported |
| --- | --- | --- | --- | --- | --- | --- |
| ±30 s | 1,024 | 577 | 19,456 | 888 | 947 | 0 / 13,185 |
| Exact | 1,024 | 733 | 19,456 | 586 | 679 | 0 / 13,185 |

Require a unique winner above every off-pair score from other days. Exclude both signal and candidate on the test signal’s day when fitting that threshold. Omitted and Swaps count false answers over all groups. Late uses only groups with support two hours later. The donor belongs to a disjoint group and retains its clock and day.

Removing one day at a time leaves spectral accuracy between 57.4% and 64.1%. Only Z10 and Z11 from day B4 received answers, both in every grouping. That concentration limits generalization.

Exploratory estimates. Earlier results and the composition of the cohort were visible. Some candidate flights overlap across day splits. No field localization was attempted.

## Why a single pass can leave two regions

A scalar closest distance does not give a side of the flight path. A clock offset can also trade against displacement along the path.

Place a virtual listener at q in a 20 × 20 km square. Discretize into 160 × 160 cells, each 125 m wide. A forecast gives direction e, left normal n, signed offset b, height h, speed v and time T of closest approach to the center. For a candidate q, the predicted emission time U and slant R are

```
U(q) = T + dot(e, q) / v        R(q) = sqrt((dot(n, q) - b)^2 + h^2)
arrival = U(q) + R(q) / c + delta + noise
```

Use a uniform prior over cells. Within a session, integrate one shared clock delta over ±30 s using the Gaussian integral after completing the square. Average the likelihood over c in {333, 340, 347} m/s. Arrival variance combines 1.8 s timing noise and a 0.75 s allowance in quadrature. This is a deliberately simple proxy for correlated errors.

Illustrated 90% regions in a synthetic 20 km square. One pass gives 30.8 km². Two passes give 2.06 km².

Figure 4. Synthetic 90% regions after one and two nonparallel passes. Each square spans 20 km in both directions. The cross is the virtual listener, visible here for explanation only. The mass threshold retains ties and all connected components.

For slant, use Gaussian width sqrt(160² + (kR)²) m, with k = 0.34 for endpoint and 0.195 for full curve. Reject an absolute log speed error above max(0.45, 2.1k). The time-only comparator receives the event timestamp and quality but no range or speed penalty. A separate traffic rule weights expected proximity with a 3.5 km Gaussian width. The uniform null uses independent digests for point and ordering.

The estimate is the grid mode. Reject for failed consistency, a second 8-connected region with at least 15% probability, area above 12 km², or less than half the probability within 1 km of the mode. An answer excluding truth from its 90% region is flagged even if point error is small. These thresholds are exploratory.

This inference exercise operates on virtual sites. It makes no estimate of a third-party recording location.

## What was available at the decision?

The selector has 45 minutes. It pays for an inspection before it learns whether the sound was usable.

### Two constructed schedules

A01–A25 use the actual occupied UTC bins of the 40 selected passages. Fourteen bins contain one pass, eight contain two, two contain three and one contains four. The other 263 of 288 bins have no released clip. We count them as unobserved. Quiet conditions cannot be inferred from an absent upload.

D01–D12 and V01–V20 resample the published signatures in a busier schedule containing explicit empty sessions. The first block uses two virtual sites. The next uses four sites, including two new ones, over five day labels. We sealed the development batch before the check batch. Reconstructible seeds and known published outcomes preclude a blind-study claim.

### Causal order within each simulated session

| Step | Information available to the decision rule |
| --- | --- |
| 1    Forecast | Track geometry and send time, visible only after receipt. |
| 2    Deadline | Choose among the visible, unexpired forecasts. A skipped deadline expires. |
| 3    Inspect | Charge one attempt. Keep the sound hidden until the planned completion. |
| 4    Update | A discard still costs one attempt. Otherwise update all retained regions. |
| 5    Lock | Freeze the answer or refusal and the region before the scoring operation. |

Constructed flights have random headings and the reported cross-track distances relative to the virtual listener. Heights, speeds and estimate errors come from published passages. Arrival uses a uniform common time shift, a sound speed drawn between 333 and 347 m/s, and 1.8 s Gaussian jitter. A 13% quality rejection probability is added to the resampled schedule. Selected traffic can itself be informative by construction.

At a deadline, next-pass takes the earliest opportunity. Geometry favors an angle distinct from prior reservations and shorter slant. Uncertainty scores the predictive spread of arrival and log range at 256 equal-mass samples, discounts correlation, and penalizes altitude. It approximates potential information before observing quality. The all-pass arm removes the attempt cap only.

> **Timing and cost convention**
>
> For constructed passes, commitments are 210 s before the forecast center, with completion 210 s afterward. Feed delays are 0, 6 or 30 s, with 6 s primary. Wait ends at the last completion after three inspections, or at 45 min if fewer occur. All-pass waits the full window. CPU measures the numerical replay, excluding upstream archive preparation and waveform fitting.

The separate background control freezes a real traffic stream independently of the virtual listener.

## How often does each policy answer?

Constructed evidence. Error summaries condition on accepted answers.

| Policy | Answers | Empty | Try / drop | Med, m | P90, m | Hit | Out | Cover |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Next pass | 14 / 20 | 2 | 45 / 4 | 312 | 2,014 | 11 | 2 | 86% |
| Geometry | 13 / 20 | 2 | 45 / 5 | 359 | 1,034 | 11 | 1 | 92% |
| Uncertainty | 14 / 20 | 2 | 45 / 3 | 360 | 1,034 | 12 | 1 | 93% |
| All usable | 14 / 20 | 2 | 75 / 5 | 105 | 755 | 13 | 0 | 100% |
| Dev · U | 7 / 12 | 2 | 28 / 5 | 301 | 1,435 | 4 | 1 | 86% |
| Schedule · U | 8 / 25 | 3 | 30 / 0 | 435 | 1,850 | 7 | 2 | 75% |

Top four rows cover 20 virtual checks. U selects by uncertainty. Empty counts windows without eligible forecasts. Hit counts answers within 1 km. Out counts regions excluding truth. Cover is containment among accepted cases.

### Fixed next-pass policy, changing the evidence

| Method | Answers | Median, m | P90, m | Hit, 1 km | Area, km² | CPU, ms |
| --- | --- | --- | --- | --- | --- | --- |
| Uniform | 0 / 20 | — | — | 0 | — | 1.8 |
| Traffic only | 0 / 20 | — | — | 0 | — | 8.0 |
| Event time | 8 / 20 | 142 | 404 | 8 | 0.320 | 38.2 |
| Endpoint | 13 / 20 | 187 | 1,854 | 11 | 0.344 | 37.1 |
| Full curve | 14 / 20 | 312 | 2,014 | 11 | 0.336 | 38.5 |

Area is the median among answers. CPU is the median across all sessions. The event-time comparator gets acoustic event timing. Its accepted subset may be easier.

### Delay and false confidence

| Delay | Next | Geometry | Uncertainty | All usable |
| --- | --- | --- | --- | --- |
| 0 s | 15 / 20 | 14 / 20 | 15 / 20 | 15 / 20 |
| 6 s | 14 / 20 | 13 / 20 | 14 / 20 | 14 / 20 |
| 30 s | 13 / 20 | 12 / 20 | 14 / 20 | 14 / 20 |

A two-hour shift produced no accepted answer. Swapped measurements produced three, and a substitute geometry for a missing track produced two. Every one of those five accepted corrupted cases excluded the virtual truth. None is a valid identification.

> **Aspirations remain field questions**
>
> Uncertainty selection gave 14 / 20 answers, 6 within 250 m, 12 within 1 km, and 2 errors above 1 km. The accepted median of 360 m and P90 of 1,034 m both exceed the desired field thresholds. No simulation counts toward enrollment or field success.

## Compare like answer rates and coverage

We rank by concentration, adjusted for area and consistency, before revealing virtual truth.

### Accepted answers only · 12 of 20, by policy

| Rule | k | Area, km² | Wait, min | CPU, ms | Raw cov. | Med, m | P90, m |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Next pass | 12 | 0.474 | 23.94 | 53.33 | 92% | 217 | 755 |
| Geometry | 12 | 0.665 | 30.94 | 52.92 | 92% | 326 | 777 |
| Uncertainty | 12 | 0.459 | 27.73 | 53.64 | 100% | 298 | 755 |
| All usable | 12 | 0.126 | 45.00 | 88.48 | 100% | 74 | 361 |

The common feasible ceiling is 13. Among the 12 top-ranked acceptances per rule, uncertainty used slightly less area than next-pass, with a longer wait. All-pass used the least area and more compute. The sample is small and dependent.

### Same next-pass policy · eight accepted answers per method

| Rule | k | Area, km² | Wait, min | CPU, ms | Raw cov. | Med, m | P90, m |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Event time | 8 | 0.389 | 23.94 | 50.98 | 88% | 142 | 404 |
| Endpoint | 8 | 0.350 | 23.94 | 53.71 | 88% | 142 | 404 |
| Full curve | 8 | 0.264 | 23.94 | 56.32 | 100% | 180 | 419 |

Each method picked its own eight cases. Event times alone can carry substantial information here. Neither uniform guessing nor traffic alone passes the acceptance rule, so a strict five-method comparison has ceiling zero.

### Forced responses only · 12 ranks per method

| Rule | k | Area, km² | Wait, min | CPU, ms | Raw cov. | Med, m | P90, m |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Uniform | 12 | 360.000 | 25.09 | 1.80 | 100% | 8,355 | 15,612 |
| Traffic only | 12 | 15.370 | 23.94 | 8.50 | 100% | 1,170 | 2,548 |
| Event time | 12 | 1.850 | 23.11 | 50.28 | 92% | 215 | 419 |
| Endpoint | 12 | 0.647 | 21.42 | 52.34 | 75% | 175 | 1,854 |
| Full curve | 12 | 0.474 | 23.94 | 53.33 | 92% | 217 | 755 |

Forced ranks override abstentions. Ties keep a uniform square indivisible, so 360 km² averages empty and whole-square regions.

> **Retrospective area at 90% empirical containment**
>
> For each truth cell compute the probability mass in strictly denser cells. Take the rank at 90% of k and randomize inclusion at the boundary to achieve the target in expectation. Report mean area, median wait and median CPU on the selected k. Raw coverage is shown separately. Calibration at the corresponding rate is unavailable because the required development rank exceeds the number of eligible development cases.

## Results depend on the listener and day

The primary rule uses full-curve measurements and selection by uncertainty. All sites and days here are virtual.

### By virtual site

| Group | Answers | Rate, 95% | Median, m | P90, m | Hit | Out | Cover, 95% |
| --- | --- | --- | --- | --- | --- | --- | --- |
| S1 | 4 / 5 | 38%–96% | 360 | 4,114 | 3 | 1 | 30%–95% |
| S2 | 3 / 5 | 23%–88% | 198 | 388 | 3 | 0 | 44%–100% |
| S3 | 4 / 5 | 38%–96% | 766 | 1,034 | 3 | 0 | 51%–100% |
| S4 | 3 / 5 | 23%–88% | 106 | 236 | 3 | 0 | 44%–100% |

The simulation reuses S1 and S2 from development. S3 and S4 have new virtual positions. All four use resampled signatures from the same archive.

### By virtual day block

| Group | Answers | Rate, 95% | Median, m | P90, m | Hit | Out | Cover, 95% |
| --- | --- | --- | --- | --- | --- | --- | --- |
| B4 | 3 / 4 | 30%–95% | 1,034 | 4,114 | 1 | 1 | 21%–94% |
| B5 | 2 / 4 | 15%–85% | 569 | 777 | 2 | 0 | 34%–100% |
| B6 | 4 / 4 | 51%–100% | 275 | 755 | 4 | 0 | 51%–100% |
| B7 | 3 / 4 | 30%–95% | 359 | 500 | 3 | 0 | 44%–100% |
| B8 | 2 / 4 | 15%–85% | 182 | 236 | 2 | 0 | 34%–100% |

Rate and cover are Wilson intervals on answers per scheduled session and contained regions per accepted answer. The hit count is within 1 km. Out flags a false-confident region. A dash denotes an undefined statistic, including coverage when no answer was returned.

### Leave one group out

| Omit one | Answer range | Median, m | P90, m | Coverage range |
| --- | --- | --- | --- | --- |
| Site | 67%–73% | 217–388 | 388–1,034 | 90%–100% |
| Day | 62%–75% | 298–375 | 755–1,034 | 90%–100% |

Overall, 14 of 20 sessions returned a position (descriptive 95% interval 48%–85%). Accepted coverage was 92.9% (69%–99%). Counting all scheduled sessions, the 1 km hit rate was 60.0% (39%–78%).

> **Small clusters limit generalization**
>
> Four virtual sites over five blocks provide few independent units. Leave-one-out extremes show sensitivity to a single group. They are not confidence bounds. The P90 is the empirical nearest-rank quantile and is especially unstable here.

## Do the choices survive continuous traffic?

This second experiment removes a shortcut in the first simulation. The traffic stream is sealed before placing the four virtual listeners.

Use all 32 consecutive 45-minute UTC windows on 15 December 2026 around the public SFO airport reference. Keep eligible ADS-B observations with geometric height in a 150 km buffer. A straight-line forecast uses the first qualifying pair of observations 5–40 s apart. Only packets received by commitment may be selected. Sound is simulated at a virtual listener within the 20 km square.

The short forecast predicts 60–180 s ahead, committing 60 s before the center. An earlier 210–450 s horizon commits 210 s before the center. Both require an arrival within a centered 120 s capture, under 7 km slant and at least 150 m above the reference. The closest supported chord must be available by completion. Apply paired speed and slant error ratios drawn from the 40 published measurements, clock slack and timing jitter.

### Six seconds of injected delay

| Lead | Rule | Answers | Empty | Tried | Dropped | Med, m | Out | Wait, min |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Short | Next pass | 0 / 32 | 2 | 86 | 75 | — | 0 | 11.0 |
| Short | Geometry | 0 / 32 | 2 | 85 | 76 | — | 0 | 13.0 |
| Short | Uncertainty | 0 / 32 | 2 | 85 | 77 | — | 0 | 12.0 |
| Short | All usable | 1 / 32 | 2 | 341 | 292 | 8,422 | 1 | 45.0 |
| Long | Next pass | 0 / 32 | 0 | 89 | 89 | — | 0 | 11.3 |
| Long | Geometry | 0 / 32 | 0 | 89 | 89 | — | 0 | 14.6 |
| Long | Uncertainty | 0 / 32 | 0 | 89 | 89 | — | 0 | 14.2 |
| Long | All usable | 0 / 32 | 0 | 587 | 585 | — | 0 | 45.0 |

Short and long windows use the same 527,688 filtered trajectory points. There were 401 short and 760 long forecasts before the deadline test. Empty refers to no eligible opportunity. Wait is over all 32 sessions. Out counts accepted regions excluding truth.

A pilot on 10,000 flight segments found no usable signal under the long rule. That motivated the added short rule before running the full stream. The pilot is inside the final archive. Both rules are exploratory. In the missing-track test the true association is replaced with an earlier received geometry where available. A substitute is omitted when the stream has none.

> **Traffic was observed. Audio was generated.**
>
> The 7 km gate is a modeling choice. Archive position gaps, long extrapolation, altitude uncertainty and the transfer of selected aircraft errors to scheduled traffic can dominate the result. There is no inference that real microphones would hear the flights or that this day describes any other region.

## Timing stress and missing associations

Results for independent archived traffic and simulated observations. All denominators include 32 windows per condition.

### How much does the feed delay change selection?

| Lead | Delay | Next | Geometry | Uncertainty | All usable |
| --- | --- | --- | --- | --- | --- |
| Short | 0 s | 0 / 88 | 1 / 87 | 1 / 87 | 1 / 369 |
| Short | 6 s | 0 / 86 | 0 / 85 | 0 / 85 | 1 / 341 |
| Short | 30 s | 0 / 83 | 0 / 82 | 0 / 83 | 6 / 299 |
| Long | 0 s | 0 / 89 | 0 / 89 | 0 / 89 | 0 / 602 |
| Long | 6 s | 0 / 89 | 0 / 89 | 0 / 89 | 0 / 587 |
| Long | 30 s | 0 / 89 | 0 / 89 | 0 / 89 | 0 / 553 |

In this table each pair is answers / paid inspections. The all-pass arm may use more than three attempts per window. Other tables specify their own denominators.

### False matches with the uncertainty rule

| Condition | Short ans. | Drops | Tries | Long ans. | Drops | Tries |
| --- | --- | --- | --- | --- | --- | --- |
| Wrong time | 0 | 85 | 85 | 0 | 89 | 89 |
| Swapped sound | 1 | 76 | 85 | 0 | 88 | 89 |
| Missing track | 0 | 77 | 83 | 0 | 83 | 83 |

In the short rule, 1 windows lacked a donor for the cyclic sound swap and 31 opportunities lacked an earlier substitute for an omitted track. Wrong times are shifted by two hours. Every answer under an imposed corruption is a false match in this experiment.

### Next pass with different evidence · short rule

| Method | Answers | Median, m | P90, m | Hit, 1 km | Out | CPU, ms |
| --- | --- | --- | --- | --- | --- | --- |
| Uniform | 0 / 32 | — | — | 0 | 0 | 1.51 |
| Traffic only | 0 / 32 | — | — | 0 | 0 | 6.80 |
| Event time | 0 / 32 | — | — | 0 | 0 | 0.50 |
| Endpoint | 0 / 32 | — | — | 0 | 0 | 0.38 |
| Full curve | 0 / 32 | — | — | 0 | 0 | 0.33 |

The common accepted count was at most 0 for all four policies and 0 for all five evidence rules. A ceiling of zero means there is no accepted-only operating point to compare. The JSON contains any feasible matched points and separate forced ranks. Neither can validate a field threshold.

All-pass error and area are conditional on acceptance. Empty windows, source-class exclusions and unusable inspections can each produce an abstention. Reducing time-to-answer by omitting those windows would change the task.

## A confident answer in the wrong place

A retrospective check on G20, the only answer from the all-pass policy under the short forecast with a six-second delay. The listener and recordings are simulated.

Fourteen inspections produced eleven discards and three usable observations. The rule returned a single region with area 2.30 square kilometres. It excluded the virtual listener. The point error was 8.42 km. We kept the original forecast, choice of evidence, clock shift and scoring threshold fixed.

### Where did the predictions disagree?

| Pass | Arrival, s | Range, m | Speed, % | Added timing error, s |
| --- | --- | --- | --- | --- |
| 1 | 11.56 | -9,353 | -19.7 | -1.85 |
| 2 | 19.93 | 344 | -16.6 | 4.25 |
| 3 | 12.11 | -261 | -9.6 | -3.98 |

The first three differences compare the closest supported part of the archived motion with its earlier straight-line forecast, before adding synthetic measurement errors. Negative range means the aircraft came closer than predicted. Passes follow inspection completion order.

On the first pass the actual track came about 9.35 km closer than forecast. All three arrivals lagged their predictions. A shared clock shift can help explain a common delay. It cannot correct the very different range residuals.

### Change one source of error at a time

| Recalculation | Used | Decision | Area, km² | Covered | Error, m |
| --- | --- | --- | --- | --- | --- |
| Original simulation | 3 | Answer | 2.30 | No | 8,422 |
| No measurement errors | 3 | Answer | 4.64 | No | 8,321 |
| Motion follows forecast | 3 | Decline | 17.70 | No | — |
| Both idealized | 3 | Decline | 17.53 | Yes | — |

Coverage for this diagnostic asks whether the nominal region includes truth, even for a declined point estimate. In the motion intervention the simulated measurements use the original prediction at the virtual reference, retaining proportional transfer errors and the same timing noise unless both are removed.

> **The false confidence survives cleaner sound**
>
> Removing measurement errors still leaves an 8.32 km miss. When the synthetic motion follows the forecast, the rule declines because the region is too broad. The diagnosis implicates motion mismatch in this one example. It cannot establish how often that mechanism occurs.

This analysis was designed after seeing G20 and does not change any decision. A useful development test would propagate trajectory error through the position likelihood before trusting a narrow region. Such a revision would need a new evaluation.

## What a reported position means

The viewer distinguishes an observation, a short supported interpolation and a reporting gap. An empty map cannot establish absence.

The explorer retains listed airline prefixes, compatible types and unflagged addresses. It omits general aviation and can miss civil traffic or misclassify an operator. Pressure and geometric heights are distinct. Supported time sums brackets at most 45 s apart with consistent ground state and plausible displacement. Longitude and track angle follow the shorter arc.

### Verification on real inputs

Three public JFK responses retained 18 of 38, 19 of 41 and 122 of 152 records. Median position ages were 3.067, 0.952 and 0.340 s relative to the feed. File acquisition lags included operator time and ranged from 1.369 to 266 s. The first was stale. Across all responses we verified 159 reports, 143 segments and 16 breaks.

After SHA-256 checks, 64,426 input files contained 94,795,882 reports. The index retained 46,716,427 positions from 17,735 addresses, grouped into 105,551 service segments. There were 380,587 unsupported intervals. Duration-weighted support within retained segments was 91.9%.

| Region | Candidates | Seek, ms | Repeat, ms | Disk, ms | Midpoints | Gaps |
| --- | --- | --- | --- | --- | --- | --- |
| North Atlantic | 1097 | 5,851.6 | 7,335.4 | 29,268 | 81 | 0 |
| Western Europe | 379 | 3,123.6 | 2,078.8 | 6,873 | 947 | 1 |
| Northwest Pacific | 251 | 1,062.3 | 51.1 | 5,568 | 379 | 1 |
| Date line | 26 | 45.8 | 7.1 | 853 | 616 | 4 |

Seek and repeat use SQLite. The browser decoder in Node opened 4,411,807 bytes of 935,569,270, reconstructed four tracks, checked 12 searches and rejected a damaged directory. Cached file reads took 5–1,322 ms, with no extra file bytes. All timings reflect one heavily loaded host.

### Feed selection · checked December 2026

adsb.lol [7] offers ODbL data, 500 keyless calls per IP per day, a free daily archive and no latency guarantee. Attribution and share-alike obligations apply to public use of adapted databases. OpenSky [8] offers conditional research access, 400 anonymous daily credits and 10 s anonymous or 5 s authenticated state resolution. A live operational application requires written permission.

Flightradar24 API [9] offers monthly plans at $9, $90 and $900 with credit limits and a 30-day raw storage rule. FlightAware Firehose [10] is a quoted licensed stream. Its recovery-cursor lag is distinct from aircraft observation age. Neither paid service was purchased. Regional completeness and comparable end-to-end latency remain unmeasured.

The Pages build requested live data only on demand. A tested browser blocked cross-origin access to the provider. The viewer offers a local JSON reader and the local server can issue direct requests. No third-party relay is used.

## What would count as a field result?

Enrollment, preregistration, recordings, independent custody and GPS reveal are all outstanding. This is a candidate protocol.

> **Field evidence remains open**
>
> 0 / 12 development sessions and 0 / 20 blind sessions. The aspirations are at least 12 accepted blind answers, accepted median at most 250 m and accepted P90 at most 1 km. All conditions must be reported. No simulation or published excerpt can replace a field session.

### Before inspecting recordings

A custodian prospectively declares one 20 × 20 km square, archive dates, UTC convention, ±30 s clock bound and 45-minute schedule. Use consenting adults at their own authorized, stationary sites only. The custodian verifies stationarity, consent, the reference datum and source clocks, handles withdrawal and excludes speech and third-party material.

Complete 12 development sessions first. Freeze the code, model, selection rule, calibration and no-match thresholds. Register 20 nonreplaceable sessions at four or more sites on at least three UTC days, with at least two sites absent from development. Commit the protocol and plan with an independent timestamp before collection.

### Blind analysis and scoring

Use random codes, relative positions and elapsed times inside the numerical routine. Remove file comments and identity cues, and restrict intake and reports to the local custodian. Commit each GPS reference with a per-session secret. Withhold the GPS file and site mapping from an analyst. Independent custody is essential because software cannot certify that humans remained blind.

Lock the batch of decisions, regions and inspection logs. Have a second custodian retain the digest before releasing GPS. Preserve no data, withdrawals, clock violations, no eligible pass, abstentions, inconsistent evidence, false confidence and errors exceeding 1 km. Report answered and all-session denominators, intervals and leave-one-site and leave-one-day sensitivity.

### Interpretation and limits

All numerical analysis runs offline. No model is involved in selecting, inferring or scoring. A separate optional command previews a fixed count-only request. Any OpenAI Responses API call would require explicit approval of the exact redacted payload. No such call was used. Do not use the system for investigating third-party locations, navigation or operational safety.

Conclusion · Timing can solve a curated identification problem by itself. When candidates compete in time, spectral shape can help. A low residual alone fails the missing-track test. The next empirical question is the joint frequency of usable signals, alternative tracks and calibrated abstentions in prospectively enrolled sessions.

## Sources and reproducibility

All reported counts and plots can be read offline. Links below lead to the original publications, provider terms or specific source revisions.

[[1] K. Atallah. AircraftWitness: How Often Aircraft Can Locate Recordings (2026).](https://arxiv.org/abs/2611.08791)

arXiv 2611.08791. The fresh, end-to-end and legacy cohorts use different sampling rules.

[[2] AircraftWitness benchmark and result tables.](https://github.com/nyu-kr/aircraftwitness/tree/9dacbaaa8363a267dd5674429410fb4904f21b1c)

Pinned to 9dacbaaa8363. The verification checks the individual published files and all 21 method/condition totals.

[[3] P. Pathak, D. Rakestraw and V. Singh. Aircraft speed and height from Doppler-shifted sound and flight-track data (2026).](https://arxiv.org/abs/2611.12033)

arXiv 2611.12033. Methods I and II supply the endpoint and fitted estimates.

[[4] P. Pathak. Aeroplane data full analysis and raw files. Version 2, Zenodo.](https://doi.org/10.5281/zenodo.24075029)

DOI 10.5281/zenodo.24075029. CC BY 4.0. Transformed measurement comparisons, no redistributed source media.

[[5] Credited version 1 subset, 12 frequency series and tracks.](https://github.com/Legendile7/aircraft-sound-geolocation/tree/3da2387ca5512dcdf76e8271ba2e145b74c07da9/examples)

[[6] Tesselate Doppler Lab. Anonymous waveform examples.](https://tesselate.ca/doppler/)

[[7] adsb.lol contributors. Live API and licenses.](https://www.adsb.lol/docs/open-data/api)

[      adsb.lol daily archives for 2026.](https://github.com/adsblol/globe_history_2026/releases)

[[8] OpenSky Network terms of use.](https://opensky-network.org/about/terms-of-use)

[[9] Flightradar24 API credit overview.](https://fr24api.flightradar24.com/docs/credit-overview)

[[10] FlightAware Firehose product FAQ.](https://support.flightaware.com/hc/en-us/articles/37737289228311-Firehose-Product-FAQ)

[[11] P. Pathak. Aeroplane data full analysis and raw files. Version 1, Zenodo.](https://doi.org/10.5281/zenodo.23424278)

[      Research mirror, archived publisher manifest and checksums](https://github.com/nazeeh111/Skyharmonic/blob/main/docs/waveform-sources.json)

### Reproduction paths

The source package contains the estimator, numerical simulations, score tables, ledgers and this typesetting program. Run the dependency-free aggregate checks before obtaining any licensed inputs. The numerical path uses Python 3.12, NumPy 2.3.5, SciPy 1.17.1 and pypdf 6.21.4. Timing varies by machine. The CLI blocks Python sockets during offline computations.

[Reproduction instructions and input digests](https://github.com/nazeeh111/Skyharmonic/blob/main/docs/reproduction.md)

[Published-figure extraction, validation and assumptions](https://github.com/nazeeh111/Skyharmonic/blob/main/docs/figure-design.md)

[Rights, costs, provider documentation and attribution](https://github.com/nazeeh111/Skyharmonic/blob/main/docs/data.md)

[Prospective field protocol and scoring procedures](https://github.com/nazeeh111/Skyharmonic/blob/main/docs/protocol/field.md)

The map uses public-domain Natural Earth and OurAirports data. Traffic information is made available by adsb.lol under ODbL 1.0. Local code credits include Cascade, SoundMap and Second Lab. The repository contains notices and details of reuse. The project publishes no real movement database.

## Development simulations

Twelve generated sessions at two virtual listeners. These are distinct from the future development recordings.

| Trial | Site / day | Elig. | Try / drop | Outcome | Error | Area | Sets | Wait | CPU |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| D01 | S1 / B1 | 3 | 3 / 0 | Accepted | 177 | 0.38 | 1 | 35.2 | 50.7 |
| D02 | S2 / B1 | 6 | 3 / 0 | Outside | 1,435 | 0.41 | 1 | 27.2 | 57.7 |
| D03 | S1 / B2 | 6 | 3 / 0 | Accepted | 301 | 0.41 | 1 | 24.4 | 53.2 |
| D04 | S2 / B2 | 0 | 0 / 0 | No pass | — | — | 0 | 45.0 | 0.1 |
| D05 | S1 / B3 | 4 | 3 / 1 | Accepted | 1,226 | 1.16 | 1 | 39.6 | 38.2 |
| D06 | S2 / B3 | 4 | 3 / 0 | Accepted | 156 | 0.88 | 1 | 36.5 | 56.5 |
| D07 | S1 / B1 | 0 | 0 / 0 | No pass | — | — | 0 | 45.0 | 0.3 |
| D08 | S2 / B1 | 8 | 3 / 1 | Accepted | 1,197 | 0.80 | 1 | 32.5 | 43.0 |
| D09 | S1 / B2 | 2 | 2 / 1 | Alternatives | — | 32.06 | 2 | 45.0 | 22.5 |
| D10 | S2 / B2 | 6 | 3 / 2 | Alternatives | — | 14.45 | 2 | 26.7 | 24.5 |
| D11 | S1 / B3 | 6 | 3 / 0 | Accepted | 240 | 0.25 | 1 | 28.9 | 51.2 |
| D12 | S2 / B3 | 2 | 2 / 0 | Too broad | — | 3.73 | 1 | 45.0 | 36.0 |

Six-second delay, uncertainty rule and full curve. Error in metres is shown only for an accepted answer. Area is the nominal 90% region in km², including proposals withheld as ambiguous. Sets counts connected regions. Wait is in minutes and CPU in milliseconds. Outside denotes an accepted answer whose region excluded truth.

An attempt consumes one slot even if discarded. No pass means no eligible opportunity. No signal means no usable measurement. Trial codes refer only to simulated sessions. All policies, delays and corrupted variants are retained in the accompanying machine-readable ledgers.

### Signal-only diagnostic · anonymous examples

| Code | Original | Reversed | Random phase |
| --- | --- | --- | --- |
| W01 | candidate | none | none |
| W02 | none | none | none |
| W03 | none | none | none |
| W04 | candidate | none | none |
| W05 | candidate | none | none |
| W06 | none | none | none |
| W07 | candidate | none | none |
| W08 | none | none | none |
| W09 | candidate | none | none |
| W10 | candidate | none | none |
| W11 | candidate | none | none |
| W12 | none | none | none |

An anonymous W code has no published link to a trajectory. Candidate indicates only a detectable tonal path meeting the fitted-curve checks. The phase null preserves Fourier magnitudes.

## Virtual checks

Twenty scheduled checks at four virtual sites over five simulated day blocks. Two sites were absent during development.

| Trial | Site / day | Elig. | Try / drop | Outcome | Error | Area | Sets | Wait | CPU |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| V01 | S1 / B4 | 5 | 3 / 1 | Outside | 4,114 | 1.73 | 2 | 25.4 | 38.3 |
| V02 | S2 / B4 | 7 | 3 / 0 | Accepted | 198 | 0.23 | 1 | 12.2 | 54.0 |
| V03 | S3 / B4 | 2 | 2 / 0 | Accepted | 1,034 | 3.98 | 1 | 45.0 | 37.0 |
| V04 | S4 / B4 | 0 | 0 / 0 | No pass | — | — | 0 | 45.0 | 0.2 |
| V05 | S1 / B5 | 4 | 3 / 0 | Accepted | 361 | 0.19 | 1 | 18.6 | 54.5 |
| V06 | S2 / B5 | 1 | 1 / 0 | Too broad | — | 14.89 | 1 | 45.0 | 20.3 |
| V07 | S3 / B5 | 8 | 3 / 0 | Accepted | 777 | 0.69 | 1 | 20.8 | 58.0 |
| V08 | S4 / B5 | 3 | 3 / 1 | Alternatives | — | 4.34 | 2 | 24.8 | 41.8 |
| V09 | S1 / B6 | 6 | 3 / 0 | Accepted | 162 | 0.28 | 1 | 29.1 | 56.3 |
| V10 | S2 / B6 | 6 | 3 / 1 | Accepted | 388 | 0.66 | 1 | 32.3 | 34.4 |
| V11 | S3 / B6 | 1 | 1 / 0 | Accepted | 755 | 2.14 | 1 | 45.0 | 19.8 |
| V12 | S4 / B6 | 5 | 3 / 0 | Accepted | 106 | 0.25 | 1 | 26.5 | 59.4 |
| V13 | S1 / B7 | 4 | 3 / 0 | Accepted | 359 | 0.41 | 1 | 29.0 | 53.3 |
| V14 | S2 / B7 | 1 | 1 / 0 | Alternatives | — | 14.45 | 2 | 45.0 | 24.5 |
| V15 | S3 / B7 | 7 | 3 / 0 | Accepted | 500 | 0.39 | 1 | 32.6 | 57.2 |
| V16 | S4 / B7 | 3 | 3 / 0 | Accepted | 106 | 0.09 | 1 | 39.1 | 50.5 |
| V17 | S1 / B8 | 0 | 0 / 0 | No pass | — | — | 0 | 45.0 | 0.1 |
| V18 | S2 / B8 | 6 | 3 / 0 | Accepted | 127 | 0.30 | 1 | 16.8 | 52.3 |
| V19 | S3 / B8 | 1 | 1 / 0 | Alternatives | — | 28.12 | 2 | 45.0 | 25.0 |
| V20 | S4 / B8 | 5 | 3 / 0 | Accepted | 236 | 0.30 | 1 | 21.4 | 52.1 |

Six-second delay, uncertainty rule and full curve. Error in metres is shown only for an accepted answer. Area is the nominal 90% region in km², including proposals withheld as ambiguous. Sets counts connected regions. Wait is in minutes and CPU in milliseconds. Outside denotes an accepted answer whose region excluded truth.

An attempt consumes one slot even if discarded. No pass means no eligible opportunity. No signal means no usable measurement. Trial codes refer only to simulated sessions. All policies, delays and corrupted variants are retained in the accompanying machine-readable ledgers.

> **All scheduled checks remain in the denominator**
>
> The two explicit quiet sessions have zero inspections and a 45-minute wait. Errors are never assigned to abstentions. The machine-readable file also contains diagnostic proposals for forced-rank analysis. Those proposals cannot count as unconditional answers.

## Occupied archive windows

One virtual replay for each of 25 UTC bins with a released passage. The other 263 bins are unobserved. No recorder position is inferred.

| Trial | Site / day | Elig. | Try / drop | Outcome | Error | Area | Sets | Wait | CPU |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A01 | S1 / B1 | 1 | 1 / 0 | Too broad | — | 8.58 | 1 | 45.0 | 22.2 |
| A02 | S2 / B1 | 2 | 2 / 0 | Outside | 221 | 0.25 | 1 | 45.0 | 35.8 |
| A03 | S3 / B2 | 1 | 1 / 0 | Accepted | 806 | 3.56 | 1 | 45.0 | 20.9 |
| A04 | S4 / B2 | 1 | 1 / 0 | Alternatives | — | 15.56 | 2 | 45.0 | 18.6 |
| A05 | S1 / B3 | 1 | 1 / 0 | Too broad | — | 10.06 | 1 | 45.0 | 22.7 |
| A06 | S2 / B3 | 1 | 1 / 0 | Too broad | — | 8.48 | 1 | 45.0 | 20.8 |
| A07 | S3 / B3 | 1 | 1 / 0 | Alternatives | — | 18.52 | 2 | 45.0 | 21.0 |
| A08 | S4 / B4 | 2 | 2 / 0 | Accepted | 236 | 0.83 | 2 | 45.0 | 37.8 |
| A09 | S1 / B5 | 2 | 2 / 0 | Accepted | 449 | 1.66 | 1 | 45.0 | 33.4 |
| A10 | S2 / B5 | 1 | 1 / 0 | Alternatives | — | 39.08 | 2 | 45.0 | 20.8 |
| A11 | S3 / B5 | 1 | 1 / 0 | Alternatives | — | 55.20 | 2 | 45.0 | 22.0 |
| A12 | S4 / B5 | 1 | 1 / 0 | Too broad | — | 18.94 | 1 | 45.0 | 22.6 |
| A13 | S1 / B5 | 0 | 0 / 0 | No pass | — | — | 0 | 45.0 | 0.1 |
| A14 | S2 / B5 | 1 | 1 / 0 | Too broad | — | 11.88 | 1 | 45.0 | 20.8 |
| A15 | S3 / B5 | 1 | 1 / 0 | Alternatives | — | 25.62 | 2 | 45.0 | 22.8 |
| A16 | S4 / B5 | 1 | 1 / 0 | Too broad | — | 14.89 | 1 | 45.0 | 19.5 |
| A17 | S1 / B6 | 1 | 1 / 0 | Alternatives | — | 28.03 | 2 | 45.0 | 20.4 |
| A18 | S2 / B6 | 2 | 2 / 0 | Outside | 1,850 | 0.91 | 1 | 45.0 | 37.5 |
| A19 | S3 / B6 | 2 | 2 / 0 | Accepted | 421 | 0.97 | 1 | 45.0 | 38.6 |
| A20 | S4 / B6 | 0 | 0 / 0 | No pass | — | — | 0 | 45.0 | 0.1 |
| A21 | S1 / B6 | 1 | 1 / 0 | Too broad | — | 12.30 | 1 | 45.0 | 20.4 |
| A22 | S2 / B6 | 1 | 1 / 0 | Alternatives | — | 25.25 | 2 | 45.0 | 20.2 |
| A23 | S3 / B6 | 0 | 0 / 0 | No pass | — | — | 0 | 45.0 | 0.1 |
| A24 | S4 / B6 | 3 | 3 / 0 | Accepted | 457 | 0.56 | 1 | 38.7 | 53.7 |
| A25 | S1 / B6 | 2 | 2 / 0 | Accepted | 320 | 0.89 | 1 | 45.0 | 37.9 |

Six-second delay, uncertainty rule and full curve. Error in metres is shown only for an accepted answer. Area is the nominal 90% region in km², including proposals withheld as ambiguous. Sets counts connected regions. Wait is in minutes and CPU in milliseconds. Outside denotes an accepted answer whose region excluded truth.

An attempt consumes one slot even if discarded. No pass means no eligible opportunity. No signal means no usable measurement. Trial codes refer only to simulated sessions. All policies, delays and corrupted variants are retained in the accompanying machine-readable ledgers.

## Published-curve checks  01–20

Z codes identify the same plots in both documents. All curve and flight-profile calculations use the supplied references.

| Code | Pts | V, % | R, % | Fit | Gap | Rank | Rivals | Hit | Swap | Omit |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Z01 | 184 | 4.5 | 11.6 | 8.70 | 10.87 | 2 | 11 | — | — | yes |
| Z02 | 358 | 12.3 | 41.2 | 5.78 | 6.27 | 8 | 35 | — | yes | yes |
| Z03 | 107 | 4.9 | 19.4 | 2.12 | 2.25 | 1 | 28 | yes | yes | yes |
| Z04 | 123 | 26.5 | 50.9 | 3.49 | 4.91 | 9 | 35 | — | yes | yes |
| Z05 | 147 | 7.1 | 2.2 | 10.17 | 19.60 | 1 | 0 | yes | — | — |
| Z06 | 108 | 0.5 | 2.3 | 0.76 | 0.44 | 1 | 7 | yes | yes | yes |
| Z07 | 170 | 20.0 | 9.1 | 7.36 | 9.83 | 5 | 2 | — | — | yes |
| Z08 | 340 | 13.7 | 31.9 | 1.88 | 2.57 | 4 | 33 | — | yes | yes |
| Z09 | 440 | 1.9 | 17.8 | 1.61 | 4.76 | 4 | 37 | — | yes | yes |
| Z10 | 403 | 0.5 | 1.6 | 2.70 | 0.51 | 1 | 32 | yes | yes | yes |
| Z11 | 217 | 6.5 | 10.4 | 2.29 | 5.39 | 10 | 36 | — | yes | yes |
| Z12 | 272 | 2.0 | 55.3 | 2.21 | 2.19 | 2 | 37 | — | yes | yes |
| Z13 | 244 | 2.6 | 10.8 | 2.70 | 3.91 | 1 | 37 | yes | yes | yes |
| Z14 | 309 | 5.6 | 8.7 | 4.12 | 2.72 | 2 | 37 | — | yes | yes |
| Z15 | 514 | 29.8 | 94.4 | 2.01 | 1.59 | 1 | 35 | yes | yes | yes |
| Z16 | 642 | 10.6 | 52.2 | 16.55 | 25.51 | 1 | 3 | yes | — | yes |
| Z17 | 130 | 25.7 | 60.2 | 4.30 | 6.22 | 1 | 0 | yes | — | — |
| Z18 | 276 | 15.8 | 33.6 | 2.52 | 3.63 | 1 | 36 | yes | yes | yes |
| Z19 | 235 | 3.9 | 11.1 | 2.57 | 2.64 | 2 | 29 | — | yes | yes |
| Z20 | 608 | 2.9 | 4.4 | 1.42 | 1.31 | 1 | 36 | yes | yes | yes |

Pts is the number of recovered frequency samples. V and R are absolute percentage errors against flight measurements. Fit and Gap give RMS in hertz for the propagation-aware model on all points and on the withheld middle fifth, respectively.

Rank and Rivals refer to the central 24-second comparison. Rivals counts additional candidates passing the rule. Hit requires the correct candidate to rank first and pass. Swap and Omit are false acceptances. A dash in a flag column means no.

> **All exclusions remain visible**
>
> Neither the complete fit nor the internal interpolation exercise lost a case. The time-shift control had no supported profiles, so its zero false answers carry little weight. Per-case losses, support, offsets and strict decisions are available in the public result tables.

## Published-curve checks  21–40

Z codes identify the same plots in both documents. All curve and flight-profile calculations use the supplied references.

| Code | Pts | V, % | R, % | Fit | Gap | Rank | Rivals | Hit | Swap | Omit |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Z21 | 381 | 6.3 | 26.4 | 2.62 | 3.05 | 5 | 36 | — | yes | yes |
| Z22 | 360 | 3.2 | 7.9 | 1.35 | 1.72 | 1 | 30 | yes | — | yes |
| Z23 | 476 | 1.4 | 6.3 | 1.69 | 1.50 | 1 | 37 | yes | yes | yes |
| Z24 | 485 | 12.4 | 27.8 | 3.16 | 5.49 | 1 | 37 | yes | yes | yes |
| Z25 | 553 | 4.4 | 8.1 | 6.55 | 4.70 | 1 | 37 | yes | yes | yes |
| Z26 | 322 | 24.8 | 61.7 | 2.44 | 2.89 | 9 | 36 | — | yes | yes |
| Z27 | 582 | 0.8 | 3.1 | 4.97 | 11.91 | 13 | 35 | — | yes | yes |
| Z28 | 322 | 3.4 | 21.7 | 3.67 | 3.63 | 9 | 36 | — | yes | yes |
| Z29 | 341 | 1.5 | 1.9 | 2.86 | 3.49 | 3 | 11 | — | — | yes |
| Z30 | 295 | 25.8 | 21.4 | 2.34 | 3.16 | 30 | 37 | — | yes | yes |
| Z31 | 451 | 2.1 | 4.0 | 3.14 | 2.66 | 2 | 37 | — | yes | yes |
| Z32 | 365 | 34.3 | 81.6 | 4.26 | 2.09 | 4 | 33 | — | yes | yes |
| Z33 | 346 | 6.5 | 16.6 | 1.98 | 1.62 | 1 | 37 | yes | yes | yes |
| Z34 | 306 | 19.9 | 53.6 | 1.99 | 1.74 | 1 | 37 | yes | yes | yes |
| Z35 | 419 | 12.2 | 34.0 | 9.41 | 26.09 | 14 | 37 | — | yes | yes |
| Z36 | 541 | 6.9 | 29.4 | 4.19 | 9.55 | 9 | 37 | — | yes | yes |
| Z37 | 748 | 3.5 | 14.7 | 3.77 | 4.76 | 8 | 36 | — | yes | yes |
| Z38 | 531 | 0.1 | 4.5 | 2.10 | 3.05 | 1 | 27 | yes | yes | yes |
| Z39 | 269 | 14.5 | 29.5 | 3.25 | 3.49 | 3 | 36 | — | yes | yes |
| Z40 | 429 | 1.5 | 15.8 | 3.23 | 2.41 | 6 | 36 | — | — | yes |

Pts is the number of recovered frequency samples. V and R are absolute percentage errors against flight measurements. Fit and Gap give RMS in hertz for the propagation-aware model on all points and on the withheld middle fifth, respectively.

Rank and Rivals refer to the central 24-second comparison. Rivals counts additional candidates passing the rule. Hit requires the correct candidate to rank first and pass. Swap and Omit are false acceptances. A dash in a flag column means no.

| Day group | Curves | Hits | Swap calls | Omit calls | Strict hits | Strict omit |
| --- | --- | --- | --- | --- | --- | --- |
| B1 | 3 | 1 | 2 | 3 | 0 | 0 |
| B2 | 2 | 1 | 1 | 1 | 0 | 0 |
| B3 | 3 | 1 | 2 | 3 | 0 | 0 |
| B4 | 3 | 1 | 3 | 3 | 1 | 1 |
| B5 | 11 | 7 | 8 | 10 | 0 | 0 |
| B6 | 18 | 6 | 16 | 18 | 0 | 0 |

## Short horizon · independent traffic

Each of 32 UTC windows contains archived traffic or an explicitly retained absence of eligible traffic. Sound and listeners are simulated.

| Trial | Site / day | Elig. | Try / drop | Outcome | Error | Area | Sets | Wait | CPU |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| G01 | S1 / B1 | 15 | 3 / 3 | No signal | — | — | 0 | 8.5 | 2.1 |
| G02 | S2 / B1 | 16 | 3 / 2 | Too broad | — | 23.69 | 1 | 6.1 | 20.5 |
| G03 | S3 / B1 | 11 | 3 / 3 | No signal | — | — | 0 | 7.2 | 1.7 |
| G04 | S4 / B1 | 10 | 3 / 3 | No signal | — | — | 0 | 12.1 | 2.4 |
| G05 | S1 / B1 | 18 | 3 / 3 | No signal | — | — | 0 | 9.1 | 1.6 |
| G06 | S2 / B1 | 17 | 3 / 2 | Alternatives | — | 42.80 | 2 | 20.4 | 18.5 |
| G07 | S3 / B1 | 9 | 3 / 3 | No signal | — | — | 0 | 12.0 | 1.7 |
| G08 | S4 / B1 | 12 | 3 / 2 | Alternatives | — | 84.75 | 2 | 8.5 | 25.1 |
| G09 | S1 / B1 | 9 | 3 / 3 | No signal | — | — | 0 | 8.4 | 1.6 |
| G10 | S2 / B1 | 12 | 3 / 3 | No signal | — | — | 0 | 10.1 | 2.7 |
| G11 | S3 / B1 | 8 | 3 / 3 | No signal | — | — | 0 | 10.5 | 2.5 |
| G12 | S4 / B1 | 4 | 3 / 2 | Alternatives | — | 87.66 | 2 | 33.8 | 23.4 |
| G13 | S1 / B1 | 0 | 0 / 0 | No pass | — | — | 0 | 45.0 | 0.2 |
| G14 | S2 / B1 | 3 | 3 / 3 | No signal | — | — | 0 | 43.4 | 1.0 |
| G15 | S3 / B1 | 4 | 3 / 3 | No signal | — | — | 0 | 14.2 | 1.0 |
| G16 | S4 / B1 | 1 | 1 / 1 | No signal | — | — | 0 | 45.0 | 1.0 |
| G17 | S1 / B1 | 1 | 1 / 1 | No signal | — | — | 0 | 45.0 | 0.9 |
| G18 | S2 / B1 | 0 | 0 / 0 | No pass | — | — | 0 | 45.0 | 0.3 |
| G19 | S3 / B1 | 3 | 2 / 2 | No signal | — | — | 0 | 45.0 | 1.9 |
| G20 | S4 / B1 | 14 | 3 / 3 | No signal | — | — | 0 | 11.6 | 0.9 |
| G21 | S1 / B1 | 7 | 3 / 2 | Too broad | — | 50.95 | 1 | 10.5 | 20.6 |
| G22 | S2 / B1 | 6 | 3 / 3 | No signal | — | — | 0 | 32.5 | 1.2 |
| G23 | S3 / B1 | 13 | 3 / 3 | No signal | — | — | 0 | 13.3 | 1.3 |
| G24 | S4 / B1 | 12 | 3 / 2 | Too broad | — | 43.84 | 1 | 9.8 | 17.6 |
| G25 | S1 / B1 | 10 | 3 / 3 | No signal | — | — | 0 | 17.4 | 1.8 |
| G26 | S2 / B1 | 20 | 3 / 3 | No signal | — | — | 0 | 7.9 | 2.0 |
| G27 | S3 / B1 | 16 | 3 / 3 | No signal | — | — | 0 | 12.0 | 1.4 |
| G28 | S4 / B1 | 15 | 3 / 2 | Alternatives | — | 113.34 | 2 | 14.3 | 22.0 |
| G29 | S1 / B1 | 18 | 3 / 3 | No signal | — | — | 0 | 8.5 | 1.5 |
| G30 | S2 / B1 | 15 | 3 / 3 | No signal | — | — | 0 | 12.7 | 2.0 |
| G31 | S3 / B1 | 18 | 3 / 3 | No signal | — | — | 0 | 13.4 | 1.7 |
| G32 | S4 / B1 | 24 | 3 / 2 | Alternatives | — | 81.47 | 2 | 4.8 | 19.3 |

Six-second delay, uncertainty rule and full curve. Error in metres is shown only for an accepted answer. Area is the nominal 90% region in km², including proposals withheld as ambiguous. Sets counts connected regions. Wait is in minutes and CPU in milliseconds. Outside denotes an accepted answer whose region excluded truth.

An attempt consumes one slot even if discarded. No pass means no eligible opportunity. No signal means no usable measurement. Trial codes refer only to simulated sessions. All policies, delays and corrupted variants are retained in the accompanying machine-readable ledgers.

## Long horizon · independent traffic

Each of 32 UTC windows contains archived traffic or an explicitly retained absence of eligible traffic. Sound and listeners are simulated.

| Trial | Site / day | Elig. | Try / drop | Outcome | Error | Area | Sets | Wait | CPU |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| G01 | S1 / B1 | 20 | 3 / 3 | No signal | — | — | 0 | 15.2 | 3.1 |
| G02 | S2 / B1 | 19 | 3 / 3 | No signal | — | — | 0 | 11.2 | 1.8 |
| G03 | S3 / B1 | 16 | 3 / 3 | No signal | — | — | 0 | 16.5 | 2.2 |
| G04 | S4 / B1 | 18 | 3 / 3 | No signal | — | — | 0 | 11.7 | 2.8 |
| G05 | S1 / B1 | 30 | 3 / 3 | No signal | — | — | 0 | 13.2 | 4.3 |
| G06 | S2 / B1 | 27 | 3 / 3 | No signal | — | — | 0 | 10.2 | 3.3 |
| G07 | S3 / B1 | 28 | 3 / 3 | No signal | — | — | 0 | 12.4 | 2.2 |
| G08 | S4 / B1 | 21 | 3 / 3 | No signal | — | — | 0 | 14.5 | 1.8 |
| G09 | S1 / B1 | 20 | 3 / 3 | No signal | — | — | 0 | 12.8 | 2.9 |
| G10 | S2 / B1 | 18 | 3 / 3 | No signal | — | — | 0 | 11.5 | 2.9 |
| G11 | S3 / B1 | 9 | 3 / 3 | No signal | — | — | 0 | 14.4 | 1.8 |
| G12 | S4 / B1 | 6 | 3 / 3 | No signal | — | — | 0 | 25.3 | 2.4 |
| G13 | S1 / B1 | 2 | 2 / 2 | No signal | — | — | 0 | 45.0 | 0.8 |
| G14 | S2 / B1 | 3 | 3 / 3 | No signal | — | — | 0 | 35.4 | 0.9 |
| G15 | S3 / B1 | 2 | 2 / 2 | No signal | — | — | 0 | 45.0 | 0.9 |
| G16 | S4 / B1 | 1 | 1 / 1 | No signal | — | — | 0 | 45.0 | 1.0 |
| G17 | S1 / B1 | 2 | 2 / 2 | No signal | — | — | 0 | 45.0 | 1.0 |
| G18 | S2 / B1 | 1 | 1 / 1 | No signal | — | — | 0 | 45.0 | 0.5 |
| G19 | S3 / B1 | 8 | 3 / 3 | No signal | — | — | 0 | 25.9 | 1.5 |
| G20 | S4 / B1 | 16 | 3 / 3 | No signal | — | — | 0 | 14.7 | 2.3 |
| G21 | S1 / B1 | 15 | 3 / 3 | No signal | — | — | 0 | 21.2 | 3.2 |
| G22 | S2 / B1 | 19 | 3 / 3 | No signal | — | — | 0 | 16.0 | 1.5 |
| G23 | S3 / B1 | 28 | 3 / 3 | No signal | — | — | 0 | 13.9 | 2.5 |
| G24 | S4 / B1 | 27 | 3 / 3 | No signal | — | — | 0 | 11.4 | 3.0 |
| G25 | S1 / B1 | 32 | 3 / 3 | No signal | — | — | 0 | 11.8 | 4.2 |
| G26 | S2 / B1 | 31 | 3 / 3 | No signal | — | — | 0 | 12.4 | 2.9 |
| G27 | S3 / B1 | 27 | 3 / 3 | No signal | — | — | 0 | 11.4 | 3.7 |
| G28 | S4 / B1 | 29 | 3 / 3 | No signal | — | — | 0 | 11.9 | 3.1 |
| G29 | S1 / B1 | 27 | 3 / 3 | No signal | — | — | 0 | 12.2 | 1.9 |
| G30 | S2 / B1 | 30 | 3 / 3 | No signal | — | — | 0 | 11.1 | 1.5 |
| G31 | S3 / B1 | 32 | 3 / 3 | No signal | — | — | 0 | 11.5 | 4.4 |
| G32 | S4 / B1 | 23 | 3 / 3 | No signal | — | — | 0 | 16.9 | 4.1 |

Six-second delay, uncertainty rule and full curve. Error in metres is shown only for an accepted answer. Area is the nominal 90% region in km², including proposals withheld as ambiguous. Sets counts connected regions. Wait is in minutes and CPU in milliseconds. Outside denotes an accepted answer whose region excluded truth.

An attempt consumes one slot even if discarded. No pass means no eligible opportunity. No signal means no usable measurement. Trial codes refer only to simulated sessions. All policies, delays and corrupted variants are retained in the accompanying machine-readable ledgers.

## Direct waveform ledger

One row per recording. Day codes group passages by the publisher’s UTC day. No waveform, flight identifier or site coordinate appears here.

| Code | Day | All | Cut | Peak | Spec | Calls | Hits | Omit | Mix | Late |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Z01 | B1 | Yes | Yes | 7 | 512 | 0 | 0 | 0 | 0 | 0 |
| Z02 | B1 | Yes | Yes | 0 | 184 | 0 | 0 | 0 | 0 | 0 |
| Z03 | B1 | Yes | Yes | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Z04 | B2 | — | Yes | 123 | 215 | 0 | 0 | 0 | 0 | 0 |
| Z05 | B2 | Yes | — | 26 | 512 | 0 | 0 | 0 | 0 | 0 |
| Z06 | B3 | Yes | Yes | 126 | 512 | 0 | 0 | 0 | 0 | 0 |
| Z07 | B3 | — | — | 224 | 421 | 0 | 0 | 0 | 0 | 0 |
| Z08 | B3 | — | — | 125 | 466 | 0 | 0 | 0 | 0 | 0 |
| Z09 | B4 | Yes | — | 15 | 319 | 0 | 0 | 0 | 0 | 0 |
| Z10 | B4 | Yes | Yes | 156 | 512 | 512 | 512 | 389 | 441 | 0 |
| Z11 | B4 | Yes | Yes | 138 | 65 | 512 | 65 | 499 | 506 | 0 |
| Z12 | B5 | — | Yes | 153 | 264 | 0 | 0 | 0 | 0 | 0 |
| Z13 | B5 | Yes | Yes | 158 | 372 | 0 | 0 | 0 | 0 | 0 |
| Z14 | B5 | Yes | — | 0 | 377 | 0 | 0 | 0 | 0 | 0 |
| Z15 | B5 | — | — | 216 | 453 | 0 | 0 | 0 | 0 | 0 |
| Z16 | B5 | — | Yes | 105 | 423 | 0 | 0 | 0 | 0 | 0 |
| Z17 | B5 | Yes | Yes | 149 | 452 | 0 | 0 | 0 | 0 | 0 |
| Z18 | B5 | Yes | — | 205 | 346 | 0 | 0 | 0 | 0 | 0 |
| Z19 | B5 | — | Yes | 1 | 448 | 0 | 0 | 0 | 0 | 0 |
| Z20 | B5 | — | Yes | 0 | 369 | 0 | 0 | 0 | 0 | 0 |
| Z21 | B5 | — | Yes | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Z22 | B5 | Yes | Yes | 151 | 0 | 0 | 0 | 0 | 0 | 0 |
| Z23 | B6 | — | Yes | 167 | 512 | 0 | 0 | 0 | 0 | 0 |
| Z24 | B6 | — | Yes | 266 | 273 | 0 | 0 | 0 | 0 | 0 |
| Z25 | B6 | Yes | Yes | 124 | 463 | 0 | 0 | 0 | 0 | 0 |
| Z26 | B6 | — | Yes | 131 | 146 | 0 | 0 | 0 | 0 | 0 |
| Z27 | B6 | Yes | — | 328 | 249 | 0 | 0 | 0 | 0 | 0 |
| Z28 | B6 | — | — | 512 | 109 | 0 | 0 | 0 | 0 | 0 |
| Z29 | B6 | Yes | Yes | 16 | 0 | 0 | 0 | 0 | 0 | 0 |
| Z30 | B6 | — | — | 118 | 12 | 0 | 0 | 0 | 0 | 0 |
| Z31 | B6 | Yes | Yes | 17 | 512 | 0 | 0 | 0 | 0 | 0 |
| Z32 | B6 | Yes | Yes | 58 | 407 | 0 | 0 | 0 | 0 | 0 |
| Z33 | B6 | Yes | — | 0 | 512 | 0 | 0 | 0 | 0 | 0 |
| Z34 | B6 | Yes | Yes | 121 | 94 | 0 | 0 | 0 | 0 | 0 |
| Z35 | B6 | — | — | 0 | 150 | 0 | 0 | 0 | 0 | 0 |
| Z36 | B6 | Yes | Yes | 114 | 191 | 0 | 0 | 0 | 0 | 0 |
| Z37 | B6 | — | — | 0 | 374 | 0 | 0 | 0 | 0 | 0 |
| Z38 | B6 | Yes | Yes | 2 | 512 | 0 | 0 | 0 | 0 | 0 |
| Z39 | B6 | — | — | 128 | 329 | 0 | 0 | 0 | 0 | 0 |
| Z40 | B6 | Yes | — | 0 | 205 | 0 | 0 | 0 | 0 | 0 |

All and Cut indicate detector success on the full recording and its central 24 seconds. Peak and Spec count correct forced rankings at ±30 s. Calls and Hits count spectral acceptances and correct acceptances. Omit, Mix and Late count false answers. Each recording enters 512 rankings per condition.

All denominators, exact-clock controls and per-day totals are in results/waveforms.json. With the time shifted by two hours, unsupported comparisons abstain. A dash denotes a detector miss.

## What the first sound suggestion captures

This engineering check of the 2.0 interface uses the same 40 selected recordings as Appendix H. It measures the extracted pitch, with no search for a listener or a flight.

We developed the detector on five UTC days (22 recordings) and froze its rules before replaying the sixth day (18 recordings). Earlier experiments had already used this corpus. The last day tests the implementation on different files within this study. It cannot establish performance on a new population.

### A fixed cut and a scan of the whole file

For each file, compare the centre 36 seconds with the first ranked suggestion from the full recording. The scan steps by 12 seconds and requires a falling tonal contour in at least a third of the frames. It ranks windows without seeing any reference labels, trajectories or recording times.

| Files | Method | N | Proposed | Shape | Pitch | Reverse | Phase |
| --- | --- | --- | --- | --- | --- | --- | --- |
| All | 1.3 centre | 40 | 36 | 32 | 6 | 3 | 0 |
| All | 2.0 centre | 40 | 37 | 36 | 9 | 0 | 0 |
| All | 2.0 scan | 40 | 39 | 39 | 9 | 1 | 0 |
| Day 6 | 1.3 centre | 18 | 17 | 16 | 3 | 1 | 0 |
| Day 6 | 2.0 centre | 18 | 16 | 15 | 3 | 0 | 0 |
| Day 6 | 2.0 scan | 18 | 18 | 18 | 3 | 1 | 0 |

A proposal is a window to review. Shape and Pitch count agreements with the manual trace. Reverse and Phase count false proposals after reversing or randomizing the phase of each waveform. Each method uses all N files, including abstentions.

### How much does the frequency scale matter?

Require 24 or more overlapping points spanning at least 12 seconds. A match requires at least 70% of those points to agree within 3%. For Shape, remove the median log-frequency difference once per clip. For Pitch, keep absolute hertz. The two tests use the same frame times, with no temporal shift.

| Condition | Rate |
| --- | --- |
| Scaled contour | 97.5% |
| Absolute pitch | 22.5% |

> **A similar shape can come from another harmonic**
>
> The full scan recovered more shapes on the reserved day, but also proposed one reversed recording. None of these counts measures correct locations, correct start times or the false alarm rate per hour of unselected ambient sound.

[Signal protocol and anonymous decisions](https://github.com/nazeeh111/Skyharmonic/blob/main/docs/recording-check.md)

## How the window affects a match

All receivers and sounds here are virtual. The candidate flights come from the archived day of 15 December 2026. These are engineering checks, separate from the selection policies in the main study.

Use four UTC hours at each of four public airports. Ten windows admit a source within 8 km. The other six contain a steady tone and noise. Compare a fixed 36 s clip, an assisted cut near the same aircraft’s closest approach, and the first automatic suggestion from 180 s containing the original samples.

| ID | Tone | Fixed | Assisted | Automatic | Assist km² | Auto km² |
| --- | --- | --- | --- | --- | --- | --- |
| V01 | Yes | Signal | Inside | Inside | 0.10 | 0.10 |
| V02 | Yes | Signal | Signal | Signal | — | — |
| V03 | No | Signal | Signal | Signal | — | — |
| V04 | Yes | Signal | Fit | Fit | — | — |
| V05 | Yes | Signal | Signal | Fit | — | — |
| V06 | No | Signal | Signal | Signal | — | — |
| V07 | No | Signal | Signal | Signal | — | — |
| V08 | Yes | Signal | Signal | Signal | — | — |
| V09 | No | Signal | Signal | Signal | — | — |
| V10 | Yes | Signal | Fit | Signal | — | — |
| V11 | Yes | Fit | Fit | Fit | — | — |
| V12 | Yes | Signal | Signal | Inside | — | 0.39 |
| V13 | Yes | Signal | Signal | Signal | — | — |
| V14 | No | Signal | Signal | Signal | — | — |
| V15 | Yes | Signal | Signal | Signal | — | — |
| V16 | No | Signal | Signal | Signal | — | — |

Signal indicates no qualifying contour or no suggested cut. Fit indicates a failed trajectory test. Inside requires that the source survives, both marginal sets contain truth and the true cell and second have shared support. Miss fails a position or time check. Other retains only unrelated paths. Areas summarize 90% of model weight.

### Controls and coverage

| Window choice | Answers / inside | Missing path | Wrong time | Swapped |
| --- | --- | --- | --- | --- |
| Fixed | 0 / 0 | 0 / 1 | 0 / 1 | 0 / 1 |
| Assisted | 1 / 1 | 0 / 4 | 0 / 4 | 0 / 4 |
| Automatic | 2 / 2 | 0 / 5 | 0 / 5 | 0 / 5 |

Each row uses 16 windows. The last three columns give false answers / attempted trajectory comparisons. Missing path applies to ten source windows. No proposal or no available paths can prevent a comparison. The assisted cut uses information unavailable in a blind trial. Automatic selection sees sound only.

[Virtual timing protocol, limitations and individual decisions](https://github.com/nazeeh111/Skyharmonic/blob/main/docs/traffic-check.md)

## A false match can survive a good fit

The first scoring rule accepted an unrelated flight in each of two assisted examples after the generating flight was removed. Both also gave false answers with a two-hour shift and a cyclic swap.

We added a smooth alternative that does not use flight information. Fit a cubic in log pitch to the measured frames. Require the trajectory to reduce the root mean square error by at least 25% against this alternative as well as the earlier sweep controls. The original 16 windows are now development data.

| Timing | Fit rule | Answers | Top | Missing | Late | Swap |
| --- | --- | --- | --- | --- | --- | --- |
| Assisted | First | 2 | 0 | 2 / 4 | 2 / 4 | 2 / 4 |
| Assisted | Revised | 1 | 1 | 0 / 4 | 0 / 4 | 0 / 4 |
| Automatic | First | 3 | 1 | 2 / 5 | 2 / 5 | 1 / 5 |
| Automatic | Revised | 2 | 2 | 0 / 5 | 0 / 5 | 0 / 5 |

Each row uses 16 windows. Top counts the times the source ranked first. Missing, Late and Swap show false answers / attempted comparisons after removing the source, shifting the clock or swapping sounds. The failures that motivated the revision cannot independently validate it.

### Eight additional virtual windows

At two new hours on the same day, place a virtual receiver 500 m horizontally from a qualifying report. Select on geometry before generating the tone. Keep the window even when no such report exists. Each row lists the airport, UTC hour, presence of a source, decision and any false control answers.

| ID | Place | Hour | Tone | Result | km² | Span (s) | False controls |
| --- | --- | --- | --- | --- | --- | --- | --- |
| T01 | ORD | 04 | Yes | Fit | — | — | - |
| T02 | ORD | 16 | Yes | Inside | 4.49 | 20 | - |
| T03 | ATL | 04 | No | Signal | — | — | - |
| T04 | ATL | 16 | Yes | Inside | 0.29 | 0 | - |
| T05 | AMS | 04 | No | Signal | — | — | - |
| T06 | AMS | 16 | Yes | Inside | 0.20 | 0 | - |
| T07 | DXB | 04 | No | Signal | — | — | - |
| T08 | DXB | 16 | Yes | Inside | 0.68 | 1 | - |

Span is the difference between clock quantiles. Omit, Late and Swap gave 0 / 5, 0 / 5, 0 / 4 false answers / attempted comparisons respectively. All answers occurred at 16 UTC on the same archive day. The favourable geometries limit generalization.

> **Field evidence remains open**
>
> No prospective recordings, new field sites or blind trials enter these tables. A model cell can contain the simulated receiver even when an unrelated path is ranked first.

## Can a flight predict missing sound?

A tone can fit a flight and still be predictable without one. We used the same 40 recordings and known references, with no search for a recorder.

Take the middle 24 seconds of each file. Hide its middle eight seconds. Discard another quarter second at each boundary so that no Fourier window crosses the split. Fit a source tone and a recorder offset on the outer samples. Predict the missing pitch from the supplied trajectory. Independently fit a cubic in log frequency to the same measured outer points.

### How often did the flight beat the cubic?

| Clock | Ahead | No lead | Weak | Signal | Track | Reverse | Swap |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Exact UTC | 2 | 26 | 1 | 7 | 4 | 1 | 0 |
| ±30 s | 1 | 26 | 2 | 7 | 4 | 1 | 0 |

Signal and Track count failures before comparison. Weak means less than half the frames supported the flight prediction. Reverse and Swap count leads after reversing the middle or substituting the next recording’s middle. Each row includes all 40 files.

For each of 30 held frames, measure the highest power within 1.5% of the prediction, allowing at least 2 Hz. A hit requires a 6 dB lead over the mean in dB of the two side peaks. Require at least 90% in-band predictions for each curve, hits on half the frames and a lead of 15 percentage points over the cubic.

> **A useful check can still be easy to pass**
>
> Both curves had a median of 30 hits among the 29 comparable clips. At ±30 seconds, the only flight to lead also led after reversal. A fit on this selected material cannot certify a flight or site.

### What the app does differently

In the app, the outer fit searches the allowed area and the available paths. A cut can be chosen after hearing the complete sound. This selection can affect the result. The prediction is fixed before the reveal and does not change the original map.

[Read the prediction protocol and anonymous outcomes](https://github.com/nazeeh111/Skyharmonic/blob/main/docs/prediction-check.md)

## What does the order of pitch add?

A different harmonic can have the same shape. We compared several moving tones with a single ordered trace under the original five-way partitions.

For the multi-tone score, retain up to eight peaks per frame. Divide each frequency by the predicted Doppler ratio. Deposit the strength into adjacent log-frequency bins 0.01 units apart and normalize each frame to unit length. Average within each block, with a zero for a missing frame. Choose the clock on the outer dot product. Pool the three pairwise dot products.

### First choices under ±30 seconds of uncertainty

| Condition | Rate |
| --- | --- |
| Earlier spectrum | 59.9% |
| Outer blocks alone | 64.8% |
| Three pairs pooled | 63.6% |
| Middle audio reversed | 63.9% |
| Full trace in order | 68.3% |
| Full trace reversed | 22.1% |

Dashed mark at 20% chance. Reversing only the hidden audio preserves both outer sections. The last control reverses the order and gaps of the complete extracted trace. These interventions answer different questions.

The full-trace score uses all 24 seconds. At each whole-second offset, subtract log Doppler ratio from log measured frequency. Remove the mean and minimize RMS. Require 24 supported measurements and 80% of the trace. A forced ranking can still use a trace that the selective pitch screen rejects.

> **The order mattered more than the hidden middle**
>
> Reversing the middle did not reduce the pooled first-choice rate under clock uncertainty. Reversing the complete trace dropped its rate from 68.3% to 22.1%. The first 22 signals informed the choice of error measure. These are exploratory results on selected recordings.

[Inspect the clock experiment and motion controls](https://github.com/nazeeh111/Skyharmonic/blob/main/docs/clock-design.md)

## Which flight and which second?

A correct first choice and a correct clock must occur together. Count unsupported correct paths as failures even if a tie break selects them.

Give each file one fixed artificial shift drawn uniformly from −30 to +30 seconds. With the paired path supplied, 4 of the 40 clocks initially fell within two seconds of the unperturbed time. After fitting, 27 did. Four had no supported fit. We cannot determine the publisher’s true clock error.

### Results by day at ±30 seconds

| Day | Files | Earlier | Order | Reverse | Time | Both | Accepted |
| --- | --- | --- | --- | --- | --- | --- | --- |
| B1 | 3 | 45.3% | 54.2% | 26.6% | 1 | 20.9% | 1 |
| B2 | 2 | 71.0% | 67.0% | 84.9% | 2 | 67.0% | 0 |
| B3 | 3 | 91.1% | 83.3% | 48.6% | 3 | 83.3% | 0 |
| B4 | 3 | 58.3% | 71.5% | 23.7% | 2 | 45.6% | 2 |
| B5 | 11 | 62.2% | 77.4% | 13.5% | 7 | 61.9% | 0 |
| B6 | 18 | 54.8% | 62.2% | 14.9% | 12 | 52.6% | 0 |
| All | 40 | 59.9% | 68.3% | 22.1% | 27 | 55.3% | 3 |

Earlier uses the previous spectral search. Order and Reverse use the full trace. Time counts files within two seconds at the given path. Both requires the right path and a clock within two seconds. Accepted counts distinct recordings with a strict answer. The last day was scored after the engineering choices.

### When a method may decline

| Clock | Files | Answers | Correct | Omit | Swap | Late |
| --- | --- | --- | --- | --- | --- | --- |
| Exact UTC | 2 | 572 | 512 | 60 | 64 | 0 |
| ±30 s | 3 | 608 | 512 | 96 | 121 | 0 |

Require a screened signal and a unique score above all non-pairs outside the signal day. Each condition has 20,480 choices, reusing 40 signals in 512 partitions. The two-hour control has 13,185 choices with flight support. Omit and Swap count answers to negative controls.

> **One recording supplied every correct strict answer**
>
> With ±30 seconds the ordered trace won 68.3% of forced choices. Only 55.3% also recovered time within two seconds. All 512 correct strict answers came from Z10. Two other recordings supplied 96 false answers. No location accuracy or prospective field result is implied.

[Inspect the per-recording clock outcomes](https://github.com/nazeeh111/Skyharmonic/blob/main/docs/clock-check.md)

## Why place and time belong together

A plausible place and a plausible start time can be incompatible. In this simulated flyover the feasible places move east as the assumed start moves later.

Generated flyover. 86 cells by 57 whole seconds. Independent weights fill 4,902 pairs. Joint weights fill 238 pairs along a narrow diagonal.

Each row is the same shaded cell on both sides, ordered from east to west. Columns are start offsets in seconds. Darker marks carry more weight within each panel. Blank cells have none.

The 86 shaded cells and 57 whole seconds suggest 4,902 combinations. Only 238 have weight. Together they hold 86.1% of the fit. The sum uses all nine samples per cell and preserves the clock shared by the passes.

### How much of the fitted grid does each list retain?

Rank every cell and second by its joint weight or by multiplying the separate map and time weights. In each order, take whole tie groups until their original joint weight reaches at least 90%. Score inclusion of the generated cell and second separately.

| Cases | Passes | Fit | Supported | Mass | Joint | Product | Hits J / P |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 101–112 | 1 | 12 | 5.0% | 83.0% | 240.5 | 4,918.0 | 11 / 12 |
| 101–112 | 2 | 12 | 47.2% | 100.0% | 3.5 | 6.5 | 12 / 12 |
| 701–712 | 1 | 12 | 4.8% | 83.1% | 239.0 | 5,771.0 | 12 / 12 |
| 701–712 | 2 | 12 | 52.8% | 100.0% | 3.0 | 5.0 | 12 / 12 |

Fit counts answers out of twelve. Supported is the median fraction of displayed combinations with weight. Mass is their median share of the entire fit. Joint and Product are median list lengths over answers. Hits count true pairs with positive support in each list out of twelve.

> **A shorter list can lose the correct pair**
>
> The joint ordering ranks by the quantity used to assess compression. That gives it an advantage by design. The first group was familiar and the second uses the same generator. Neither establishes field accuracy.

[Explore the paired and separate weights](https://nazeeh111.github.io/Skyharmonic/explorer.html#pairs)

## Every generated pair and swap

Each case uses two simulated passes eight minutes apart. The first twelve repeat an earlier test. The next twelve use additional case numbers with the same solver.

| Case | Pairs 1 | Mass 1 | Hits 1 | Pairs 2 | Mass 2 | Hits 2 | Swap |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 101 | 271 / 5,880 | 83.8% | hit / hit | 4 / 12 | 100.0% | hit / hit | Decline |
| 102 | 199 / 3,472 | 83.0% | hit / hit | 3 / 6 | 100.0% | hit / hit | Decline |
| 103 | 223 / 4,480 | 83.0% | miss / hit | 4 / 12 | 91.1% | hit / hit | Decline |
| 104 | 209 / 4,510 | 81.5% | hit / hit | 4 / 12 | 90.4% | hit / hit | Decline |
| 105 | 225 / 5,814 | 83.2% | hit / hit | 4 / 9 | 100.0% | hit / hit | Decline |
| 106 | 321 / 5,992 | 83.6% | hit / hit | 3 / 8 | 91.3% | hit / hit | False fit |
| 107 | 267 / 5,320 | 83.6% | hit / hit | 2 / 2 | 100.0% | hit / hit | Decline |
| 108 | 180 / 4,256 | 82.4% | hit / hit | 1 / 1 | 100.0% | hit / hit | Decline |
| 109 | 299 / 4,730 | 82.0% | hit / hit | 3 / 6 | 100.0% | hit / hit | False fit |
| 110 | 197 / 3,960 | 82.0% | hit / hit | 2 / 4 | 100.0% | hit / hit | Decline |
| 111 | 241 / 4,290 | 81.9% | hit / hit | 4 / 12 | 100.0% | hit / hit | Pass only |
| 112 | 309 / 4,424 | 83.5% | hit / hit | 5 / 6 | 95.4% | hit / hit | Decline |
| 701 | 260 / 4,872 | 84.0% | hit / hit | 5 / 9 | 100.0% | hit / hit | Decline |
| 702 | 373 / 5,992 | 84.2% | hit / hit | 5 / 12 | 96.0% | hit / hit | False fit |
| 703 | 342 / 7,952 | 83.1% | hit / hit | 4 / 6 | 100.0% | hit / hit | Decline |
| 704 | 208 / 4,400 | 81.5% | hit / hit | 4 / 6 | 100.0% | hit / hit | Pass only |
| 705 | 265 / 5,488 | 83.5% | hit / hit | 3 / 6 | 100.0% | hit / hit | Decline |
| 706 | 242 / 5,060 | 81.6% | hit / hit | 7 / 20 | 88.5% | hit / hit | Decline |
| 707 | 214 / 4,902 | 84.9% | hit / hit | 3 / 3 | 100.0% | hit / hit | Pass only |
| 708 | 156 / 3,080 | 81.9% | hit / hit | 1 / 1 | 100.0% | hit / hit | Decline |
| 709 | 186 / 3,520 | 83.4% | hit / hit | 2 / 2 | 100.0% | hit / hit | Decline |
| 710 | 212 / 5,555 | 82.4% | hit / hit | 2 / 4 | 100.0% | hit / hit | Decline |
| 711 | 225 / 5,500 | 81.9% | hit / hit | 5 / 12 | 94.0% | hit / hit | Decline |
| 712 | 287 / 6,608 | 83.0% | hit / hit | 3 / 6 | 93.2% | hit / hit | Decline |

1 uses the first pass. 2 combines both. Pairs gives supported combinations over all displayed combinations. Mass gives their share of model weight. Hits are in Joint / Product order as in Appendix O.

Swap in the next case’s second clip, wrapping within each group. Of 6 individual fits, 3 produced a false joint answer. Pass only means the combined check declined.

Second-pass and joint fits out of 24 were 0 and 0 with the source missing, 0 and 0 after a two-hour shift outside coverage. All 48 sources flew lower than their alternatives. Height alone distinguished them.

> **Case 106 paired with sound from case 107**
>
> Two unrelated clips yielded 0.20 km² and a one-second span. The wrong flight’s predicted band met the 6 dB criterion in all 54 overlapping windows. The smooth curve met it in 26.

[Replay the false match](https://nazeeh111.github.io/Skyharmonic/#swap)
