# When the same pitch can fit more than one time

[Change the allowance in the study](https://nazeeh111.github.io/Skyharmonic/explorer.html#allowance) · [Design](allowance-design.md) · [All 40 outcomes](../results/allowance.json) · [Recount](https://github.com/nazeeh111/Skyharmonic/blob/main/tools/check_allowance.py)

At ±1% variation, 23 of 35 supported flight profiles admit a constructed tone at two starts five or more seconds apart. Only five of the 35 tested recordings actually fit two such starts. A possible ambiguity and an observed one answer different questions.

## What a fit means

At each time, divide the positive measured pitch by the predicted Doppler ratio. Let L and U be the smallest and largest corrected frequencies. With an unknown positive carrier F and relative allowance b, the band must include all samples. This is possible if and only if U/(1+b) ≤ L/(1−b). The least allowance is (U−L)/(U+L) and the corresponding carrier is (U+L)/2.

The test is invariant to the pitch unit and the unknown frequency scale. A single outlier can decide it. The allowance combines source variation, extraction error and path mismatch. It does not estimate how a real engine changes pitch.

For two predicted ratios d and e over the same times, let H be the range of log(d/e). The smallest common allowance under which some pitch sequence can agree with both is tanh(H/4). For a proof, the measured requirement above is tanh(range(log(y/d))/2). The range of a sum is at most the sum of the ranges, so any shared sequence y needs at least tanh(H/4). Taking y proportional to the square root of d times e makes the two ranges exactly equal to H/2 and attains the bound.

The range of a log ratio on positive rays is the classical [Hilbert projective metric](https://ftudisco.github.io/siam-nonlinear-pf-tutorial/ch1/sec2/). See also [Nielsen and Sun](https://proceedings.mlr.press/v221/nielsen23a.html). Bounded-error estimation has a long history, including [Bertsekas and Rhodes](https://web.mit.edu/dimitrib/www/RecursiveStateEstimation.pdf). Here the operational distinction is between constructing a compatible curve and checking the samples actually heard. No historical priority is claimed.

## What changed with duration

The [Pathak, Rakestraw and Singh study](https://arxiv.org/abs/2611.12033) provides the context. We used the same checksum-verified version 1 sound and track files, version 2 timing references, automatic ridge, 24 s central excerpts and artificial clock offsets as in the [earlier clock study](clock-check.md). The supplied receiver position is fixed for each recording. No location search is run on the archive. [Input provenance](waveform-design.md) gives the edition limits.

The first three columns below count constructed ties on nested 32, 64 and 94 frame centres. Each alternative must have full support on the longest span. The measured columns use the original detected pitch samples across 24 s and their own support mask. The second start must be at least five seconds from the supplied reference inside the same jittered ±30 s clock search. Five of 40 recordings lack a supported nominal comparison. Every count in this table is out of 35 testable cases.

| Allowance | Constructed 8 s | 16 s | 24 s | Measured nominal | Measured both |
| --- | ---: | ---: | ---: | ---: | ---: |
| ±0.25% | 20 | 13 | 9 | 0 | 0 |
| ±0.50% | 28 | 17 | 14 | 0 | 0 |
| ±1% | 33 | 27 | 23 | 15 | 5 |
| ±2% | 35 | 33 | 30 | 27 | 20 |
| ±5% | 35 | 35 | 35 | 33 | 31 |

The median constructed requirement rose from 0.1712% to 0.5430% to 0.7102%. Adding observations cannot make a fixed pair easier to satisfy. The nominal measured median was 1.1776%, falling to 1.1086% after removing the single most helpful extreme. That deletion raised inclusion at 1% from 15 to 17. No observation was deleted in scoring. The median for both measured starts was 1.8259%.

## The price of trusting a narrow set

The 512 five-way partitions reuse the same recordings, yielding 20,480 correlated contests. For a decision require a screened signal, one surviving flight, a clock span no wider than four seconds and the original support rules. Use the midpoint as an estimate. It can fall between integer seconds or in a gap. Count a wrong flight or a time error beyond two seconds as wrong. All unreturned decisions are abstentions.

| Rule | Answers | Correct | Wrong | Missing path | Swapped sound | Two hours late | Reversed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ±0.25% | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| ±0.50% | 197 | 0 | 197 | 197 | 225 | 0 | 0 |
| ±1% | 2,846 | 2,346 | 500 | 2,041 | 2,128 | 0 | 0 |
| ±2% | 2,553 | 1,610 | 943 | 1,927 | 1,773 | 0 | 157 |
| ±5% | 49 | 0 | 49 | 364 | 336 | 104 | 741 |
| Other days | 1,474 | 847 | 627 | 1,050 | 1,003 | 296 | 106 |

The last four columns count answers on separate control inputs. Omissions and swaps exclude the source. A two-hour shift left usable paths in 13,185 contests. The other controls retained at least one supported flight in every contest. Reversal changes observation order and gaps while preserving the original screen. It tests direction.

At 1%, the 2,846 answers came from twelve distinct signals. Four contributed wrong answers. There were 415 midpoints without an exact tested sample and 382 answers touched a search boundary. Of the remaining contests, 10,657 had no fits, 6,967 had wider sets or more than one path and 10 were otherwise narrow but failed the signal screen.

## Dependence on day

The rule trained on other days takes their nearest-rank 90th percentile of eligible nominal requirements. A swapped sound keeps the donor's day, jitter and screen. Of 36 signals passing the pitch screen, 31 had nominal support and 28 of those were included by the rule. Inclusion alone does not show the estimate is reliable.

| Day | Signals | Nominal support | Screen and support | Learned allowance | Answers | Correct | Answers after removal | With swap |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| B1 | 3 | 2 | 2 | 2.6191% | 478 | 0 | 79 | 78 |
| B2 | 2 | 2 | 2 | 3.2904% | 404 | 404 | 107 | 123 |
| B3 | 3 | 3 | 3 | 2.6191% | 278 | 278 | 225 | 232 |
| B4 | 3 | 3 | 3 | 3.2904% | 0 | 0 | 41 | 21 |
| B5 | 11 | 8 | 6 | 3.2904% | 230 | 165 | 225 | 201 |
| B6 | 18 | 17 | 15 | 3.2904% | 84 | 0 | 373 | 348 |

## Forced choices on identical support

Among 97,600 recording, flight and second combinations, 86,989 had a finite motion calculation on every detected instant. The stricter factor and sample checks retained 83,971. In 18,432 contests the real path and at least one rival each had support somewhere in the search. In all 20,480 contests, choosing only by support then breaking ties produced 4,171 correct first choices. Expected chance is 4,096. The minimum allowance gave 13,501 first choices and 9,172 joint hits. Reversing the observations gave 4,707 and zero. Root mean square deviation of corrected log pitch gave 13,986 and 11,322. Its joint count also matches the earlier, less restrictive clock comparison here. An actual deployment can abstain.

These numbers support a pitch sensitivity display. The original map estimator remains in place. The repeated contests are neither independent trials nor observations of position error.
