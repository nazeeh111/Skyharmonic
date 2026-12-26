# Does a fitted flight predict the missing sound?

[Interactive matcher](https://nazeeh111.github.io/Skyharmonic/) · [Design](prediction-design.md) · [Every decision](../results/prediction.json)

A descending tone is easy to imitate. Hide the middle third of a selected pass, estimate the flight from the two ends and draw the missing frequencies before listening to them. Compare with a curve that never sees any traffic. A smooth curve can tie a convincing Doppler prediction.

## Try the test

Choose **Test prediction** on an 18–120 second pass with available tracks. Even when its complete pitch trace failed the normal search, the app can test a manually chosen pass with the same archive. The first display shows two predictions. For each prediction, the comparison subtracts the arithmetic mean of the two side peaks in dB from the centre peak in dB. This uses geometric mean power. The 15-point lead is inclusive. The motion and stationary multi-tone comparisons discard the same unsupported frames. Select **Reveal the sound** to count frames with a peak near each line. **Reverse section** keeps both predictions fixed. **Compare several tones** checks whether spectral peaks recur across sections after compensating for the estimated motion. It also shows a comparison without motion correction. For the short simulated examples, **Recalculate** reruns the solver locally in place of the built-in results. A local recording always runs through the solver.

On the default example, both predictions agreed with 54 of 54 frames. Reversal reduced the flight count to 6. On the crossing pass, the flight had 54 agreements and the smooth curve had 43. All of this is generated audio. The operator or scanner already selected the cut using the whole recording. The test is conditional on that selection. It never raises the location weight or changes an abstention.

## Real audio at fixed references

We reused the 40 selected passages of the [direct waveform study](waveform-design.md). The spatial reference is fixed for each path. The experiment never searches for a published recorder. Each row of the [ledger](../results/prediction.json) represents a recording under one clock condition. The archive is familiar from earlier analyses. This is an exploratory test of frequency prediction and ranking.

For each five-way contest, align the recording midpoints. Use the same groups, ties and timing errors as the previous spectral comparison. The new method tracks up to eight peaks per frame. For each flight it chooses a clock on the two outer blocks, before scoring the middle. The pooled score averages three spectral similarities. The reversed control reverses only the middle audio. See the [formulas, support conditions and controls](prediction-design.md).

| First choice correct | ±30 s | Exact UTC |
| --- | ---: | ---: |
| Uniform chance, expected | 20.0% | 20.0% |
| Peak energy time | 20.4% | 18.0% |
| Earlier spectrum search | 59.9% | 73.3% |
| One strongest peak per frame | 58.4% | 72.0% |
| Up to eight peaks, outer sections only | 64.8% | 76.1% |
| Middle compared with both ends | 61.3% | 74.1% |
| Three comparisons pooled | 63.6% | 76.6% |
| Pooled, middle reversed | 63.9% | 72.9% |

At ±30 s, pooling improved on the previous search by 749 first choices in 20,480 repeated contests. That is 3.66 percentage points across **40 recordings**, with gains on 16 recordings, losses on 12 and ties on 12. The outer sections alone did better. Reversing the hidden section slightly raised the forced-choice score. We therefore have no evidence here that adding the hidden section improved ranking under clock uncertainty.

| UTC day block | Passages | Change vs earlier spectrum, ±30 s | Change, exact UTC |
| --- | ---: | ---: | ---: |
| B1 | 3 | +3.3 pp | 0.0 pp |
| B2 | 2 | −12.1 pp | −5.4 pp |
| B3 | 3 | −14.5 pp | −17.1 pp |
| B4 | 3 | +4.4 pp | +15.5 pp |
| B5 | 11 | +5.6 pp | −1.2 pp |
| B6 | 18 | +7.2 pp | +9.0 pp |

As a sensitivity check, enumerate all 46,656 ordered resamples of six day blocks with replacement. Keep candidate partitions fixed and divide total additional hits by total queries in each resample. The central 95% of changes spans −6.45 to +6.38 points at ±30 s and −5.98 to +8.58 with exact clocks. These are descriptive ranges for this small, dependent collection. The 512 reuses of each recording do not create 512 independent measurements.

### Allowing no answer

Use the highest non-pair score outside the signal day as a strict threshold for that signal. Demand a unique best score above it. The test uses the existing day exclusions and swaps. Each control has 20,480 scheduled contests. Omission and swapped audio have support throughout. Only 13,185 two-hour shifts have any eligible candidate.

| Clock | Distinct files answered | Answers | Correct | Source removed | Other audio | Two hours late | Middle reversed, any answer |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ±30 s | 2 | 1,024 | 1,024 | 210 | 314 | 0 | 0 |
| Exact UTC | 9 | 3,704 | 3,541 | 454 | 565 | 0 | 0 |

At ±30 s every accepted primary query came from two recordings on two days. False answers persisted when the source was absent. No false-positive rate for an unselected recording, calibrated confidence or field precision follows from these results.

### Single-tone check

The separate single-tone replay receives one supplied path at its fixed reference. It fits source pitch and supported clock on the two flanks, without the app’s spatial search. Every scored observation and predicted middle frame needs a ratio strictly between 0.50 and 1.55. The ledger records the counts of in-band predictions, the cubic counts for both controls and the corresponding lead flags. It evaluates the middle eight seconds against the cubic fitted on those same outer observations.

| Clock | Flight ahead | No clear advantage | Weak | Insufficient flank signal | No track support | Ahead after reversal | Ahead with another middle |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ±30 s | 1 | 26 | 2 | 7 | 4 | 1 | 0 |
| Exact UTC | 2 | 26 | 1 | 7 | 4 | 1 | 0 |

Only 29 recordings reached comparison in each condition. The same recording that led under clock uncertainty also led after reversal. The flight and cubic each had a median of 30 supporting frames out of 30 on the original middle. This support test is easy to saturate. Its margin is a diagnostic, with no basis for certifying a location.

The [ordered pitch test](clock-check.md) separately uses all 24 seconds and reports how much of an artificial clock shift was recovered.

## Reproduce

Use Python 3.12 to check the anonymous records with `python3 -S tools/check_prediction.py`. To repeat the computation, follow [input preparation](reproduction.md) for the original WAV release, published references, AircraftWitness and figures. Install the pinned numerical dependencies and Node 24, disconnect and run `python3 -m sky.study.prediction`. The program has no user-media argument. It verifies inputs and compares all rows, refusing a changed result. The original 2.0 ranking counts come from the pinned waveform ledger. Replaying that earlier analysis is separate.

Use `node tests/forecast.cjs --full` with the complete source to test the simulator. It overwrites the hidden samples and both guard bands with invalid numbers in a disposable copy and checks that the trained prediction stays identical. It also checks a cubic with known coefficients, time and map marginal sums, alternate pass removal, controls and missing positions.
