# Can one pass predict an unheard one?

[Try the experiment](https://nazeeh111.github.io/Skyharmonic/#unheard) · [Design](unheard-design.md) · [Straight-flight ledger](../results/unheard-refinement.json) · [Turning-flight ledger](../results/unheard-turning.json)

**A closer prediction was common even for the wrong sound.** In the turning simulations, the joint forecast beat traffic alone on 21 of 23 measured second passes. After replacing the second sound with the next scene’s audio, it still won on 21 of 23. All eight false answers under a four-second clock fault also had a better forecast. A score improvement cannot validate the shared recorder.

## What the forecast knows

The estimator gets a grid from the first pass, the length of the second window and all its available paths. The held pitch, successful paths and combined solution stay outside the forecast worker. It predicts 17 changes over six seconds on these 36-second clips, using 256 samples, three sound speeds and each candidate path. Only curves that cover the window enter the ensemble. Every first-pass forecast and its swapped-audio counterpart had the same digest.

An unknown constant source tone cancels in the frequency ratio between two instants. We turn that ratio into a percentage change and compare it with the held pitch measurements. The continuous ranked probability score rewards a distribution that is concentrated near the measurement. Lower is better. A single-valued forecast gets its absolute error. We average the scores of the available pairs, requiring at least nine, then give each case equal weight.

| Family | Scored | No change | Traffic | Place | Time | Both | Band hits | Inside |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Stable | 24 | 10.521 | 6.850 | 5.034 | 6.867 | 4.914 | 206 / 408 | 50.49% |
| Perturbed | 23 | 10.521 | 6.885 | 5.098 | 6.909 | 4.937 | 194 / 391 | 49.62% |
| Turning | 23 | 10.084 | 6.730 | 5.466 | 6.686 | 5.032 | 166 / 391 | 42.46% |

The 80% band covers the middle of a distribution of predictions, conditional on model assumptions. Actual coverage was only 42.46% in the turning cases. The 391 observations belong to overlapping intervals in 23 sounds. They are not separate trials. The estimated place carried most of the reduction in mean score here. The second-window selection can itself reflect the audio in a field workflow.

## Keep the failures in the denominator

There are 24 attempts per row. Training, Paths and Pitch count unavailable tests due to a missing first fit, missing complete paths or insufficient observations, respectively. Gain is the traffic-only score minus the joint score in percentage points. W / T / L counts gains, ties and losses among graded windows. Answers is the count returned by the original joint location search. With gain counts those answers with a positive prediction gain.

| Family | Test | Scored | Training | Paths | Pitch | Mean gain | Median gain | W / T / L | Answers | With gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Stable | Original | 24 | 0 | 0 | 0 | 1.935 | 2.081 | 23 / 0 / 1 | 22 | 21 |
| Stable | Swap | 24 | 0 | 0 | 0 | 1.835 | 1.880 | 22 / 0 / 2 | 5 | 5 |
| Stable | Removal | 24 | 0 | 0 | 0 | 0.619 | 0.914 | 18 / 0 / 6 | 0 | 0 |
| Stable | Two hours late | 0 | 0 | 24 | 0 | — | — | 0 / 0 / 0 | 0 | 0 |
| Perturbed | Original | 23 | 1 | 0 | 0 | 1.948 | 2.131 | 22 / 0 / 1 | 20 | 19 |
| Perturbed | Swap | 23 | 1 | 0 | 0 | 1.833 | 1.960 | 21 / 0 / 2 | 5 | 5 |
| Perturbed | Removal | 23 | 1 | 0 | 0 | 0.628 | 1.084 | 17 / 0 / 6 | 0 | 0 |
| Perturbed | Two hours late | 0 | 1 | 23 | 0 | — | — | 0 / 0 / 0 | 0 | 0 |
| Turning | Original | 23 | 1 | 0 | 0 | 1.698 | 1.478 | 21 / 0 / 2 | 16 | 15 |
| Turning | Swap | 23 | 1 | 0 | 0 | 1.479 | 1.441 | 21 / 0 / 2 | 0 | 0 |
| Turning | Removal | 23 | 1 | 0 | 0 | 0.084 | 0.072 | 14 / 0 / 9 | 0 | 0 |
| Turning | 4 s fault | 23 | 1 | 0 | 0 | 1.726 | 1.495 | 21 / 0 / 2 | 8 | 8 |

The original location search can abstain when this forecast test is still possible. The second-pass pitch can be observed without the location solver accepting the pass. Conversely, no grade is possible for a two-hour shift with no usable paths.

## Time disagreement

For each spatial probe, multiply its weights in the two passes for every combination of start seconds. Add these products by clock difference. This gives 121 possible differences from −60 through +60 seconds, including zero. Normalize only when the passes have spatial support in common. Keep enough high-weight differences to cover 90%, retaining ties and gaps.

| Family | Test | Compared | Apart | Zero in set | True in set | Exact mode | Flagged answers |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Stable | Original | 24 | 0 | 22 | 22 | 5 | 0 |
| Stable | Swap | 12 | 1 | 4 | — | — | 1 |
| Stable | Removal | 2 | 3 | 0 | — | — | 0 |
| Stable | Two hours late | 0 | 0 | 0 | — | — | 0 |
| Perturbed | Original | 22 | 1 | 20 | 20 | 7 | 0 |
| Perturbed | Swap | 8 | 0 | 3 | — | — | 2 |
| Perturbed | Removal | 2 | 2 | 0 | — | — | 0 |
| Perturbed | Two hours late | 0 | 0 | 0 | — | — | 0 |
| Turning | Original | 16 | 0 | 15 | 15 | 5 | 1 |
| Turning | Swap | 9 | 1 | 0 | — | — | 0 |
| Turning | Removal | 0 | 4 | 0 | — | — | 0 |
| Turning | 4 s fault | 16 | 0 | 6 | 15 | 5 | 2 |

Compared counts cases with a shared spatial probe. Apart means both single-pass grids exist but have no common spatial support. The other cases lack at least one individual fit. True and Exact apply only where there is a defined clock target. The last column counts combined answers with zero outside the retained differences.

On the four-second fault, 15 of 16 comparable sets included the required correction. Only five had that exact mode, and three modes pointed the wrong way. Among the eight accepted bad clocks the warning flagged two. It also flagged one of the 16 accepted intact turning pairs. The app never applies a correction automatically.

## Every case

Numbers in the final columns give forecast gain. An asterisk marks a combined location answer. Offsets lists the number of retained differences and whether zero was retained on the intact pair. The stable and perturbed rows share simulated geometry.

<details>
<summary>Turning · all 24 scheduled cases</summary>

| Case | Decision | Pairs | Offsets / zero | Original | Removed | Swap | 4 s fault |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8201 | answer | 17 | 14 / yes | 2.024 * | 0.987 | 2.150 | 2.192 * |
| 8202 | first | — | — | anchor | anchor | anchor | anchor |
| 8203 | answer | 17 | 10 / yes | 3.073 * | -1.949 | 2.547 | 2.800 |
| 8204 | answer | 17 | 8 / yes | 2.166 * | 0.310 | 3.038 | 2.330 |
| 8205 | answer | 17 | 9 / yes | 3.282 * | 0.361 | 2.790 | 3.386 |
| 8206 | answer | 17 | 6 / yes | 1.234 * | -0.853 | 1.005 | 0.986 |
| 8207 | second | 17 | — | 0.176 | -1.589 | 0.230 | -0.105 |
| 8208 | answer | 17 | 6 / yes | 2.398 * | 1.041 | 1.727 | 2.373 * |
| 8209 | answer | 17 | 16 / yes | 0.360 * | 0.072 | 0.225 | 0.513 * |
| 8210 | second | 17 | — | 1.573 | -0.795 | 1.445 | 1.585 |
| 8211 | second | 17 | — | 0.132 | -1.103 | 0.138 | 0.253 |
| 8212 | answer | 17 | 13 / yes | 3.289 * | -1.534 | 2.999 | 3.139 * |
| 8213 | answer | 17 | 32 / yes | 4.483 * | 4.817 | 3.560 | 5.057 * |
| 8214 | answer | 17 | 6 / yes | 2.818 * | 0.225 | 2.817 | 2.566 |
| 8215 | second | 17 | — | 1.478 | 1.098 | 1.441 | 1.291 |
| 8216 | answer | 17 | 7 / yes | -0.746 * | -0.567 | -0.753 | -0.456 |
| 8217 | second | 17 | — | 1.212 | 0.044 | 1.289 | 1.329 |
| 8218 | second | 17 | — | -0.129 | -0.386 | -0.052 | 0.049 |
| 8219 | second | 17 | — | 0.441 | -0.808 | 0.352 | 0.394 |
| 8220 | answer | 17 | 17 / yes | 0.726 * | 0.953 | 0.658 | 0.723 * |
| 8221 | answer | 17 | 23 / yes | 1.345 * | 0.017 | 1.426 | 1.436 * |
| 8222 | answer | 17 | 25 / yes | 1.881 * | 0.582 | 1.922 | 1.495 * |
| 8223 | answer | 17 | 10 / no | 1.378 * | 0.839 | 1.296 | 1.533 |
| 8224 | answer | 17 | 4 / yes | 4.468 * | 0.182 | 1.774 | 4.828 |

</details>
<details>
<summary>Perturbed · all 24 scheduled cases</summary>

| Case | Decision | Pairs | Offsets / zero | Original | Removed | Swap | Two hours late |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 4101 | answer | 17 | 8 / yes | 0.037 * | -1.868 | -0.032 | paths |
| 4102 | conflict | 17 | 14 / no | 1.379 | 0.696 | 1.380 | paths |
| 4103 | answer | 17 | 12 / yes | 1.829 * | 0.934 | 1.759 | paths |
| 4104 | answer | 17 | 18 / yes | 3.386 * | 2.603 | 3.254 * | paths |
| 4105 | answer | 17 | 16 / yes | 3.089 * | 1.084 | 3.017 | paths |
| 4106 | answer | 17 | 13 / yes | 2.579 * | -0.239 | 2.609 * | paths |
| 4107 | answer | 17 | 10 / yes | 2.906 * | 2.265 | 3.603 | paths |
| 4108 | answer | 17 | 16 / yes | 2.128 * | 1.374 | 0.553 | paths |
| 4109 | conflict | 17 | — | 0.338 | -1.246 | 0.388 | paths |
| 4110 | conflict | 17 | 6 / no | 2.045 | 1.354 | 2.078 | paths |
| 4111 | answer | 17 | 21 / yes | 1.646 * | 1.189 | 1.687 * | paths |
| 4112 | answer | 17 | 17 / yes | 2.131 * | 0.762 | 3.104 | paths |
| 4113 | first | — | — | anchor | anchor | anchor | anchor |
| 4114 | answer | 17 | 15 / yes | 2.581 * | 1.759 | 2.486 | paths |
| 4115 | answer | 17 | 5 / yes | 2.201 * | 0.369 | 1.960 | paths |
| 4116 | answer | 17 | 8 / yes | 2.897 * | 1.195 | 1.207 | paths |
| 4117 | answer | 17 | 9 / yes | 2.553 * | 2.696 | 2.680 | paths |
| 4118 | answer | 17 | 17 / yes | 2.967 * | 1.582 | 2.898 | paths |
| 4119 | answer | 17 | 13 / yes | 2.849 * | -0.128 | 2.748 | paths |
| 4120 | answer | 17 | 13 / yes | -0.611 * | -4.201 | -0.651 | paths |
| 4121 | answer | 17 | 23 / yes | 1.157 * | -1.184 | 1.144 * | paths |
| 4122 | answer | 17 | 21 / yes | 2.150 * | 1.979 | 2.136 | paths |
| 4123 | answer | 17 | 9 / yes | 1.423 * | 0.171 | 1.363 * | paths |
| 4124 | answer | 17 | 28 / yes | 1.138 * | 1.292 | 0.789 | paths |

</details>
<details>
<summary>Stable · all 24 scheduled cases</summary>

| Case | Decision | Pairs | Offsets / zero | Original | Removed | Swap | Two hours late |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 4101 | answer | 17 | 8 / yes | 0.026 * | -1.801 | -0.050 | paths |
| 4102 | conflict | 17 | 23 / no | 1.353 | 0.643 | 1.347 * | paths |
| 4103 | answer | 17 | 12 / yes | 1.814 * | 0.962 | 1.702 | paths |
| 4104 | answer | 17 | 18 / yes | 3.441 * | 2.712 | 3.373 * | paths |
| 4105 | answer | 17 | 16 / yes | 3.048 * | 1.094 | 2.991 | paths |
| 4106 | answer | 17 | 12 / yes | 2.610 * | -0.155 | 2.586 | paths |
| 4107 | answer | 17 | 9 / yes | 2.784 * | 2.267 | 3.611 | paths |
| 4108 | answer | 17 | 18 / yes | 2.122 * | 1.355 | 0.571 | paths |
| 4109 | answer | 17 | 27 / yes | 0.674 * | -1.262 | 0.667 | paths |
| 4110 | answer | 17 | 26 / yes | 2.039 * | 1.358 | 2.058 | paths |
| 4111 | answer | 17 | 21 / yes | 1.570 * | 0.682 | 1.632 | paths |
| 4112 | answer | 17 | 19 / yes | 2.139 * | 0.724 | 3.077 | paths |
| 4113 | conflict | 17 | 10 / no | 1.918 | 0.866 | 2.091 | paths |
| 4114 | answer | 17 | 15 / yes | 2.563 * | 1.774 | 2.493 | paths |
| 4115 | answer | 17 | 12 / yes | 1.812 * | 0.136 | 1.584 | paths |
| 4116 | answer | 17 | 7 / yes | 2.907 * | 1.249 | 1.194 | paths |
| 4117 | answer | 17 | 14 / yes | 2.486 * | 2.687 | 2.580 | paths |
| 4118 | answer | 17 | 15 / yes | 2.881 * | 1.547 | 2.872 | paths |
| 4119 | answer | 17 | 14 / yes | 2.856 * | -0.129 | 2.744 | paths |
| 4120 | answer | 17 | 20 / yes | -0.588 * | -4.214 | -0.616 | paths |
| 4121 | answer | 17 | 22 / yes | 1.215 * | -1.200 | 1.195 * | paths |
| 4122 | answer | 17 | 21 / yes | 2.155 * | 2.033 | 2.157 | paths |
| 4123 | answer | 17 | 10 / yes | 1.480 * | 0.219 | 1.406 * | paths |
| 4124 | answer | 17 | 31 / yes | 1.143 * | 1.314 | 0.777 * | paths |

</details>

## Reproduce

```sh
python3 -S tools/check_unheard.py
node tests/unheard.cjs
node tools/unheard.cjs refinement
node tools/unheard.cjs turning
```

The last two commands regenerate all 72 pairs and their 216 controls, recompute the original prediction manifests and check the separately fixed distributions. They require no original recording or live data. [The assignment test](specificity-check.md) asks whether either score can distinguish the correct sound from one that happens to be easy to predict.
