# Can the forecast recognize its own sound?

[Swap two simulated sounds](https://nazeeh111.github.io/Skyharmonic/explorer.html#exchange) · [Fixed comparison](specificity-design.md) · [Earlier forecast results](unheard-check.md)

On the new cohort the whole-curve gain chose the correct assignment in **88.24%** of scorable pairs. The separate-interval gain chose correctly in **73.20%**. A fair coin gets 50% in expectation. Scores are conditional on the usable forecasts. Six first passes had no fit. With no reuse of sounds, both gain scores chose five of the six pairs correctly. The direct log-support score was stronger on this cohort. It was a secondary comparison. These are simulated associations, with no measured location accuracy on physical recording sites.

## A test that cancels generic advantages

Some sounds are easier to predict even with unrelated traffic. Choose two cases A and B and make forecasts without using either second sound. Score each forecast against both sounds. Add the two correct scores, then subtract the sum under the swapped assignment. A positive margin selects the original assignment. A tie gets half a point.

For example, giving sound A an extra point everywhere adds one point to each total. The same holds for any fixed forecast advantage. Both cancel. The remaining comparison asks which forecast prefers which sound. This step uses a labelled simulation to measure discrimination. It does not identify an individual or a recording site.

A small example shows what separate distributions can miss. One model offers a pitch drop of 5% followed by 20%, or the reverse, with equal weight. Another offers two 5% drops or two 20% drops, again with equal weight. Both intervals have identical individual distributions. Only the first model offers a 5% drop followed by a 20% drop.

The earlier forecast scores each of 17 intervals separately. The new calculation requires the same flight, place, clock and sound speed to generate all changes on a curve. A curve receives the exponential of minus twice its mean squared log-ratio error divided by 0.022². We average these weights over all complete curves before taking a logarithm. This preserves dependence across the curve. The scale is a heuristic. Neighbouring pitch changes overlap.

**Interval gain** subtracts the joint interval loss from traffic-only loss. **Whole-curve gain** subtracts traffic log support from joint log support. The two additional comparisons use the negative joint interval loss and the joint log support directly. Higher is better for every row. Scores are stored to six decimal places, then compared as integers. The primary comparison was set before generating the new cohort.

## New cases

18 of 24 cases supplied both a usable first grid and 17 measured changes. That yields 153 different pairs, including 6 disjoint pairs from the original consecutive roster. Whole-curve gain had +23 correct assignments relative to interval gain. It passes the planned check of a positive change overall and after removing each individual case. The net changes after exclusion ranged from +10 to +27 pairs.

| Score | Correct | Tie | Wrong | All | Disjoint | Drop one case | Sound first | Forecast first |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Interval gain | 112 | 0 | 41 | 73.20% | 83.33% | 69.85%–80.15% | 3 | 1 |
| Whole-curve gain | 135 | 0 | 18 | 88.24% | 83.33% | 86.76%–91.18% | 2 | 3 |
| Interval score | 124 | 0 | 29 | 81.05% | 83.33% | 78.68%–85.29% | 1 | 1 |
| Curve score | 148 | 0 | 5 | 96.73% | 100.00% | 96.32%–98.53% | 3 | 5 |

The last two columns count strict first-place retrievals out of 18 eligible cases. One ranks the correct sound within a row of candidate sounds. The other ranks the correct forecast for one fixed sound. They are harder than deciding between two assignments. Even a good pairwise result need not identify a unique source.

| Score | Paired mean minus random | SD of random mean |
| --- | ---: | ---: |
| marginal | 0.1393 | 0.0543 |
| coherent | 3.5945 | 1.3940 |
| absolute | 0.1916 | 0.0585 |
| log | 5.3862 | 1.5755 |

The second table uses the exact mean and standard deviation of the average for random bijections. Units vary by row. Marginal and absolute are in pitch-change percentage points, coherent and log in natural logarithms of model support. These are diagnostics against relabelling. No population uncertainty is inferred.

<details>
<summary>All 24 scheduled cases and the timing control</summary>

| Case | Outcome | Intervals | Whole curves | Rotations ≥ original | Top rotation | Rank of sound |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 9201 | anchor | — | — | — | — | — |
| 9202 | graded | 17.65% | 94.12% | 9 | 15 | 3 |
| 9203 | graded | 58.82% | 88.24% | 7 | 10 | 4 |
| 9204 | anchor | — | — | — | — | — |
| 9205 | graded | 88.24% | 94.12% | 0 | 1 | 3 |
| 9206 | graded | 70.59% | 94.12% | 6 | 13 | 2 |
| 9207 | graded | 88.24% | 82.35% | 2 | 1 | 2 |
| 9208 | graded | 64.71% | 88.24% | 6 | 14 | 7 |
| 9209 | graded | 64.71% | 100.00% | 8 | 15 | 2 |
| 9210 | anchor | — | — | — | — | — |
| 9211 | anchor | — | — | — | — | — |
| 9212 | graded | 82.35% | 82.35% | 11 | 13 | 6 |
| 9213 | graded | 100.00% | 94.12% | 0 | 16 | 3 |
| 9214 | graded | 88.24% | 64.71% | 2 | 16 | 2 |
| 9215 | graded | 88.24% | 94.12% | 2 | 16 | 1 |
| 9216 | anchor | — | — | — | — | — |
| 9217 | graded | 41.18% | 82.35% | 16 | 8 | 5 |
| 9218 | graded | 94.12% | 100.00% | 5 | 4 | 1 |
| 9219 | anchor | — | — | — | — | — |
| 9220 | graded | 76.47% | 82.35% | 3 | 2 | 4 |
| 9221 | graded | 70.59% | 88.24% | 1 | 3 | 4 |
| 9222 | graded | 64.71% | 82.35% | 8 | 12 | 4 |
| 9223 | graded | 70.59% | 82.35% | 1 | 11 | 6 |
| 9224 | graded | 88.24% | 94.12% | 0 | 1 | 2 |

Only 3 cases put their true timing strictly ahead of all 16 nonzero rotations of that same sequence. Each row percentage uses all other eligible cases once. A rotation can disrupt the measured sequence in a physically impossible way. It cannot measure the probability that two clips have a common recorder.

</details>

[Every crossed score](../results/specificity-new.json) · Forecast seal `c55565dd371ce8939757f73554f463037e432af924e48f859515cbaf6030a1bd`

## Discovery cases

23 of 24 cases supplied both a usable first grid and 17 measured changes. That yields 253 different pairs, including 11 disjoint pairs from the original consecutive roster. Whole-curve gain had +18 correct assignments relative to interval gain. It passes the planned check of a positive change overall and after removing each individual case. The net changes after exclusion ranged from +8 to +21 pairs.

| Score | Correct | Tie | Wrong | All | Disjoint | Drop one case | Sound first | Forecast first |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Interval gain | 202 | 0 | 51 | 79.84% | 81.82% | 77.92%–83.55% | 1 | 2 |
| Whole-curve gain | 220 | 0 | 33 | 86.96% | 81.82% | 85.71%–89.18% | 6 | 2 |
| Interval score | 210 | 0 | 43 | 83.00% | 81.82% | 81.39%–86.15% | 1 | 2 |
| Curve score | 249 | 0 | 4 | 98.42% | 100.00% | 98.27%–99.13% | 4 | 5 |

The last two columns count strict first-place retrievals out of 23 eligible cases. One ranks the correct sound within a row of candidate sounds. The other ranks the correct forecast for one fixed sound. They are harder than deciding between two assignments. Even a good pairwise result need not identify a unique source.

| Score | Paired mean minus random | SD of random mean |
| --- | ---: | ---: |
| marginal | 0.2475 | 0.0647 |
| coherent | 3.1823 | 0.8846 |
| absolute | 0.2797 | 0.0681 |
| log | 4.2743 | 0.9760 |

The second table uses the exact mean and standard deviation of the average for random bijections. Units vary by row. Marginal and absolute are in pitch-change percentage points, coherent and log in natural logarithms of model support. These are diagnostics against relabelling. No population uncertainty is inferred.

<details>
<summary>All 24 scheduled cases and the timing control</summary>

| Case | Outcome | Intervals | Whole curves | Rotations ≥ original | Top rotation | Rank of sound |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 8201 | graded | 81.82% | 77.27% | 9 | 4 | 18 |
| 8202 | anchor | — | — | — | — | — |
| 8203 | graded | 72.73% | 86.36% | 9 | 10 | 3 |
| 8204 | graded | 45.45% | 63.64% | 5 | 9 | 15 |
| 8205 | graded | 95.45% | 81.82% | 5 | 1 | 5 |
| 8206 | graded | 72.73% | 86.36% | 0 | 1 | 3 |
| 8207 | graded | 86.36% | 100.00% | 0 | 1 | 4 |
| 8208 | graded | 90.91% | 81.82% | 5 | 14 | 6 |
| 8209 | graded | 90.91% | 100.00% | 1 | 1 | 1 |
| 8210 | graded | 81.82% | 90.91% | 1 | 1 | 7 |
| 8211 | graded | 86.36% | 100.00% | 0 | 1 | 3 |
| 8212 | graded | 81.82% | 81.82% | 7 | 2 | 2 |
| 8213 | graded | 81.82% | 77.27% | 1 | 13 | 7 |
| 8214 | graded | 77.27% | 63.64% | 0 | 16 | 14 |
| 8215 | graded | 90.91% | 100.00% | 0 | 1 | 1 |
| 8216 | graded | 40.91% | 86.36% | 1 | 16 | 4 |
| 8217 | graded | 95.45% | 100.00% | 2 | 16 | 4 |
| 8218 | graded | 72.73% | 95.45% | 0 | 15 | 3 |
| 8219 | graded | 100.00% | 100.00% | 1 | 16 | 1 |
| 8220 | graded | 50.00% | 68.18% | 12 | 4 | 14 |
| 8221 | graded | 86.36% | 100.00% | 2 | 13 | 1 |
| 8222 | graded | 77.27% | 100.00% | 0 | 1 | 1 |
| 8223 | graded | 77.27% | 63.64% | 6 | 14 | 6 |
| 8224 | graded | 100.00% | 95.45% | 2 | 16 | 1 |

Only 7 cases put their true timing strictly ahead of all 16 nonzero rotations of that same sequence. Each row percentage uses all other eligible cases once. A rotation can disrupt the measured sequence in a physically impossible way. It cannot measure the probability that two clips have a common recorder.

</details>

[Every crossed score](../results/specificity-discovery.json) · Forecast seal `5270b36fdd91af7732ab9735f71052a0a99f58f98cfa337fe7c07a8092a2ecef`

## How the comparison was checked

The discovery cohort reused the earlier [turning trajectories](turning-check.md). Every eligible original score and cyclic swap was checked against the earlier result. The second cohort uses the same generator family with 24 new seeds. All forecasts in a group were fixed before grading any of its second sounds. Material is deterministic and local, with no external preregistration or independent custodian.

The random-assignment calculation subtracts each row and column average from a score and adds the grand average once. For n cases, summing the squared residuals and dividing by n − 1 gives the exact variance of a randomly assigned total. Divide by n² for the variance of its mean. The test enumerates all permutations through seven rows on small fixtures. This avoids treating every overlapping pair as independent.

```sh
python3 -S tools/check_specificity.py
python3 -S -m unittest tests.test_specificity
node tests/specificity.cjs
node tools/specificity.cjs
```

The browser's original estimate, alternative regions and no-match decisions remain unchanged. Review the [field requirements](protocol/field.md) before applying any experimental result.
