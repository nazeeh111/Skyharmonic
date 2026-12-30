# Could one answer survive a missing pass?

[Try it](https://nazeeh111.github.io/Skyharmonic/#reach) · [Why nine footprints suffice](reach-math.md) · [Design](reach-design.md) · [All 216 decisions](../results/reach.json) · [New channels and clock errors](reference-check.md)

**One answer must cover the same place and time together.** Choose two passes in the teaching example. The best 250 m disk and two-second tolerance cover all the model weight. Now allow either pass to disappear. The best single answer then covers just 3.04% in its weakest comparison. Selecting three passes raises that minimum to 67.15%. This is an example of model concentration, measured on a simulation.

The instrument tries every possible centre using nine repeating disk shapes and 57 five-second windows. A centre can fall between supported positions. The original answer, abstention and every possible region stay intact. The solver receives only weighted grids. An independent test sums the teaching example with exact rational arithmetic.

## Twenty-four unfamiliar triples

These cases use curved flights and a third independent flight translated to the same simulated site and clock. The estimator saw no truth keys. Answers and both candidate centres were fixed before grading. Every row starts with 24 scheduled cases. Hits require a position within 250 m and a time within two seconds, both inclusive.

| Passes | Answered | Declined | Grid hits | Best full hits | Worst-deletion hits |
| --- | ---: | ---: | ---: | ---: | ---: |
| One pass | 20 | 4 | 1 | 2 | — |
| Two passes | 10 | 14 | 7 | 8 | 9 |
| Three passes | 7 | 17 | 5 | 7 | 7 |

The first grid point hit on **7 of 10** two-pass answers. The centre maximizing the weakest comparison hit on **9 of 10**. With three passes both proposed centres hit on **7 of 7** answers. The full denominator is still 24. The two- and three-pass models both answered with usable deletion checks in 7 cases. The weakest share rose in 7, fell in 0 and tied in 0. Adding a flight can cost an answer.

## Does a high score establish correctness?

Each entry in the last four columns is **count at or above the threshold / wrong among those**. Full means the best share with all passes. The last two columns use the largest minimum share over that fit and all one-pass omissions at the same centre. For an intact comparison the error refers to that specific proposed centre. Every control answer is a false association by construction. A dash means there was no deletion comparison to score.

| Scenario | Answered | Full ≥50% | Full ≥90% | Minimum ≥50% | Minimum ≥90% |
| --- | ---: | ---: | ---: | ---: | ---: |
| One pass | 20 | 0 / 0 | 0 / 0 | — | — |
| Two passes | 10 | 9 / 1 | 5 / 0 | 0 / 0 | 0 / 0 |
| Three passes | 7 | 7 / 0 | 6 / 0 | 4 / 0 | 2 / 0 |
| Removed · 2 | 0 | 0 / 0 | 0 / 0 | — | — |
| Removed · 3 | 0 | 0 / 0 | 0 / 0 | — | — |
| Swapped · 2 | 2 | 2 / 2 | 2 / 2 | 0 / 0 | 0 / 0 |
| Swapped · 3 | 1 | 1 / 1 | 1 / 1 | 0 / 0 | 0 / 0 |
| Clock fault · 2 | 4 | 4 / 4 | 2 / 2 | 0 / 0 | 0 / 0 |
| Clock fault · 3 | 0 | 0 / 0 | 0 / 0 | — | — |

Replacing one sound with another simulated site's sound gave 1 false three-pass answer. It reached 90% in the complete fit. On three intact passes, the 50% minimum rule retained only 4 of the original 24 attempts. The matcher adopts no threshold from this analysis. The tests share recordings and errors. These outcomes cannot estimate field reliability.

<details>
<summary>Every scheduled case, including failures</summary>

Read each cell as full share / highest minimum after allowing one omission. A failed pass has no usable grid. No overlap means the shared-fit gate declined. Two and three denote the number of passes. The clock fault shifts the reports of pass two by four seconds.

| Case | One pass | Two passes | Three passes |
| --- | ---: | ---: | ---: |
| 10201 | 4.86% / — | 100% / 2.39% | 100% / 31.84% |
| 10202 | Pass 1 failed | Pass 1 failed | Pass 1 failed |
| 10203 | 3.46% / — | 71.63% / 1.86% | 100% / 71.48% |
| 10204 | 3.25% / — | 40.90% / 2.02% | 100% / 40.23% |
| 10205 | 3.89% / — | 100% / 3.31% | 100% / 55.94% |
| 10206 | 5.13% / — | No overlap | No overlap |
| 10207 | 4.06% / — | 70.30% / 2.97% | 84.73% / 23.24% |
| 10208 | 3.13% / — | Pass 2 failed | Pass 2 failed |
| 10209 | 2.90% / — | Pass 2 failed | Pass 2 failed |
| 10210 | 2.74% / — | 100% / 2.30% | 100% / 100% |
| 10211 | 3.50% / — | 87.57% / 2.35% | No overlap |
| 10212 | Pass 1 failed | Pass 1 failed | Pass 1 failed |
| 10213 | Pass 1 failed | Pass 1 failed | Pass 1 failed |
| 10214 | 6.24% / — | No overlap | No overlap |
| 10215 | 3.38% / — | 100% / 2.60% | No overlap |
| 10216 | 11.67% / — | No overlap | No overlap |
| 10217 | 5.91% / — | Pass 2 failed | Pass 2 failed |
| 10218 | 11.00% / — | 86.57% / 2.75% | No overlap |
| 10219 | 3.19% / — | Pass 2 failed | Pass 2 failed |
| 10220 | 2.47% / — | 100% / 1.99% | 100% / 100% |
| 10221 | 3.83% / — | No overlap | No overlap |
| 10222 | 4.90% / — | Pass 2 failed | Pass 2 failed |
| 10223 | 11.90% / — | Pass 2 failed | Pass 2 failed |
| 10224 | Pass 1 failed | Pass 1 failed | Pass 1 failed |

| Case | Removed · 2 | Removed · 3 | Swapped · 2 | Swapped · 3 |
| --- | ---: | ---: | ---: | ---: |
| 10201 | No overlap | No overlap | Pass 2 failed | Pass 2 failed |
| 10202 | Pass 1 failed | Pass 1 failed | Pass 1 failed | Pass 1 failed |
| 10203 | No overlap | No overlap | Pass 2 failed | Pass 2 failed |
| 10204 | Pass 2 failed | Pass 2 failed | 100% / 2.32% | No overlap |
| 10205 | No overlap | No overlap | Pass 2 failed | Pass 2 failed |
| 10206 | Pass 2 failed | Pass 2 failed | 100% / 3.29% | 100% / 13.41% |
| 10207 | Pass 2 failed | Pass 2 failed | Pass 2 failed | Pass 2 failed |
| 10208 | Pass 2 failed | Pass 2 failed | Pass 2 failed | Pass 2 failed |
| 10209 | Pass 2 failed | Pass 2 failed | Pass 2 failed | Pass 2 failed |
| 10210 | No overlap | No overlap | No overlap | No overlap |
| 10211 | No overlap | No overlap | Pass 2 failed | Pass 2 failed |
| 10212 | Pass 1 failed | Pass 1 failed | Pass 1 failed | Pass 1 failed |
| 10213 | Pass 1 failed | Pass 1 failed | Pass 1 failed | Pass 1 failed |
| 10214 | Pass 2 failed | Pass 2 failed | No overlap | No overlap |
| 10215 | Pass 2 failed | Pass 2 failed | No overlap | No overlap |
| 10216 | No overlap | No overlap | Pass 2 failed | Pass 2 failed |
| 10217 | Pass 2 failed | Pass 2 failed | Pass 2 failed | Pass 2 failed |
| 10218 | Pass 2 failed | Pass 2 failed | Pass 2 failed | Pass 2 failed |
| 10219 | Pass 2 failed | Pass 2 failed | Pass 2 failed | Pass 2 failed |
| 10220 | Pass 2 failed | Pass 2 failed | Pass 2 failed | Pass 2 failed |
| 10221 | Pass 2 failed | Pass 2 failed | Pass 2 failed | Pass 2 failed |
| 10222 | Pass 2 failed | Pass 2 failed | Pass 2 failed | Pass 2 failed |
| 10223 | Pass 2 failed | Pass 2 failed | Pass 2 failed | Pass 2 failed |
| 10224 | Pass 1 failed | Pass 1 failed | Pass 1 failed | Pass 1 failed |

| Case | Clock fault · 2 | Clock fault · 3 |
| --- | ---: | ---: |
| 10201 | 100% / 2.36% | No overlap |
| 10202 | Pass 1 failed | Pass 1 failed |
| 10203 | No overlap | No overlap |
| 10204 | 63.29% / 2.10% | No overlap |
| 10205 | No overlap | No overlap |
| 10206 | No overlap | No overlap |
| 10207 | No overlap | No overlap |
| 10208 | Pass 2 failed | Pass 2 failed |
| 10209 | Pass 2 failed | Pass 2 failed |
| 10210 | No overlap | No overlap |
| 10211 | 53.26% / 1.94% | No overlap |
| 10212 | Pass 1 failed | Pass 1 failed |
| 10213 | Pass 1 failed | Pass 1 failed |
| 10214 | No overlap | No overlap |
| 10215 | 100% / 2.60% | No overlap |
| 10216 | No overlap | No overlap |
| 10217 | Pass 2 failed | Pass 2 failed |
| 10218 | No overlap | No overlap |
| 10219 | Pass 2 failed | Pass 2 failed |
| 10220 | No overlap | No overlap |
| 10221 | No overlap | No overlap |
| 10222 | Pass 2 failed | Pass 2 failed |
| 10223 | Pass 2 failed | Pass 2 failed |
| 10224 | Pass 1 failed | Pass 1 failed |

</details>

## Reproduce

Run `python3 -S tools/check_reach.py`, `python3 -S -m unittest tests.test_reach` and `node tests/reach.cjs`. For full waveform regeneration use `python3 -S tools/repeat.py precision` or `node tools/reach.cjs`. The [ledger](../results/reach.json) stores errors in centimetres and milliseconds rounded upward, model shares in billionths and one commitment per case. The three errors are for the grid point, full centre and worst-deletion centre. No real site or audio enters.

Forecast commitment `7f2f4c48bd472b2975be9252b9f76c7944c57a8080d1a9c760d9a7bfd502e91a`
