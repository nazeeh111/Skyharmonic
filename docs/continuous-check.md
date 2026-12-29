# What the grid missed between samples

[Explore a misleading fit](https://nazeeh111.github.io/Skyharmonic/#precision) · [Design, equations and limits](continuous-design.md) · [All 480 comparisons](../results/continuous.json) · [Earlier grid results](limits-check.md)

At ±0.50% pitch allowance the grid centres missed all six planted place and time pairs known to fit the flight paths. The nine-point grid recovered three. The continuous search found a compatible position within 250 m and two seconds of the planted one in **all six**. In three of these scenes it also found alternatives too far apart for any one answer to meet both targets.

The strongest warning came from a negative control. At ±2% the genuine pairs in scenes 104, 111 and 705 each admitted widely separated explanations. **Replacing the second sound with a different recorder’s waveform made each set small enough to fit within 250 m and two seconds.** A precise mathematical answer can have a false premise.

## What the test decides

At the stated allowance every measured sample must agree with a corrected source pitch, with an independent carrier, candidate track and speed of sound per pass. The same position and start correction must work across passes. The domain is the declared 20 km square and all real clock corrections between −30 and +30 seconds. The original probability model still works on its own sampled grid. None of these results changes its weights.

The search divides space and time together. A relaxed range of possible Doppler ratios can rule out an entire box. A box that survives may contain no solution. Only a point satisfying the full set of pitch conditions counts as a witness. The following four outcomes are mutually exclusive.

- **Bounded** means a witness exists and one position and one time could cover every remaining possibility within 250 m and two seconds. This centre may lie between disconnected possibilities.
- **Apart** means compatible witnesses already prevent that guarantee. Even the best possible common answer would fail for at least one.
- **Empty** means every box failed the relaxed test. Missing tracks, wrong associations and extraction errors can make the true input incompatible with this model.
- **Open** means the computation ended before establishing any of the other outcomes. It may have witnesses.

For space, a weighted variance over witnesses gives a lower bound on the squared worst-case error of any single point. A disc enclosing the remaining box corners gives an upper bound. For time, use half the span of the tested fits and half the span of the remaining intervals. Each stop uses the last complete level. The [mathematical argument](continuous-design.md) assumes exact arithmetic. The floating-point implementation includes numerical margins and tests. It is not formally verified.

## Twenty-four two-pass scenes at each setting

Exact counts planted positions and seconds that fit the original generating paths, evaluated only after searching. Found counts scenes with a tested witness anywhere. The next four columns partition the scenes. Median boxes counts tests through the last completed level.

| Allowance | Exact | Found | Bounded | Apart | Empty | Open | Median boxes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.25% | 2 | 6 | 5 | 0 | 17 | 2 | 733 |
| 0.50% | 6 | 7 | 3 | 4 | 16 | 1 | 833 |
| 1.00% | 9 | 10 | 1 | 8 | 14 | 1 | 1,085 |
| 2.00% | 10 | 10 | 0 | 10 | 14 | 0 | 1,401 |
| 5.00% | 10 | 11 | 0 | 11 | 13 | 0 | 1,521 |

A wider allowance can turn a bounded result into an impossible precision target. At ±0.25%, three of five bounded cases did not even fit the generating paths at their exact planted point and time. At ±2%, ten of 24 scenes had a witness, and **all ten** had conflicting alternatives. The 14 exclusions include cases where the tracked tone, measurement support or sampled speeds were inadequate.

## Six primary cases

All six had a witness near the planted pair. Counts depend on the stopping rule. The intervals bracket the minimum achievable worst-case errors under the model. The original and fine grids test only whole seconds. A continuous witness can be near the planted pair without being in the same cell or at the exact second.

| Scene | Witnesses tested successfully | Spatial radius (m) | Time radius (s) | Outcome |
| --- | ---: | ---: | ---: | --- |
| 102 | 1,343 | 151.33–216.84 | 0.952–1.348 | bounded |
| 111 | 803 | 268.74–447.57 | 1.816–3.165 | apart |
| 112 | 170 | 270.66–502.92 | 1.523–3.047 | apart |
| 702 | 8,092 | 261.92–323.51 | 1.728–2.168 | apart |
| 705 | 46 | 61.45–214.23 | 0.41–1.29 | bounded |
| 709 | 232 | 151.77–247.69 | 0.878–1.407 | bounded |

## Negative controls and changed source pitch

Each entry is Bounded / Apart / Empty / Open, out of 24. The numbers compare the original generated inputs with the first pass alone, a modulated source and all three negative controls. Displacing the tracks by two hours eliminates time support and is a weak test of acoustic discrimination.

| Condition | ±0.50% | ±2% | ±5% |
| --- | --- | --- | --- |
| First pass | 0 / 13 / 7 / 4 | 0 / 18 / 5 / 1 | 0 / 19 / 4 / 1 |
| Both passes | 3 / 4 / 16 / 1 | 0 / 10 / 14 / 0 | 0 / 11 / 13 / 0 |
| 1.2% modulation | 0 / 0 / 24 / 0 | 1 / 7 / 14 / 2 | 0 / 11 / 13 / 0 |
| Removed | 0 / 0 / 24 / 0 | 0 / 0 / 24 / 0 | 0 / 2 / 22 / 0 |
| Swapped | 0 / 0 / 24 / 0 | 3 / 2 / 19 / 0 | 0 / 10 / 14 / 0 |
| Two hours late | 0 / 0 / 24 / 0 | 0 / 0 / 24 / 0 | 0 / 0 / 24 / 0 |

At ±2%, the three bounded swaps had upper bounds of 237.00 m and 1.949 s for scene 104, 186.82 m and 1.553 s for scene 111, and 220.65 m and 1.583 s for scene 705. No common recording site generated both sounds. The [demonstration](https://nazeeh111.github.io/Skyharmonic/#precision) shows scene 111 with the original paths held fixed. Its 380 compatible samples after substitution cannot authenticate the association.

The [exact circle calculation](radius-check.md) tightened the bounds for the same last search levels. It changed none of the 480 decisions. All 12 open results remain visible there, including two tiny covers without a single confirmed fit. A [subsequent independent check](projection-check.md) starts from the whole domain and resolves those cases separately.

## Every outcome

Read the two-pass column at ±0.25%, ±0.50%, ±1%, ±2% and ±5% from left to right. The other columns use ±0.50%, ±2% and ±5%. B is bounded, A is apart, E is empty and ? is open. IDs are deterministic simulation seeds. The two groups are reused development cases.

| Seed | Both | First | Drift | Omitted | Swapped | Late |
| --- | --- | --- | --- | --- | --- | --- |
| 101 | E E E E E | A A A | E E E | E E E | E E A | E E E |
| 102 | B B A A A | A A A | E A A | E E E | E E E | E E E |
| 103 | E E E E E | E ? A | E E E | E E E | E E E | E E E |
| 104 | E ? A A A | ? A A | E ? A | E E E | E B A | E E E |
| 105 | E E E E E | E E E | E E E | E E E | E E E | E E E |
| 106 | E E E E A | A A A | E E A | E E E | E E A | E E E |
| 107 | E E E E E | ? A A | E E E | E E E | E E A | E E E |
| 108 | E E ? A A | ? A A | E B A | E E E | E E E | E E E |
| 109 | E E E E E | A A A | E E E | E E E | E E E | E E E |
| 110 | E E E E E | A A A | E E E | E E E | E E A | E E E |
| 111 | B A A A A | A A A | E A A | E E E | E B A | E E E |
| 112 | B A A A A | A A A | E A A | E E A | E E E | E E E |
| 701 | E E B A A | ? A A | E ? A | E E E | E A A | E E E |
| 702 | B A A A A | A A A | E A A | E E A | E A A | E E E |
| 703 | E E E E E | E E E | E E E | E E E | E E E | E E E |
| 704 | E E E E E | A A A | E E E | E E E | E E A | E E E |
| 705 | ? B A A A | A A A | E A A | E E E | E B A | E E E |
| 706 | ? A A A A | A A A | E A A | E E E | E E E | E E E |
| 707 | E E E E E | E A A | E E E | E E E | E E E | E E E |
| 708 | E E E E E | A A A | E E E | E E E | E E E | E E E |
| 709 | B B A A A | A A A | E A A | E E E | E E E | E E E |
| 710 | E E E E E | E E E | E E E | E E E | E E E | E E E |
| 711 | E E E E E | E E E | E E E | E E E | E E E | E E E |
| 712 | E E E E E | E E ? | E E E | E E E | E E E | E E E |

All runs together checked 1,648,024 boxes. The code tests centre and corner projections, clipped paths, endpoints, clock edges, fractional shifts and a triangle with pairwise distances below 500 m that cannot fit a 250 m disc. Run `python3 -S tools/check_continuous.py` for the public recount. Use `node tests/continuous.cjs --search`, `node tools/precision.cjs` and `node tools/continuous.cjs --check-samples` from the reproduction or scorer folder for numerical checks. The latter regenerates the nine-point grid and tests whether each sampled fit lies inside the final cover. All inputs to these checks are generated.
