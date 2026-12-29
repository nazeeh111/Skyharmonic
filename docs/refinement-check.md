# Fitting between positions and seconds

[Try the two-pass example](https://nazeeh111.github.io/Skyharmonic/#refine) · [Design](refinement-design.md) · [Scored decisions](../results/refinement.json) · [Recount](https://github.com/nazeeh111/Skyharmonic/blob/main/tools/check_refinement.py)

The main comparison uses the 24 **perturbed** simulations. Twenty returned a common region. Median horizontal error on these same answers fell from **66.88 m** to **34.365 m**. The 90th percentile fell from 147.85 m to 88.41 m. Median clock error fell from 0.390 s to 0.175 s. Five point estimates moved farther from truth. All twenty already met the joint target before adjustment.

The pitch-only continuous fit gave a lower median horizontal error than the phase-enabled method on that group. Phase had a smaller P90 and improved 14 of the 20 locations relative to pitch-only. A low median on the stable signals does not establish a field accuracy level. **Five swapped pairs in each condition still gave an answer.**

## What was fixed before scoring

The 24 generated flight geometries each appear twice. They are paired conditions. The second condition introduces pitch motion and errors in reported position, altitude and time. Neither estimator gets a true path index. Each pass has a distractor at the same altitude. The clock and position lie between grid samples. The four development seeds are excluded.

The joint grid retains alternative positions and seconds. For its first displayed region the app selects one supported probe, one whole second and the best fitting flight and speed per pass at that probe. It then tries movements of at most one cell along each axis and two seconds in time. The paths stay fixed. A separate effective sound speed on each pass can move between 333 and 347 m/s. Every original sample must still fit under both numerical implementations. The [method](refinement-design.md) describes how phase is screened and why a lower residual can be misleading.

The local process saved all predictions before it read the scoring keys. The seal was `afd28c84254e3700351750809df3219c0b0766a78904d9a160e5069237efe93f`. This provides reproducibility with generated examples. There was no independent custodian. Errors in the public table round up to centimetres and milliseconds. P90 uses the nearest rank. Joint hits require a position within 250 m **and** a start within two seconds.

“First” and “Second” in the individual tables indicate a refusal by that pass. “Conflict” indicates a refusal after combining two fits. Each error pair gives metres and seconds. Cell, time and pair refer to the original grid. Every negative case counts in the control denominator even if no adjustment was possible.

## Perturbed paths and changing pitch

20 of 24 cases yielded a combined answer. 1 failed on the first pass, 0 on the second and 3 at combination. The selected paths were both correct in 20 answers. More than one region remained in 2. These counts apply to all three estimators.

| Estimator | Median (m) | P90 (m) | Median (s) | P90 (s) | Joint hits |
| --- | ---: | ---: | ---: | ---: | ---: |
| Grid point | 66.88 | 147.85 | 0.39 | 0.791 | 20 / 20 |
| Local pitch | 31.97 | 90.09 | 0.177 | 0.438 | 20 / 20 |
| Local + phase | 34.365 | 88.41 | 0.175 | 0.425 | 20 / 20 |

| Compare | Location W / T / L | Time W / T / L |
| --- | ---: | ---: |
| Pitch over grid | 15 / 0 / 5 | 13 / 0 / 7 |
| Phase over grid | 15 / 0 / 5 | 13 / 0 / 7 |
| Phase over pitch | 14 / 0 / 6 | 14 / 0 / 6 |

Wins, ties and losses use the same answered pairs. Both pitch-only and phase-enabled fits kept the grid point as a fallback. Phase changed the measurement on zero, one or two passes in 0, 1, 19 answered cases respectively. The phase-enabled fit kept 20 proposals. 3 touched a search limit. Its median movement was 101 m and 0.473 s.

The original 90% area contained the generating cell in 19 cases. The time interval contained the closest whole second in 19. The cell and second had simultaneous nonzero weight in 17. The local fit never updates those sets.

### Perturb the fit

The median fraction of the clock derivative left after projection away from the position and speed derivatives was 12.25%. A small fraction indicates that moving other parameters can mimic much of a clock change locally. Each row below changes one parameter group without moving the proposed point. Speeds move together. A step outside the declared model domain was skipped.

| Condition | Fits | Fails | Outside limits |
| --- | ---: | ---: | ---: |
| −0.25 s | 19 | 1 | 0 |
| +0.25 s | 19 | 1 | 0 |
| −1 m/s | 14 | 0 | 6 |
| +1 m/s | 20 | 0 | 0 |

### Negative controls

Each row contains 24 attempts. Every combined answer in a control is false. Fitting happens only after an answer. A kept adjustment therefore cannot resolve a false association.

| Control | Second matched | Combined answers | Fit attempted | Adjustment kept |
| --- | ---: | ---: | ---: | ---: |
| Remove generating flight | 4 | 0 | 0 | 0 |
| Swap second sound | 9 | 5 | 5 | 5 |
| Shift two hours | 0 | 0 | 0 | 0 |

<details>
<summary>All 24 perturbed cases</summary>

| Case | Decision | Correct paths | Grid | Pitch | Phase | Cell / time / pair | Removed | Swapped | Late |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 4101 | Answer | Both | 34.85 m / 0.251 s | 119.03 m / 0.438 s | 114.52 m / 0.401 s | Y / Y / Y | Second | Second | Second |
| 4102 | Conflict | — | — | — | — | — | Second | Conflict | Second |
| 4103 | Answer | Both | 71.87 m / 0.759 s | 55.66 m / 0.264 s | 54.70 m / 0.259 s | N / N / N | Second | Second | Second |
| 4104 | Answer | Both | 67.52 m / 0.013 s | 60.41 m / 0.244 s | 51.71 m / 0.187 s | Y / Y / Y | Conflict | Answer | Second |
| 4105 | Answer | Both | 145.83 m / 0.734 s | 39.82 m / 0.208 s | 49.52 m / 0.282 s | Y / Y / N | Second | Second | Second |
| 4106 | Answer | Both | 128.14 m / 0.521 s | 85.54 m / 0.592 s | 82.15 m / 0.556 s | Y / Y / Y | Second | Answer | Second |
| 4107 | Answer | Both | 147.85 m / 0.775 s | 28.30 m / 0.042 s | 25.11 m / 0.018 s | Y / Y / Y | Second | Second | Second |
| 4108 | Answer | Both | 29.53 m / 0.029 s | 24.72 m / 0.143 s | 24.53 m / 0.142 s | Y / Y / Y | Second | Second | Second |
| 4109 | Conflict | — | — | — | — | — | Second | Second | Second |
| 4110 | Conflict | — | — | — | — | — | Second | Conflict | Second |
| 4111 | Answer | Both | 73.41 m / 0.791 s | 97.12 m / 0.468 s | 95.41 m / 0.460 s | Y / Y / Y | Second | Answer | Second |
| 4112 | Answer | Both | 18.25 m / 0.045 s | 33.23 m / 0.156 s | 35.75 m / 0.177 s | Y / Y / Y | Second | Second | Second |
| 4113 | First | — | — | — | — | — | First | First | First |
| 4114 | Answer | Both | 97.18 m / 0.448 s | 28.02 m / 0.181 s | 26.37 m / 0.167 s | Y / Y / Y | Second | Conflict | Second |
| 4115 | Answer | Both | 45.13 m / 0.194 s | 90.09 m / 0.437 s | 88.41 m / 0.425 s | Y / Y / Y | Second | Second | Second |
| 4116 | Answer | Both | 145.79 m / 1.062 s | 72.61 m / 0.431 s | 68.51 m / 0.410 s | Y / Y / Y | Second | Second | Second |
| 4117 | Answer | Both | 36.03 m / 0.685 s | 27.58 m / 0.183 s | 27.60 m / 0.146 s | Y / Y / N | Conflict | Second | Second |
| 4118 | Answer | Both | 181.93 m / 1.570 s | 19.27 m / 0.128 s | 15.55 m / 0.070 s | Y / Y / Y | Second | Second | Second |
| 4119 | Answer | Both | 34.16 m / 0.177 s | 19.18 m / 0.002 s | 15.04 m / 0.038 s | Y / Y / Y | Conflict | Second | Second |
| 4120 | Answer | Both | 32.93 m / 0.078 s | 46.94 m / 0.174 s | 46.19 m / 0.173 s | Y / Y / Y | Second | Second | Second |
| 4121 | Answer | Both | 195.78 m / 0.332 s | 30.71 m / 0.023 s | 32.89 m / 0.026 s | Y / Y / Y | Conflict | Answer | Second |
| 4122 | Answer | Both | 54.09 m / 0.586 s | 29.62 m / 0.161 s | 32.98 m / 0.179 s | Y / Y / Y | Second | Second | Second |
| 4123 | Answer | Both | 66.24 m / 0.161 s | 27.85 m / 0.102 s | 27.34 m / 0.103 s | Y / Y / Y | Second | Answer | Second |
| 4124 | Answer | Both | 22.56 m / 0.094 s | 9.91 m / 0.007 s | 12.02 m / 0.006 s | Y / Y / Y | Second | Second | Second |

</details>

## Stable pitch and accurate reports

22 of 24 cases yielded a combined answer. 0 failed on the first pass, 0 on the second and 2 at combination. The selected paths were both correct in 22 answers. More than one region remained in 2. These counts apply to all three estimators.

| Estimator | Median (m) | P90 (m) | Median (s) | P90 (s) | Joint hits |
| --- | ---: | ---: | ---: | ---: | ---: |
| Grid point | 60.225 | 161.28 | 0.291 | 0.791 | 21 / 22 |
| Local pitch | 5.74 | 13.61 | 0.032 | 0.092 | 22 / 22 |
| Local + phase | 1.305 | 3.33 | 0.007 | 0.02 | 22 / 22 |

| Compare | Location W / T / L | Time W / T / L |
| --- | ---: | ---: |
| Pitch over grid | 21 / 0 / 1 | 21 / 0 / 1 |
| Phase over grid | 21 / 0 / 1 | 22 / 0 / 0 |
| Phase over pitch | 20 / 0 / 2 | 20 / 0 / 2 |

Wins, ties and losses use the same answered pairs. Both pitch-only and phase-enabled fits kept the grid point as a fallback. Phase changed the measurement on zero, one or two passes in 0, 2, 20 answered cases respectively. The phase-enabled fit kept 22 proposals. 0 touched a search limit. Its median movement was 63.07 m and 0.2965 s.

The original 90% area contained the generating cell in 21 cases. The time interval contained the closest whole second in 21. The cell and second had simultaneous nonzero weight in 20. The local fit never updates those sets.

### Perturb the fit

The median fraction of the clock derivative left after projection away from the position and speed derivatives was 13.2%. A small fraction indicates that moving other parameters can mimic much of a clock change locally. Each row below changes one parameter group without moving the proposed point. Speeds move together. A step outside the declared model domain was skipped.

| Condition | Fits | Fails | Outside limits |
| --- | ---: | ---: | ---: |
| −0.25 s | 22 | 0 | 0 |
| +0.25 s | 22 | 0 | 0 |
| −1 m/s | 22 | 0 | 0 |
| +1 m/s | 22 | 0 | 0 |

### Negative controls

Each row contains 24 attempts. Every combined answer in a control is false. Fitting happens only after an answer. A kept adjustment therefore cannot resolve a false association.

| Control | Second matched | Combined answers | Fit attempted | Adjustment kept |
| --- | ---: | ---: | ---: | ---: |
| Remove generating flight | 5 | 0 | 0 | 0 |
| Swap second sound | 13 | 5 | 5 | 4 |
| Shift two hours | 0 | 0 | 0 | 0 |

<details>
<summary>All 24 stable cases</summary>

| Case | Decision | Correct paths | Grid | Pitch | Phase | Cell / time / pair | Removed | Swapped | Late |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 4101 | Answer | Both | 34.85 m / 0.251 s | 10.75 m / 0.054 s | 3.27 m / 0.012 s | Y / Y / Y | Second | Second | Second |
| 4102 | Conflict | — | — | — | — | — | Second | Answer | Second |
| 4103 | Answer | Both | 279.69 m / 1.759 s | 4.23 m / 0.019 s | 0.63 m / 0.003 s | Y / Y / Y | Second | Second | Second |
| 4104 | Answer | Both | 178.95 m / 1.013 s | 8.18 m / 0.056 s | 0.65 m / 0.006 s | Y / Y / Y | Conflict | Answer | Second |
| 4105 | Answer | Both | 92.25 m / 0.267 s | 9.62 m / 0.062 s | 2.29 m / 0.016 s | Y / Y / N | Second | Second | Second |
| 4106 | Answer | Both | 86.66 m / 0.480 s | 10.95 m / 0.072 s | 2.90 m / 0.019 s | Y / Y / Y | Conflict | Conflict | Second |
| 4107 | Answer | Both | 0.78 m / 0.226 s | 6.18 m / 0.037 s | 3.33 m / 0.020 s | Y / Y / Y | Second | Second | Second |
| 4108 | Answer | Both | 29.53 m / 0.029 s | 2.82 m / 0.014 s | 2.95 m / 0.013 s | Y / Y / Y | Second | Second | Second |
| 4109 | Answer | Both | 161.28 m / 0.718 s | 7.42 m / 0.040 s | 4.34 m / 0.023 s | N / N / N | Second | Conflict | Second |
| 4110 | Answer | Both | 85.23 m / 0.464 s | 14.82 m / 0.098 s | 1.24 m / 0.011 s | Y / Y / Y | Second | Conflict | Second |
| 4111 | Answer | Both | 73.41 m / 0.791 s | 6.12 m / 0.042 s | 1.52 m / 0.012 s | Y / Y / Y | Second | Conflict | Second |
| 4112 | Answer | Both | 18.25 m / 0.045 s | 5.74 m / 0.047 s | 0.35 m / 0.002 s | Y / Y / Y | Second | Conflict | Second |
| 4113 | Conflict | — | — | — | — | — | Second | Conflict | Second |
| 4114 | Answer | Both | 97.18 m / 0.448 s | 2.05 m / 0.012 s | 0.48 m / 0.004 s | Y / Y / Y | Second | Conflict | Second |
| 4115 | Answer | Both | 45.13 m / 0.194 s | 0.33 m / 0.001 s | 0.66 m / 0.003 s | Y / Y / Y | Second | Second | Second |
| 4116 | Answer | Both | 41.91 m / 0.062 s | 2.73 m / 0.020 s | 0.34 m / 0.002 s | Y / Y / Y | Second | Second | Second |
| 4117 | Answer | Both | 79.89 m / 0.316 s | 1.87 m / 0.018 s | 0.53 m / 0.005 s | Y / Y / Y | Conflict | Second | Second |
| 4118 | Answer | Both | 49.01 m / 0.570 s | 15.98 m / 0.121 s | 10.80 m / 0.081 s | Y / Y / Y | Second | Second | Second |
| 4119 | Answer | Both | 34.16 m / 0.177 s | 13.61 m / 0.092 s | 1.74 m / 0.012 s | Y / Y / Y | Conflict | Conflict | Second |
| 4120 | Answer | Both | 32.93 m / 0.078 s | 0.71 m / 0.003 s | 0.66 m / 0.002 s | Y / Y / Y | Second | Second | Second |
| 4121 | Answer | Both | 54.21 m / 0.332 s | 2.01 m / 0.002 s | 1.41 m / 0.006 s | Y / Y / Y | Conflict | Answer | Second |
| 4122 | Answer | Both | 93.24 m / 0.415 s | 5.74 m / 0.027 s | 0.64 m / 0.002 s | Y / Y / Y | Second | Second | Second |
| 4123 | Answer | Both | 66.24 m / 0.161 s | 0.95 m / 0.004 s | 0.56 m / 0.003 s | Y / Y / Y | Second | Answer | Second |
| 4124 | Answer | Both | 22.56 m / 0.094 s | 3.12 m / 0.017 s | 1.37 m / 0.009 s | Y / Y / Y | Second | Answer | Second |

</details>

## Reproduce

```sh
python3 -S tools/check_refinement.py
node tests/refinement.cjs
node tools/refinement.cjs
```

The first command recomputes counts from anonymous outcomes. The last repeats synthesis, ranking, controls, the prediction seal and the error table. These simulations require no traffic or recording downloads. Field sessions remain unrun.
