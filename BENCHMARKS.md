# Skyharmonic benchmarks

[Inspect the 40 recordings](https://nazeeh111.github.io/Skyharmonic/explorer.html#benchmarks) · [Try a hidden pass](https://nazeeh111.github.io/Skyharmonic/#unheard) · [Compare two position estimates](https://nazeeh111.github.io/Skyharmonic/#refine) · [Read the manuscript](output/pdf/Skyharmonic.pdf)

**Sound helps distinguish competing flights. A small area can still be wrong.** The recording benchmark supplies the receiver position. The location tests use simulated receivers. There is no measured field accuracy.

## 1. What sound adds at a known receiver

[![Spectrum direction recovered flight and time in 55.51% of comparisons. Omitting one clip reverses its lead over pitch.](docs/assets/benchmarks.png)](https://nazeeh111.github.io/Skyharmonic/explorer.html#benchmarks)

Each recording competes against every group of four other paths and each integer clock error from −30 to +30 seconds. The correct flight is present. The first column requires a supported clock. The second requires a start estimate within two seconds of the injected correction. The uniform baseline makes a single guess before any support test.

| Rule | Paired flight | Also within two seconds |
| --- | ---: | ---: |
| Time support | 21.70% | 1.78% |
| Pitch only | 67.95% | 53.36% |
| Spectrum | 68.65% | 50.51% |
| Spectrum direction | 69.29% | 55.51% |
| Combined peak | 69.32% | 54.65% |
| Combined interval | 68.08% | 54.06% |
| Uniform guess | 20.00% | 1.61% |

- **The denominator matters.** There are 200,692,440 comparisons, generated from 40 selected flyovers on six days. Repetition tests sensitivity to which rivals compete. It adds no independent recordings.
- **One clip can flip the result.** Spectrum direction led pitch by +2.16 percentage points for flight and clock. Drop recording Z01 and pitch leads by 0.23 points. The planned combined interval score improved on only one day.
- **Agreement can mislead.** Even requiring three rules to agree on the same flight and second gave 36,857,337 false answers after removal, 18.37% of sets. The [held-day model](docs/learning-check.md) declined every voluntary comparison. Removing omission training led to 1,576 false answers.

[Every clock and day, including negative controls](docs/tournament-check.md) · [Separate sampled experiment](docs/clock-check.md) · [Published Doppler and AircraftWitness comparisons](docs/archive-results.md) · [Machine-readable ranks](results/tournament.json)

## 2. Where and when in simulation

In 24 new **perturbed straight-flight simulations**, the matcher answered 20 times. On those same 20 answers the local phase estimate moved closer in 15 and farther away in five. Two conditions reuse the same geometry. The other condition, with stable pitch and accurate reports, produced 22 answers. None of these pairs is a field trial.

| Estimator | Median (m) | P90 (m) | Median (s) | P90 (s) | Joint hits |
| --- | ---: | ---: | ---: | ---: | ---: |
| Grid point | 66.88 | 147.85 | 0.39 | 0.791 | 20 / 20 |
| Local pitch | 31.97 | 90.09 | 0.177 | 0.438 | 20 / 20 |
| Local + phase | 34.365 | 88.41 | 0.175 | 0.425 | 20 / 20 |

Errors are conditional on a combined answer. P90 is the empirical 90th percentile. Joint hits require at most 250 m and two seconds of error. The instrument can already meet that joint threshold on all 20 of these answered cases before adjustment. **Five of 24 swapped pairs also produced answers.** The phase step kept the grid's answer and every alternative region intact.

[All 48 cases and 144 controls](docs/refinement-check.md) · [Error ledger](results/refinement.json) · [Fit an example](https://nazeeh111.github.io/Skyharmonic/#refine)

### New flight paths and clock errors

An independent generator adds turns, climb or descent, pitch drift and noisy reports. Sixteen of 24 pairs gave an answer. Their median errors were **103.8 m on the grid, 76.6 m after local fitting and 54.2 m after smoothing the flight paths**. The corresponding 90th percentiles were 476.5, 389.9 and 164.1 m. Smoothing worsened six positions. It did not pass the planned clock-improvement test. Eight of 24 deliberate four-second faults still gave false answers.

[Every turning case and negative control](docs/turning-check.md) · [Try the first case](https://nazeeh111.github.io/Skyharmonic/#turning) · [Change only the clock](https://nazeeh111.github.io/Skyharmonic/#clock-fault)

### Can one recording really predict the other?

Use only the first pass, the available flight paths and the duration of pass two. Freeze every predicted pitch change, then reveal the measurement. On simulated turns, the local model beat the traffic-only forecast on **21 of 23** graded cases. It also won on **21 of 23** unrelated sounds. Only 166 of 391 observed changes fell inside its central 80% band.

A stricter test exchanges two sounds between two forecasts. The totals cancel any fixed advantage for an easier sound or a broadly useful forecast. On 18 scorable cases from 24 new simulations the whole-curve gain chose the correct assignment in **88.24%** of 153 pairs. The interval-by-interval gain achieved **73.20%**. Among 6 disjoint pairs the rates were 83.33% and 83.33%. The large set reuses each sound. Guessing between two assignments gives 50% in expectation. Six first passes had no fit. When all 18 eligible sounds competed for each forecast, whole-curve gain placed the correct one strictly first only 2 times.

[Try every swap](https://nazeeh111.github.io/Skyharmonic/explorer.html#exchange) · [Forecast and clock ledger](docs/unheard-check.md) · [Scoring and case exclusions](docs/specificity-check.md)

### What survives a missing flight or sound?

Forcing a complete assignment changes the question. Whole-curve gain recovered **one of 18** correct links across the newer simulation group. Four wrong links were required in every best assignment under all 289 deletions retaining their endpoints. A three-case cycle shows why even perfect two-way tests can fail.

In the separate 40-recording archive exercise, the spectrum-direction assignment identified the correct path and clock in 698 of 2,196 maximum-budget decisions. Independent ranking made 771 joint hits on those same rows. After deleting the correct flight in 2,440 repeated tests at a 20-answer budget, 1,187 affected recordings received an unavoidable wrong link.

[Match the full set](https://nazeeh111.github.io/Skyharmonic/explorer.html#lineup) · [Alternative assignments](docs/lineup-check.md) · [Fixed-reference deletion tests](docs/roster-check.md)

### How much weight could one answer cover?

A 250 m disk and a two-second tolerance can be checked at every possible centre using nine lattice footprints. On 24 new virtual sites the three-pass estimator answered seven times. The grid point hit both targets in five answers, and both proposed summaries hit in all seven. A mismatched pair still supplied a false three-pass answer with a full score above 90%.

The follow-up used 48 more simulated sessions and changed the recording channel. With echoes, filtering and quantization, 12 three-pass sessions got answers and 36 did not. The grid met both targets on all 12 answers. The centre chosen for the weakest comparison hit 11. The exploratory half-weight cutoff kept 10, all hits. The original estimator remains unchanged.

Every pass may also share the same timestamp bias. At ±3 seconds, no answer can retain more than half of the original weight in its worse extreme. This is a mathematical limit under the assumed clock error.

[Check one answer](https://nazeeh111.github.io/Skyharmonic/#reach) · [Derivation](docs/reach-math.md) · [All 216 comparisons](docs/reach-check.md) · [Shared clock and altered sound](docs/reference-check.md)

### When timing and a missing pass both matter

[![Three simulated passes. The best worst-case share is 56.58% at ±2 seconds and 5.61% at ±2.5 seconds.](docs/assets/clock-check.png)](https://nazeeh111.github.io/Skyharmonic/#clock-test)

In a separate set of **64 new simulated sessions**, the three-pass matcher answered 15 times. A single place and start kept at least half the model weight under both ±1.5 seconds of common error and every one-pass deletion in **6 of 64** sessions. The chart uses a fixed teaching example. It is separate from these sessions.

The optimized answer kept more model weight in all 15 paired cases. **The grid point hit the simulated target across the full time range 11 times. The optimized answer hit 6 times.** The original point stays on the map. There were 2 false matches across 192 deliberately invalid comparisons.

Could a better tie-break fix that drop? An [integer check](docs/time-options-check.md) found an equally good solution in only one of six lost cases. Even choosing with hindsight could give at most **7 of 15** hits while maximizing the score.

[Pick an answer before the reveal](https://nazeeh111.github.io/Skyharmonic/#clock-cases) · [Try the clock check](https://nazeeh111.github.io/Skyharmonic/#clock-test) · [All 320 decisions and controls](docs/tolerance-check.md) · [Continuous error calculation](docs/tolerance-math.md)

### When could a single answer cover every possibility?

An independent integer check resolved all 480 calls on a separate set of 24 generated scenes. In 348 there was no fit. In 115 the alternatives were too far apart. In 17, a common position radius of 250 m and time radius of two seconds could cover every remaining fit. Fourteen genuine covers contained their virtual recorders. **Three mismatched pairs passed the same geometry check.**

[Inspect the proof cases](https://nazeeh111.github.io/Skyharmonic/explorer.html#proofs) · [Exact method and all decisions](docs/projection-check.md) · [Listen to two indistinguishable locations](https://nazeeh111.github.io/Skyharmonic/#twins)

## 3. Which flight should the recorder wait for?

The replay used archived traffic and simulated measurements in 32 scheduled windows of 45 minutes. At six seconds of feed delay 17 windows had no usable inspection. Discarding a pass still consumed one of the three choices. Wait and CPU below are medians over all 32 windows.

| Rule | Inspected | Discarded | Answers | Wait (min) | CPU (ms) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Next pass | 86 | 75 | 0 | 11.04 | 0.18 |
| Geometry | 85 | 76 | 0 | 12.97 | 0.20 |
| Uncertainty | 85 | 77 | 0 | 12.03 | 1.16 |
| All passes, uncapped | 341 | 292 | 1 | 45.00 | 0.34 |

A common positive answer rate was unavailable. The [matched comparison](docs/choice-check.md#matched-area-wait-and-compute) therefore forces eight rankings per rule at 90% retrospective coverage and reports mean area, wait and compute separately. Those ranks include abstentions. Trying every subset of up to three usable passes in hindsight yielded four answerable windows and none within 250 m.

[Every inspection](results/choice.json) · [Change the delay](https://nazeeh111.github.io/Skyharmonic/explorer.html#choice) · [Cross all four virtual sites with every window](docs/allocation-check.md)

## 4. How fast is archive search?

**Two runs, same ordering on every query.** The complete UTC day contained 46,716,427 filtered reports and 105,551 service segments. The benchmark uses 160 inputs and then reverses the sequence. There were 132 distinct query strings. Each search checked the same ordered list of up to 40 results.

| Run | Old scan | Index setup | 320 indexed searches | Ratio with setup | CPU ratio with setup |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 68.16 s | 0.98 s | 3.20 s | 16.34× | 11.08× |
| 2 | 80.99 s | 3.35 s | 4.04 s | 10.96× | 10.01× |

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
