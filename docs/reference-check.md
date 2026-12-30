# The clocks can agree and still be wrong

[Try a common error](https://nazeeh111.github.io/Skyharmonic/#clock-bias) · [Design before scoring](reference-design.md) · [Earlier trials](reach-check.md) · [Every decision](../results/reference.json)

**A common timestamp bias cannot be diagnosed by better pitch fitting alone.** If the true time of every aircraft observation and the true recording start all move three seconds in the same direction, their differences stay the same. The same flight positions enter the acoustic calculation and the same samples reach the recorder. Leave each reported timestamp unchanged under a corresponding bias. These worlds look identical to the solver. Their extreme start times differ by six seconds, so a single start estimate cannot be within two seconds of both.

This is a controlled ambiguity. It does not claim that real flight services have a three-second error. Receiving an accurate observation late is different from receiving an inaccurate timestamp.

## New waveforms and altered audio

Repeat the three-flight construction on 48 new generated sessions. Alter a copy with two echoes, a filter, mild saturation and quantization. Keep the original aircraft, times and sounds underneath. Freeze all 192 decisions before grading. The channel change is a reproducible stress test. It does not represent a measured phone or microphone.

| Condition | Answers | Declines | Grid hits | Full hits | Omission checks | Omission hits | ≥50% | Hits ≥50% |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original · 2 | 21 | 27 | 19 | 19 | 21 | 18 | 0 | 0 |
| Original · 3 | 12 | 36 | 12 | 11 | 12 | 12 | 11 | 11 |
| Altered · 2 | 19 | 29 | 18 | 18 | 19 | 16 | 0 | 0 |
| Altered · 3 | 12 | 36 | 12 | 12 | 12 | 11 | 10 | 10 |

Each row starts from 48 attempts. A hit needs both 250 m and two seconds. Full and omission refer to the centres that maximize the covered weight in the complete fit or in the weakest fit including all one-pass omissions. A declined omission supplies no score. The final two columns count the subset retaining at least half the weight even under omission, followed by hits within it. With three altered passes the rule retained **10 of 48** attempts. All 10 retained choices hit both targets at the nominal clock. The unfiltered grid already hit on all 12 answers, including the ones this filter would remove. The omission centre lost one hit. This experiment supplies no evidence that the filter improves accuracy here. It is not applied to the app’s answers.

### Same answering cases in both channels

| Passes | Common answers | Original hits | Altered hits | Both checks available |
| --- | ---: | ---: | ---: | ---: |
| 2 | 19 | 18 / 18 / 16 | 18 / 18 / 16 | 19 |
| 3 | 11 | 11 / 10 / 11 | 11 / 11 / 11 | 11 |

The three hit counts refer to the grid point, full centre and omission centre in order. The last column reports cases for which both omission centres were available. The two channels and both pass counts reuse sessions.

## Which true clock would the answer hit?

Each cell gives the hit count for true offsets of **−3 / 0 / +3 seconds** from the original reference. The results at zero repeat the original labels. Each row repeats the same observations under alternate time labels.

| Condition | Grid | Full | Omission | Subset ≥50% |
| --- | ---: | ---: | ---: | ---: |
| Original · 2 | 2 / 19 / 2 | 1 / 19 / 0 | 2 / 18 / 3 | 0 / 0 / 0 |
| Original · 3 | 1 / 12 / 2 | 0 / 11 / 1 | 1 / 12 / 0 | 1 / 11 / 0 |
| Altered · 2 | 2 / 18 / 2 | 1 / 18 / 0 | 3 / 16 / 2 | 0 / 0 / 0 |
| Altered · 3 | 0 / 12 / 2 | 0 / 12 / 1 | 2 / 11 / 0 | 2 / 10 / 0 |

The shifted hypotheses stay within the ±30 s search interval because the original simulated corrections lie within ±27 seconds. The verifier checks that no single answer hits both extremes.

## A continuous clock check on a discrete grid

Fix the place supplied by the best full disk. For a chosen start, find the least weight inside the disk and within two seconds as the shared bias moves over every possible value in the selected range. Then maximize this minimum over all starts at that place. Finally ignore the place restriction to obtain a ceiling for any single answer. Preserve the original total even when a shifted sample crosses the declared edge. These are conditional weight summaries, never corrections or empirical success probabilities.

| Bound | Keep start | Best start here | Any place, upper bound |
| --- | ---: | ---: | ---: |
| ±0 s | 97.02% | 97.02% | 99.30% |
| ±0.5 s | 94.55% | 97.02% | 98.53% |
| ±1 s | 94.55% | 96.55% | 97.25% |
| ±2 s | 82.17% | 82.88% | 84.68% |
| ±2.5 s | 0.46% | 14.14% | 15.32% |
| ±3 s | 0.46% | 2.47% | 3.17% |
| ±5 s | 0.00% | 0.00% | 0.00% |

Averages over 12 complete answers for three altered passes. The interval is continuous. No grid of trial biases is used to choose the worst one.

### Why the bound changes abruptly

The original weights occur at integer seconds. A closed two-second tolerance covers five integers when centred on an integer. For a centre strictly between j and j + 1, it covers only j − 1 through j + 2. At the breakpoints the covered set includes the sets on either side. A positive-length interval therefore takes its minimum on at least one open cell it intersects.

A possible bias of ±b spans 2b seconds. It intersects at least the next whole number of open cells above or equal to 2b. To maximize the minimum, test consecutive blocks of that many cells. A bias interval centred on the block midpoint fits inside it. Removing extra cells cannot reduce a minimum. At the boundaries of the declared window the extra outer cells contain no additional weight. A block can slide toward the interior until its midpoint is in the allowed range. At zero bias, test integer starts directly.

If b exceeds two seconds, the two extreme tolerance windows no longer overlap. Their weights sum to at most one, so a single answer cannot keep more than half in the worse extreme. More generally, for positive b one can pack the rounded-up value of b / 2 disjoint windows. The ceiling is the reciprocal of that count. At b exactly two seconds a boundary sample can still belong to both extreme windows.

<details>
<summary>All 48 sessions at the nominal clock</summary>

Each cell lists the three joint outcomes in order, followed by the minimum share. Pass numbers identify the failed grid. A conflict means the joint gate declined. The full [machine-readable record](../results/reference.json) includes each bias bound and alternate clock.

| Case | Original · 2 | Original · 3 | Altered · 2 | Altered · 3 |
| --- | ---: | ---: | ---: | ---: |
| 20201 | hit / hit / hit · 2.05% | hit / hit / hit · 60.13% | hit / hit / hit · 2.05% | hit / hit / hit · 62.61% |
| 20202 | pass1 | pass1 | pass1 | pass1 |
| 20203 | conflict | conflict | conflict | conflict |
| 20204 | pass1 | pass1 | pass1 | pass1 |
| 20205 | conflict | conflict | conflict | conflict |
| 20206 | hit / hit / hit · 3.05% | conflict | hit / hit / hit · 3.09% | conflict |
| 20207 | pass1 | pass1 | pass1 | pass1 |
| 20208 | pass2 | pass2 | pass2 | pass2 |
| 20209 | hit / hit / hit · 5.05% | hit / hit / hit · 50.10% | hit / hit / hit · 4.90% | hit / hit / hit · 55.34% |
| 20210 | hit / hit / hit · 3.50% | conflict | hit / hit / hit · 3.01% | conflict |
| 20211 | conflict | conflict | conflict | conflict |
| 20212 | conflict | conflict | pass2 | pass2 |
| 20213 | conflict | pass3 | conflict | pass3 |
| 20214 | conflict | conflict | conflict | conflict |
| 20215 | conflict | conflict | conflict | pass3 |
| 20216 | miss / miss / hit · 2.01% | conflict | conflict | conflict |
| 20217 | hit / hit / hit · 1.42% | hit / hit / hit · 61.18% | hit / hit / hit · 1.41% | hit / hit / hit · 61.04% |
| 20218 | hit / hit / hit · 1.90% | hit / hit / hit · 64.59% | hit / hit / miss · 1.66% | hit / hit / hit · 65.49% |
| 20219 | conflict | conflict | conflict | conflict |
| 20220 | pass1 | pass1 | pass1 | pass1 |
| 20221 | hit / hit / hit · 3.09% | hit / hit / hit · 60.69% | hit / hit / hit · 3.34% | hit / hit / hit · 62.02% |
| 20222 | hit / hit / hit · 3.75% | conflict | hit / hit / miss · 2.78% | conflict |
| 20223 | hit / hit / hit · 1.54% | hit / hit / hit · 100% | conflict | conflict |
| 20224 | hit / hit / miss · 3.97% | hit / hit / hit · 89.06% | hit / hit / hit · 3.92% | hit / hit / hit · 88.97% |
| 20225 | conflict | conflict | pass2 | pass2 |
| 20226 | hit / hit / miss · 2.93% | hit / miss / hit · 93.71% | hit / hit / miss · 3.05% | hit / hit / hit · 93.31% |
| 20227 | pass1 | pass1 | pass1 | pass1 |
| 20228 | hit / hit / hit · 2.14% | conflict | hit / hit / hit · 2.11% | conflict |
| 20229 | conflict | conflict | pass2 | pass2 |
| 20230 | hit / hit / hit · 1.17% | hit / hit / hit · 35.81% | hit / hit / hit · 1.18% | hit / hit / hit · 34.17% |
| 20231 | hit / hit / hit · 3.09% | hit / hit / hit · 69.51% | hit / hit / hit · 3.04% | hit / hit / hit · 69.49% |
| 20232 | hit / hit / hit · 3.01% | pass3 | hit / hit / hit · 3.43% | pass3 |
| 20233 | conflict | conflict | conflict | conflict |
| 20234 | pass2 | pass2 | pass2 | pass2 |
| 20235 | pass1 | pass1 | pass1 | pass1 |
| 20236 | hit / hit / hit · 3.60% | hit / hit / hit · 81.78% | hit / hit / hit · 3.43% | hit / hit / hit · 81.66% |
| 20237 | miss / miss / miss · 1.84% | conflict | miss / miss / hit · 1.76% | hit / hit / miss · 27.06% |
| 20238 | hit / hit / hit · 0.73% | conflict | hit / hit / hit · 0.71% | conflict |
| 20239 | pass1 | pass1 | pass1 | pass1 |
| 20240 | pass2 | pass2 | pass2 | pass2 |
| 20241 | conflict | conflict | conflict | conflict |
| 20242 | conflict | conflict | conflict | conflict |
| 20243 | conflict | pass3 | conflict | pass3 |
| 20244 | hit / hit / hit · 3.46% | pass3 | hit / hit / hit · 3.70% | pass3 |
| 20245 | pass1 | pass1 | pass1 | pass1 |
| 20246 | hit / hit / hit · 3.33% | hit / hit / hit · 75.63% | hit / hit / hit · 3.36% | hit / hit / hit · 67.69% |
| 20247 | pass2 | pass2 | pass2 | pass2 |
| 20248 | pass1 | pass1 | pass1 | pass1 |

</details>

## Reproduce

Use `python3 -S tools/check_reference.py`, `python3 -S -m unittest tests.test_reference` and `node tests/reference.cjs`. A second calculation evaluates boundary events and the intervening open intervals in 400 numerical checks. Rebuild predictions using `python3 -S tools/repeat.py clocks` or `node tools/reference.cjs`. Each error row contains centimetres, milliseconds and three hit indicators for the alternate clocks. Fractions are stored in billionths. No source file contains field observations.

Forecast commitment `9e48f2fdb70c1dd04477a1b0207589148247945e0f1be998bd144a061b40eec4`
