# Can a tie-break fix the wrong answer?

[Try all 15 cases](https://nazeeh111.github.io/Skyharmonic/#clock-cases) · [Check the clock](https://nazeeh111.github.io/Skyharmonic/#clock-test) · [Derivation](time-options.md) · [Original 320 decisions](tolerance-check.md)

**At most 7 of the 15 three-pass fits could hit both targets while maximizing the weakest model share.** The original grid point hit 11 times. Even a person allowed to see the generated answer before choosing among every equal maximum could not reach 11.

This is a follow-up on the same synthetic experiments. We asked about ties **after** observing that the optimizing choice gained one hit and lost six. We made no new predictions on real recordings. A hit here requires 250 m and two seconds throughout a ±1.5 s clock error. The permissible nominal time error is therefore half a second.

## Where the losses occurred

| Passes | Fits | Within 250 m | Time holds | Any best hit | Lost | Unavoidable losses |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Two | 31 | 25 | 11 | 11 | 13 | 13 |
| Three | 15 | 14 | 6 | 7 | 6 | 5 |

Within 250 m and Time holds describe the chosen model maximum. Any best hit allows an oracle to resolve ties separately for each simulation. Lost counts hits made by the original point and missed by the chosen maximum. Unavoidable losses count cases where **every** maximizing start missed the time criterion. The two-pass analysis reuses the same sessions.

For three passes the selected maximum was spatially close in 14 cases. In 8 cases every optimizing time was too far from the simulated time, at any location. In each of the remaining 7 we found an actual maximizing disk and time that met both limits. Thus the upper and lower counts agree. The oracle score is a limit on this objective for these cases, not a general limit on extracting information from sound.

### One tie matters

For simulation 31214, the selected summary and an alternative both retained 29.34%. The selected answer had errors of 63.31 m / 0.655 s. The alternative's errors were at most 72.33 m and 0.346 s. Only the latter time survives the entire clock range. Choosing it after the reveal gives no evidence for a better operational rule.

### How much does moving the clock buy?

Among three-pass fits, 3 answers could retain half of the modeled weight at the original grid point. Holding the original start and allowing any place raised that count to 4. Allowing both to move raised it to 6. In 14 of 15 cases, no maximum kept the original grid time. These are counts of retained model weight, distinct from the hit counts above.

## Every qualifying three-pass fit

Nominal errors round up to the next centimetre and millisecond. Hit decisions use unrounded simulated errors. In the last column we require an actual equal-scoring spatial and temporal witness. The [full ledger](tolerance-check.md) retains every one of the other 49 declines and all controls.

| Case | Grid share | Best share | Grid errors | Best errors | Grid hit | Best hit | Any best hit |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 31204 | 35.85% | 53.80% | 58.48 m / 0.224 s | 58.48 m / 0.277 s | Yes | Yes | Yes |
| 31210 | 17.81% | 25.74% | 66.22 m / 0.291 s | 66.22 m / 0.210 s | Yes | Yes | Yes |
| 31213 | 77.85% | 78.64% | 51.68 m / 0.204 s | 51.68 m / 0.704 s | Yes | No | No |
| 31214 | 24.95% | 29.34% | 54.81 m / 0.155 s | 63.31 m / 0.655 s | Yes | No | Yes |
| 31217 | 33.23% | 49.98% | 64.40 m / 0.090 s | 23.02 m / 0.411 s | Yes | Yes | Yes |
| 31223 | 30.84% | 53.55% | 62.46 m / 0.498 s | 62.46 m / 0.003 s | Yes | Yes | Yes |
| 31228 | 65.00% | 70.04% | 41.34 m / 0.141 s | 41.34 m / 0.641 s | Yes | No | No |
| 31229 | 28.93% | 43.34% | 74.93 m / 0.040 s | 67.43 m / 0.461 s | Yes | Yes | Yes |
| 31231 | 17.43% | 35.16% | 85.16 m / 0.269 s | 130.26 m / 0.769 s | Yes | No | No |
| 31239 | 65.73% | 74.34% | 37.96 m / 0.139 s | 37.96 m / 0.639 s | Yes | No | No |
| 31241 | 21.86% | 27.47% | 152.06 m / 0.574 s | 115.50 m / 0.927 s | No | No | No |
| 31250 | 31.30% | 54.49% | 94.14 m / 0.514 s | 94.14 m / 0.014 s | No | Yes | Yes |
| 31252 | 19.52% | 32.41% | 152.14 m / 0.744 s | 152.14 m / 1.244 s | No | No | No |
| 31257 | 16.90% | 26.81% | 221.42 m / 1.075 s | 408.40 m / 2.575 s | No | No | No |
| 31264 | 14.54% | 24.54% | 25.88 m / 0.089 s | 72.27 m / 0.589 s | Yes | No | No |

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
