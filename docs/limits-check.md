# A small patch can hide another answer

[Try the pitch control](https://nazeeh111.github.io/Skyharmonic/#limits) · [Compare the 24 scenes](https://nazeeh111.github.io/Skyharmonic/explorer.html#finite) · [Centre design](limits-design.md) · [Follow-up design](enclosure-design.md) · [Centre results](../results/limits.json) · [Finer results](../results/enclosure.json)

A fit means a specific position and clock correction can explain every tracked pitch under a [chosen source allowance](allowance-check.md). In two generated scenes the exact pair fits at ±0.25% while **all 2,248,704 sampled combinations fail**. An empty grid can be a numerical artefact.

## What the app tests

Pick a pass, then choose **Check between centres**. The first pass checks the centres of 4,096 squares, each 312.5 m wide. Each position is paired with 61 whole-second start corrections from −30 to +30 s. The finer search adds eight probes in each square. Any positive example must satisfy all passes at the very same position and time. Each pass can use a different supplied flight and a speed of sound of 333, 340 or 347 m/s. All required measured samples need motion support. No curve is continued across a missing segment.

A separate calculation deliberately overestimates the possible motion factors throughout each square. When even those relaxed pitch ranges cannot fit the data, we can exclude the square for that second under the model. A pair that survives this test but has no sampled fit remains **unresolved**. No probability is assigned to it. A tested fit can be a poor estimate of the planted answer. A relaxed fit cannot establish the existence of a solution.

Both searches are sensitivity checks alongside the original probabilistic map. The calculation does not change its weight, answer or no-match decision. The allowance measures variation after correcting the measured pitch for motion. A narrow set here spans at most 500 m and at most four seconds. Two points over 500 m apart cannot both lie within 250 m of any estimate. The converse need not hold for a set of three points. Sampling alone cannot establish a bound everywhere inside each square or between clock samples.

## Two passes with steady tones

Each row below repeats 24 simulations. The first four counts pertain to the **true position or its containing cell, always at the true second**. Exact uses the planted point and generating paths. Centre uses the cell centre and any supplied paths. Original tests all nine samples on the generating paths. Nine allows either path. Missed counts exact fits without a nine-point witness in the correct cell at that second.

The last four columns describe the entire search. Centre fit counts scenes that have at least one fit at a centre anywhere. Any fit, Unresolved only and Empty partition the 24 scenes under the finer check. The cases are reused development examples. An exact fit is a separate check after solving.

| Allowance | Exact | Centre | Original | Nine | Missed | Centre fit | Any fit | Unresolved only | Empty |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.25% | 2 | 0 | 0 | 0 | 2 | 0 | 0 | 11 | 13 |
| 0.50% | 6 | 0 | 3 | 3 | 3 | 1 | 5 | 6 | 13 |
| 1.00% | 9 | 4 | 8 | 8 | 1 | 8 | 9 | 2 | 13 |
| 2.00% | 10 | 9 | 10 | 10 | 0 | 10 | 10 | 2 | 12 |
| 5.00% | 10 | 10 | 10 | 10 | 0 | 11 | 11 | 8 | 5 |

At ±0.50%, nominal pairs in six scenes fit the planted trajectories. Zero centres capture those pairs. The additional probes restore three, all on the correct paths. Across the whole region, one scene has any centre fit at that allowance. The single fit is in scene 702 and misses the planted pair. The earlier group has three scenes with a finer fit and the later group two. In each group one narrow set misses the planted cell and second.

## Count the pairs, then the failures

The first three numerical columns count coarse cells paired with clock seconds, summed across all scenes. A cell and second count once regardless of how many internal samples fit. The final three columns count **scenes**. A narrow miss is a narrow nine-point result with no witness in the planted cell at the planted second.

| Allowance | Centre pairs | Witnessed pairs | Unresolved pairs | Narrow at centres | Narrow at nine | Narrow misses |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.25% | 0 | 0 | 559 | 0 | 0 | 0 |
| 0.50% | 1 | 9 | 675 | 1 | 5 | 2 |
| 1.00% | 15 | 45 | 953 | 7 | 5 | 1 |
| 2.00% | 73 | 227 | 1,892 | 4 | 0 | 0 |
| 5.00% | 1,801 | 2,944 | 8,700 | 0 | 0 | 0 |

For example, four sets appear narrow at ±2% using only centres. None remains narrow with the extra samples. Adding the second pass never creates a compatible point absent from the first. It can still leave the wrong region. Only the exact injected-position diagnostic knows the answer.

## Negative controls

Each entry is **scenes with any sampled fit / scenes with a narrow sampled fit**, out of 24. Every input passed the ordinary signal screen. All 96 variants are retained. The drift case varies the source by 1.2%. Omission removes the second generating path. The swap replaces the second waveform with the next one in the same group, wrapping at 112 or 712. The two-hour control puts the second tracks outside the window.

| Condition | ±0.25% | ±0.50% | ±1% | ±2% | ±5% |
| --- | ---: | ---: | ---: | ---: | ---: |
| First pass | 12 / 0 | 13 / 0 | 17 / 0 | 18 / 0 | 19 / 0 |
| Two passes | 0 / 0 | 5 / 5 | 9 / 5 | 10 / 0 | 11 / 0 |
| Pitch modulation | 0 / 0 | 0 / 0 | 0 / 0 | 9 / 5 | 11 / 0 |
| Removed flight | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 2 / 1 |
| Swapped sound | 0 / 0 | 0 / 0 | 0 / 0 | 2 / 0 | 10 / 2 |
| Two hours late | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |

At ±5% even a missing flight gives a narrow set in scene 702. Swapped sounds yield narrow sets in scenes 106 and 107. The two-hour control loses path support throughout. Its zero rate alone is weak evidence of discrimination.

## Every generated scene

The three percentages give the smallest displayed allowance at the planted pair, the cell centre and the best of nine in that cell at that second. A dash means no fit through ±5%. The next two counts give witnessed and unresolved cell and second pairs across the whole region at ±0.50% with two passes. All remaining counts use ±5% and count witnessed pairs. The [machine-readable ledger](../results/enclosure.json) retains all five levels and both groups. IDs identify generator seeds.

| ID | Exact | Centre | Nine | Found | Open | First | Both | Drift | Omit | Swap | Late |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 101 | — | — | — | 0 | 0 | 2497 | 0 | 0 | 0 | 30 | 0 |
| 102 | 0.31% | 1.13% | 0.48% | 1 | 45 | 2278 | 105 | 77 | 0 | 0 | 0 |
| 103 | — | — | — | 0 | 0 | 910 | 0 | 0 | 0 | 0 | 0 |
| 104 | 0.76% | 1.34% | 0.62% | 0 | 71 | 1445 | 202 | 113 | 0 | 198 | 0 |
| 105 | — | — | — | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 106 | — | — | — | 0 | 9 | 2748 | 35 | 11 | 0 | 3 | 0 |
| 107 | — | — | — | 0 | 0 | 1972 | 0 | 0 | 0 | 6 | 0 |
| 108 | 0.97% | 0.94% | 0.94% | 0 | 35 | 1249 | 86 | 57 | 0 | 0 | 0 |
| 109 | — | — | — | 0 | 0 | 2680 | 0 | 0 | 0 | 0 | 0 |
| 110 | — | — | — | 0 | 0 | 1933 | 0 | 0 | 0 | 145 | 0 |
| 111 | 0.35% | 0.99% | 0.57% | 1 | 90 | 2250 | 264 | 187 | 0 | 313 | 0 |
| 112 | 0.16% | 0.72% | 0.46% | 3 | 82 | 16275 | 1231 | 792 | 978 | 0 | 0 |
| 701 | 1.26% | 2.28% | 1.20% | 0 | 58 | 1856 | 98 | 70 | 0 | 288 | 0 |
| 702 | 0.21% | 1.33% | 0.44% | 3 | 78 | 3154 | 391 | 246 | 4 | 396 | 0 |
| 703 | — | — | — | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 704 | — | — | — | 0 | 0 | 2502 | 0 | 0 | 0 | 28 | 0 |
| 705 | 0.48% | 1.78% | 1.04% | 0 | 49 | 1910 | 92 | 62 | 0 | 135 | 0 |
| 706 | 0.52% | 1.37% | 0.64% | 1 | 121 | 2562 | 304 | 203 | 0 | 0 | 0 |
| 707 | — | — | — | 0 | 0 | 1345 | 0 | 0 | 0 | 0 | 0 |
| 708 | — | — | — | 0 | 0 | 3337 | 0 | 0 | 0 | 0 | 0 |
| 709 | 0.39% | 0.89% | 0.61% | 0 | 37 | 2382 | 136 | 86 | 0 | 0 | 0 |
| 710 | — | — | — | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 711 | — | — | — | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 712 | — | — | — | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## Reproduction and limits

Run `node tools/limits.cjs` and `node tools/enclosure.cjs` from the source tree. The public recount uses `python3 -S tools/check_evidence.py` and `python3 -S tools/check_enclosure.py`. The finer ledger stores rows of centre, witnessed, relaxed, sample pair, position and clock counts followed by squared diameter in fine lattice units and clock span. Squared diameter uses a step of 312.5/3 m. Each row is checked against the original grid.

An exact 5% equality exposed a one-step rounding error during development. Close cases now compare the represented frequencies with integer arithmetic. The full corrected centre replay reproduced the earlier ledger with SHA-256 `3e44f20a9c2ba56af34ec8e75fdbe4d25d21c3b8071d02951775010512bfba20`. The enclosure tests include shared endpoints, gaps and independent off-grid propagation. An adversarial segment with squared speed one floating-point step below the speed-of-sound threshold exposed a second edge case above the import speed limit. Testing the difference of squares directly restored agreement with the predictor. All 24 rows, 96 variants and seven teaching examples were unchanged after recomputation. Floating-point guard bands are empirical. There is no claim of a formally verified numerical solver or of field accuracy.
