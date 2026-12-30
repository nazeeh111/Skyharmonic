# One answer under two errors

[Try the clock check](https://nazeeh111.github.io/Skyharmonic/#clock-test) · [Design](tolerance-design.md) · [Calculation](tolerance-math.md) · [Every decision and error](../results/tolerance.json)

**6 of 64** new simulated sessions retained half the model weight at ±1.5 s under both errors. The three-pass fit returned 15 answers. A total of 49 sessions declined. The clock diagnostic cannot rescue a refused match. At ±1.5 s the optimized centre retained more model weight than the grid point in all 15 common cases. It met both physical targets throughout that interval in **6 cases**. The original point did so in **11**.

Pick a location and a start. Keep the same answer as each pass disappears in turn and all timestamps shift together. Count weight within 250 m **and** two seconds. Take the weakest share anywhere in the continuous error interval, including the original fit. Search all places and times for the best such minimum.

## Teaching example

| Bound | Two | Two with deletions | Three | Three with deletions |
| --- | ---: | ---: | ---: | ---: |
| Exact | 100% | 3.04% | 100% | 67.15% |
| ±0.5 s | 100% | 2.98% | 100% | 67.15% |
| ±1 s | 100% | 2.57% | 100% | 67.15% |
| ±1.5 s | 83.27% | 2.29% | 89.20% | 61.88% |
| ±2 s | 67.30% | 1.78% | 89.03% | 56.58% |
| ±2.5 s | 32.70% | 1.40% | 10.97% | 5.61% |
| ±3 s | 16.73% | 0.89% | 10.80% | 5.27% |
| ±3.5 s | 0% | 0% | 0% | 0% |
| ±4 s | 0% | 0% | 0% | 0% |
| ±4.5 s | 0% | 0% | 0% | 0% |
| ±5 s | 0% | 0% | 0% | 0% |
| ±5.5 s | 0% | 0% | 0% | 0% |
| ±6 s | 0% | 0% | 0% | 0% |

In the three-pass example the weakest share changes from 56.58% to 5.61% as the allowed error grows beyond two seconds. The jumps are a property of the one-second grid. The [integer check](../tools/tolerance_exact.py) reproduced all 52 entries by comparing rational totals over 41 geometric patterns. These shares are conditional on the model. They cannot establish the accuracy of a recorder or authenticate a flight.

## All new simulations

The signal generator included a changing gain, two reflections, a filter, interference, short dropouts and quantization. Each row below begins with the same 64 seeds. The three controls deliberately remove a flight, exchange a waveform or disturb the second pass clock by four seconds. Keep any returned control answers as false matches.

| Condition | Fits | Declines | First | Second | Third | Conflict | Tested | Half |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Two passes | 31 | 33 | 11 | 12 | 0 | 10 | 31 | 0 |
| Three passes | 15 | 49 | 11 | 12 | 7 | 19 | 15 | 6 |
| Flight absent | 1 | 63 | 11 | 34 | 3 | 15 | 1 | 0 |
| Swapped sound | 0 | 64 | 11 | 30 | 4 | 19 | 0 | 0 |
| Wrong time | 1 | 63 | 11 | 12 | 7 | 33 | 1 | 0 |

First, Second and Third identify the earliest pass that failed. A conflict means the individual passes qualified but their product failed. Tested counts complete fits with all deletion grids. Half counts one fixed answer retaining at least half of the weight even with one deletion and up to ±1.5 s of common error. Counts include every scheduled comparison, including the 2 answers to the 192 deliberately invalid controls.

[See which losses a tie could rescue](time-options-check.md) · [Try the 15 cases](https://nazeeh111.github.io/Skyharmonic/#clock-cases)

## What if we demand a better clock?

| Bound | All three | With deletions | Any positive share | Two passes | Absent | Swap | Fault |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Exact | 15 | 10 | 15 | 0 | 0 | 0 | 1 |
| ±0.5 s | 15 | 9 | 15 | 0 | 0 | 0 | 1 |
| ±1 s | 15 | 7 | 15 | 0 | 0 | 0 | 1 |
| ±1.5 s | 15 | 6 | 15 | 0 | 0 | 0 | 0 |
| ±2 s | 15 | 4 | 15 | 0 | 0 | 0 | 0 |
| ±2.5 s | 0 | 0 | 9 | 0 | 0 | 0 | 0 |
| ±3 s | 0 | 0 | 4 | 0 | 0 | 0 | 0 |
| ±3.5 s | 0 | 0 | 4 | 0 | 0 | 0 | 0 |
| ±4 s | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| ±4.5 s | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| ±5 s | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| ±5.5 s | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| ±6 s | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Each cell counts sessions out of 64. All three keeps every flyover. With deletions additionally considers every single omission. Any positive share counts cases with a nonzero minimum for the same joint test. The last four columns also allow a deletion. All columns except the positive count use the illustrative half-weight threshold. Changing the bound can move the optimal answer.

## Model improvement and actual hits

The following comparison uses the same **15 cases** in every row. These were the three-pass sessions for which the joint optimization found a positive minimum at ±1.5 s. Median retained gives the weakest modeled share at **each proposed answer**, accounting for both errors. Direct summation over all relevant shifts checked each share. Only the last row optimizes that quantity by design.

| Answer | Median retained | Nominal hits | Hits across ±1.5 s |
| --- | ---: | ---: | ---: |
| Grid point | 28.93% | 15 | 11 |
| Full centre | 28.93% | 15 | 12 |
| Omission centre | 22.56% | 13 | 8 |
| Both errors | 43.34% | 14 | 6 |

For a hit across the full time range, simulated horizontal error must be at most 250 m and nominal time error at most half a second. Relative to the grid, the joint choice gained 1 such hits and lost 6. It strictly raised the retained modeled share in 15 of 15 paired cases at the reported precision. Improving an objective need not give a better estimate.

Among all 15 three-pass answers the supported grid point hit 15 times at the nominal clock and 11 across the full range. Among the 6 meeting the half-weight line, the joint centre hit 6 times at the nominal clock and 3 across the full range. The latter subset has a different answer rate. The study leaves every original prediction unchanged.

For the two-pass fits the original grid point hit the nominal and whole-range targets in 29 and 21 of 31 shared cases, respectively. The corresponding joint-centre counts were 25 and 11. The two-pass comparison reuses the first two flyovers from each three-pass attempt.

## All 320 scheduled comparisons

Each number is the weakest modeled share for a single optimized answer at ±1.5 s. A pass label is a decline at that pass. A conflict is a joint refusal. A displayed zero is a qualified fit with no positive minimum. All five columns refer to the same generated session, with the next seed supplying the exchanged sound.

| Seed | Two passes | Three passes | Flight absent | Swapped sound | Wrong time |
| --- | ---: | ---: | ---: | ---: | ---: |
| 31201 | Pass 1 | Pass 1 | Pass 1 | Pass 1 | Pass 1 |
| 31202 | 3.71% | Conflict | Pass 2 | Pass 2 | Conflict |
| 31203 | Pass 1 | Pass 1 | Pass 1 | Pass 1 | Pass 1 |
| 31204 | 0.76% | 53.80% | Conflict | Pass 2 | Conflict |
| 31205 | Conflict | Conflict | Pass 2 | Conflict | Conflict |
| 31206 | Pass 1 | Pass 1 | Pass 1 | Pass 1 | Pass 1 |
| 31207 | Pass 2 | Pass 2 | Pass 2 | Pass 2 | Pass 2 |
| 31208 | Pass 2 | Pass 2 | Pass 2 | Pass 2 | Pass 2 |
| 31209 | Pass 2 | Pass 2 | Pass 2 | Pass 2 | Pass 2 |
| 31210 | 2.07% | 25.74% | Pass 2 | Pass 2 | Conflict |
| 31211 | Pass 1 | Pass 1 | Pass 1 | Pass 1 | Pass 1 |
| 31212 | 2.03% | Conflict | Pass 2 | Conflict | Conflict |
| 31213 | 1.93% | 78.64% | Pass 2 | Conflict | Conflict |
| 31214 | 1.89% | 29.34% | Conflict | Conflict | Conflict |
| 31215 | 0.74% | Conflict | Conflict | Conflict | Conflict |
| 31216 | Conflict | Pass 3 | Pass 3 | Pass 3 | Pass 3 |
| 31217 | 1.11% | 49.98% | Conflict | Pass 2 | Conflict |
| 31218 | Pass 1 | Pass 1 | Pass 1 | Pass 1 | Pass 1 |
| 31219 | 2.95% | Conflict | Pass 2 | Conflict | Conflict |
| 31220 | Conflict | Conflict | Pass 2 | Conflict | Conflict |
| 31221 | 1.16% | Pass 3 | Pass 2 | Pass 2 | Pass 3 |
| 31222 | 1.89% | Pass 3 | Pass 2 | Pass 3 | Pass 3 |
| 31223 | 2.58% | 53.55% | Pass 2 | Pass 2 | Conflict |
| 31224 | Pass 2 | Pass 2 | Pass 2 | Conflict | Pass 2 |
| 31225 | Pass 2 | Pass 2 | Pass 2 | Pass 2 | Pass 2 |
| 31226 | 1.45% | Conflict | Conflict | Pass 2 | Conflict |
| 31227 | 0.75% | Conflict | Conflict | Conflict | 40.89% |
| 31228 | 2.53% | 70.04% | Pass 2 | Conflict | Conflict |
| 31229 | 1.48% | 43.34% | Conflict | Pass 2 | Conflict |
| 31230 | Pass 2 | Pass 2 | Pass 2 | Pass 2 | Pass 2 |
| 31231 | 0.80% | 35.16% | Conflict | Pass 2 | Conflict |
| 31232 | 1.55% | Conflict | Pass 2 | Conflict | Conflict |
| 31233 | 2.61% | Pass 3 | Pass 2 | Pass 2 | Pass 3 |
| 31234 | Conflict | Conflict | Conflict | Pass 2 | Conflict |
| 31235 | Pass 1 | Pass 1 | Pass 1 | Pass 1 | Pass 1 |
| 31236 | Conflict | Conflict | Conflict | Pass 2 | Conflict |
| 31237 | Pass 1 | Pass 1 | Pass 1 | Pass 1 | Pass 1 |
| 31238 | 2.14% | Conflict | Pass 2 | Conflict | Conflict |
| 31239 | 1.59% | 74.34% | Conflict | Pass 2 | Conflict |
| 31240 | Pass 2 | Pass 2 | Pass 2 | Pass 3 | Pass 2 |
| 31241 | 1.64% | 27.47% | 27.29% | Pass 2 | Conflict |
| 31242 | 2.25% | Conflict | Pass 2 | Pass 2 | Conflict |
| 31243 | Conflict | Conflict | Pass 2 | Conflict | Conflict |
| 31244 | Conflict | Conflict | Conflict | Pass 2 | Conflict |
| 31245 | Pass 2 | Pass 2 | Pass 2 | Pass 2 | Pass 2 |
| 31246 | Pass 1 | Pass 1 | Pass 1 | Pass 1 | Pass 1 |
| 31247 | Conflict | Conflict | Pass 2 | Conflict | Conflict |
| 31248 | Pass 2 | Pass 2 | Pass 2 | Conflict | Pass 2 |
| 31249 | Pass 2 | Pass 2 | Pass 2 | Pass 2 | Pass 2 |
| 31250 | 2.53% | 54.49% | Pass 2 | Conflict | Conflict |
| 31251 | 2.54% | Pass 3 | Pass 3 | Pass 3 | Pass 3 |
| 31252 | 0.79% | 32.41% | Conflict | Pass 2 | Conflict |
| 31253 | 1.40% | Pass 3 | Pass 3 | Pass 2 | Pass 3 |
| 31254 | Pass 2 | Pass 2 | Pass 2 | Conflict | Pass 2 |
| 31255 | 1.70% | Conflict | Pass 2 | Pass 2 | Conflict |
| 31256 | Pass 1 | Pass 1 | Pass 1 | Pass 1 | Pass 1 |
| 31257 | 1.73% | 26.81% | Pass 2 | Conflict | Conflict |
| 31258 | Conflict | Conflict | Conflict | Pass 2 | Conflict |
| 31259 | 1.07% | Conflict | Conflict | Pass 2 | Conflict |
| 31260 | Pass 1 | Pass 1 | Pass 1 | Pass 1 | Pass 1 |
| 31261 | Pass 2 | Pass 2 | Pass 2 | Pass 2 | Pass 2 |
| 31262 | Conflict | Pass 3 | Pass 2 | Pass 2 | Pass 3 |
| 31263 | Pass 1 | Pass 1 | Pass 1 | Pass 1 | Pass 1 |
| 31264 | 1.21% | 24.54% | Pass 2 | Conflict | Conflict |

## Reproduce

Use `python3 -S tools/check_tolerance.py` for the public counts, `node tests/tolerance.cjs` for the independent clock and geometry checks and `python3 -S tools/repeat.py tolerance` for fresh synthesis and scoring. Run `node tools/check_nominal.cjs` to check the earlier 408 decisions and zero-error maxima. That check compares values, allowing different centres in a tie.

In the JSON each bound stores a complete and a deletion record. The four entries are weight in billionths, omitted pass (zero keeps all), signed common shift in half seconds and a Boolean for retaining half the weight. A zero share has no adverse witness. Error records give centimetres and milliseconds rounded up, followed by nominal and whole-range hit indicators. The tests use unrounded values. No actual site was enrolled. The decisions were frozen locally before scoring and no external preregistration is claimed.

Decision commitment `1209dd65a615e11b20ce926c0b09356274a56a0a97e9e0d0cc20250e9d3446c7`
