# What changes when the aircraft turns?

[Follow a turning aircraft](https://nazeeh111.github.io/Skyharmonic/#turning) · [Try a clock fault](https://nazeeh111.github.io/Skyharmonic/#clock-fault) · [Fixed design](turning-design.md) · [Complete error table](../results/turning.json)

**Sixteen of 24 unfamiliar simulated pairs returned an answer.** On those same pairs, median error was 103.785 m at the grid point, 76.605 m after the local phase fit and 54.155 m after trying a smoother trajectory. One first pass and seven second passes failed. All 16 answered pairs used the generating paths. No method changed a decision.

| Estimator | Median (m) | P90 (m) | Median (s) | P90 (s) | Joint hits |
| --- | ---: | ---: | ---: | ---: | ---: |
| Grid point | 103.785 | 476.46 | 0.39 | 2.774 | 13 / 16 |
| Local pitch | 78.01 | 363.27 | 0.34 | 2.122 | 14 / 16 |
| Local + phase | 76.605 | 389.89 | 0.36 | 2.285 | 14 / 16 |
| Smoother path | 54.155 | 164.1 | 0.294 | 1.001 | 15 / 16 |

The main comparison was phase versus grid. The median and nearest-rank P90 both fell for horizontal and clock error, with 12 improved cases and four regressions in each measure. Wins need not occur on the same cases. The separate smoother fit passed the stated location test against phase. Although both its clock summaries improved, it **did not** pass the clock test. There were as many regressions as improvements.

| Compare | Location W / T / L | Time W / T / L |
| --- | ---: | ---: |
| Phase over grid | 12 / 0 / 4 | 12 / 0 / 4 |
| Pitch over grid | 11 / 2 / 3 | 11 / 2 / 3 |
| Phase over pitch | 8 / 0 / 8 | 6 / 3 / 7 |
| Smoother paths over phase | 10 / 0 / 6 | 8 / 0 / 8 |

W, T and L count wins, ties and losses for the second method named in the underlying protocol, expressed as “new over reference” above. The clock errors are absolute. Joint hits require at most 250 m **and** two seconds of error. A refusal does not receive a distance.

## Why this is harder

The independent signal generator evaluates sound at emission time along a continuous circular arc with nonzero climb or descent. It solves the arrival equation by Newton iteration and checks regularly spaced samples by time bisection. The source pitch drifts, and the reports include errors in position, altitude and time. The solver receives sparse reports every three to seven seconds, plus another flight with identical report times and altitude history. It receives no engine pitch or path assignment.

A straight segment can introduce a jump in modelled velocity at a turn. The optional comparison joins adjacent positions with a cubic Hermite curve using neighbouring slopes. It preserves the reports and gaps. It evaluates the curve at intervals of at most half a second and repeats the local fit. The original straight segments must still pass the raw pitch tests. The probability grid stays unchanged. The [design](turning-design.md) fixes movement limits, speed bounds and fallback rules.

Changes of model moved the local phase point a median of 22.57 m and 0.083 s. 5 phase estimates reached a search limit. Full trajectories, fitted source tones and repeated measurements from the same recording are dependent. These 24 generated examples are a robustness test, without measured field coverage.

## Negative controls

| Condition | Second matched | Common answer | Phase step kept | Smooth step kept |
| --- | ---: | ---: | ---: | ---: |
| Removal | 4 | 0 | 0 | 0 |
| Swap | 10 | 0 | 0 | 0 |
| Four-second fault | 17 | 8 | 8 | 8 |

Every control had 24 attempts. The removal and audio swap produced no common answer in this cohort. **Eight wrong clocks still produced an answer**, and the smoother fit accepted adjustments to all eight. The timing fault changes the second flight by four seconds while keeping its motion plausible. A strong fit is insufficient to recover the actual clock.

## Try all three outcomes

Choose **New simulation**, enter one of the first three consecutive test numbers and select **Turn and climb or descend**. The first case, 8201, gets worse with smoothing. Case 8202 declines. Case 8203 improves. Switch to the four-second fault to change only the trajectory timing. The starter results are precomputed for speed. Choose **Recalculate all** to run the same solver locally. Other numbers generate new pairs with the same design.

## Every simulated trial

Both entries in an error pair are absolute. “First” or “Second” identifies the first pass that did not qualify. “Conflict” means the separate fits could not be combined. Every “Answer” in the final three columns is wrong.

| Case | Decision | Correct paths | Grid | Pitch | Phase | Smooth | Removed | Swapped | 4 s slip |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8201 | Answer | Both | 39.24 m / 0.082 s | 28.53 m / 0.023 s | 30.61 m / 0.009 s | 45.95 m / 0.089 s | Conflict | Second | Answer |
| 8202 | First | — | — | — | — | — | First | First | First |
| 8203 | Answer | Both | 34.41 m / 0.013 s | 89.97 m / 0.658 s | 97.00 m / 0.703 s | 58.18 m / 0.451 s | Second | Conflict | Conflict |
| 8204 | Answer | Both | 98.60 m / 0.053 s | 98.60 m / 0.053 s | 136.00 m / 1.002 s | 86.45 m / 0.619 s | Conflict | Second | Conflict |
| 8205 | Answer | Both | 218.62 m / 1.365 s | 112.87 m / 0.714 s | 73.89 m / 0.455 s | 93.49 m / 0.564 s | Second | Conflict | Conflict |
| 8206 | Answer | Both | 108.97 m / 0.935 s | 79.52 m / 0.519 s | 79.32 m / 0.514 s | 42.36 m / 0.273 s | Conflict | Second | Conflict |
| 8207 | Second | — | — | — | — | — | Second | Second | Second |
| 8208 | Answer | Both | 675.47 m / 4.122 s | 363.27 m / 2.122 s | 389.89 m / 2.285 s | 359.34 m / 2.122 s | Second | Conflict | Answer |
| 8209 | Answer | Both | 76.50 m / 0.449 s | 76.50 m / 0.449 s | 30.27 m / 0.325 s | 16.80 m / 0.238 s | Second | Second | Answer |
| 8210 | Second | — | — | — | — | — | Second | Second | Second |
| 8211 | Second | — | — | — | — | — | Second | Second | Second |
| 8212 | Answer | Both | 476.46 m / 2.712 s | 141.90 m / 0.712 s | 141.68 m / 0.712 s | 141.67 m / 0.714 s | Second | Conflict | Answer |
| 8213 | Answer | Both | 83.52 m / 0.270 s | 56.71 m / 0.008 s | 37.70 m / 0.093 s | 26.64 m / 0.147 s | Second | Conflict | Answer |
| 8214 | Answer | Both | 463.40 m / 2.774 s | 390.10 m / 2.340 s | 391.80 m / 2.331 s | 163.11 m / 1.001 s | Conflict | Second | Conflict |
| 8215 | Second | — | — | — | — | — | Second | Second | Second |
| 8216 | Answer | Both | 75.31 m / 0.177 s | 156.14 m / 0.325 s | 136.69 m / 0.283 s | 164.10 m / 0.338 s | Second | Second | Conflict |
| 8217 | Second | — | — | — | — | — | Second | Conflict | Second |
| 8218 | Second | — | — | — | — | — | Second | Second | Second |
| 8219 | Second | — | — | — | — | — | Second | Second | Second |
| 8220 | Answer | Both | 190.37 m / 0.534 s | 25.48 m / 0.055 s | 30.22 m / 0.079 s | 50.13 m / 0.165 s | Second | Conflict | Answer |
| 8221 | Answer | Both | 111.73 m / 0.233 s | 28.25 m / 0.117 s | 27.71 m / 0.117 s | 22.57 m / 0.072 s | Second | Conflict | Answer |
| 8222 | Answer | Both | 6.78 m / 0.070 s | 71.83 m / 0.354 s | 79.81 m / 0.395 s | 65.09 m / 0.315 s | Second | Conflict | Answer |
| 8223 | Answer | Both | 35.94 m / 0.330 s | 16.35 m / 0.044 s | 15.65 m / 0.044 s | 16.92 m / 0.074 s | Second | Conflict | Conflict |
| 8224 | Answer | Both | 170.36 m / 0.906 s | 29.32 m / 0.166 s | 30.74 m / 0.170 s | 31.96 m / 0.216 s | Second | Second | Conflict |

## Reproduce

The baseline seal was `ec9ea5836dd8775d9af836d3585d4f363a0393a61d66558770480f163f20bf17`. The scoring process verified this ordered commitment before reading the generated keys. It was held locally, with no independent custodian.

```sh
python3 -S tools/check_turning.py
node tests/turning.cjs
node tools/turning-examples.cjs
node tools/turning.cjs
```

The last command recreates every generated waveform, negative control and sealed prediction. Results seeking a real recorder must be evaluated separately under the [field protocol](protocol/field.md).
