# How much does the sound add?

[Try the 61 clock errors](https://nazeeh111.github.io/Skyharmonic/explorer.html#benchmarks) · [Design written before the sweep](tournament-design.md) · [Rank table](../results/tournament.json) · [Independent recount](https://github.com/nazeeh111/Skyharmonic/blob/main/tools/check_tournament.py)

A five-flight test at the published receiver reference asks two questions. Can the sound identify its paired flight? Can it also recover the introduced clock shift within two seconds? **The second question is harder.** Pitch alone scores 67.95% for the flight and 53.36% for both. Ranking only by available times gives 21.70% and 1.78%. The receiver position is supplied throughout. These figures cannot establish location accuracy.

## What changed

The [previous run](clock-check.md) drew one clock error per clip and sampled competing routes. Here every one of the 40 published flyovers appears with all 61 whole-second errors from −30 to +30 s and every four-rival subset of the other 39 paths. Paths are aligned at their published event references. These are artificial contests. The candidates need not have been nearby at the same time. The same sounds and paths appear repeatedly across **200,692,440** five-way comparisons. The sample consists of **40 recordings on six days**.

All calculations used the local verified [source set](waveform-sources.json). No private receiver was located. Each 24-second cut, reference location, clock convention, pitch track and spectrum uses the [earlier method](spectrum-design.md). A supported correction needs at least 24 pitch points and valid Doppler factors on every retained frame. On 2,189 of 2,440 recording and clock combinations the paired path has at least one supported correction. Every combination stays in the denominator.

| Rule | Supported flight | Flight + time | Joint hits | Clock if given the flight | Equal-day joint |
| --- | ---: | ---: | ---: | ---: | ---: |
| Time support | 21.70% | 1.78% | 3,578,205 | 7.17% | 1.81% |
| Pitch only | 67.95% | 53.36% | 107,086,345 | 65.98% | 56.32% |
| Spectrum | 68.65% | 50.51% | 101,365,193 | 63.36% | 55.52% |
| Spectrum direction | 69.29% | 55.51% | 111,413,629 | 68.03% | 61.70% |
| Combined peak | 69.32% | 54.65% | 109,680,920 | 65.78% | 60.39% |
| Combined interval | 68.08% | 54.06% | 108,490,379 | 66.43% | 58.60% |

**Supported flight** means the paired path was ranked first and had at least one supported clock. **Flight + time** additionally requires a supported estimate within two seconds. **Clock if given the flight** asks how often that method would recover time with no rival at all. **Equal-day joint** averages the six day percentages, so the largest day no longer supplies 18 of 40 votes.

The pitch rule removes a separate constant source frequency from the predicted Doppler curve and minimizes the residual. The spectrum rule compares changes across many frequencies. The direction rule subtracts the score for motion in the opposite direction. Combined peak adds pitch and spectral scores. Combined interval sums support close to each proposed clock correction. The [formulas](tournament-design.md) fix the scales, windows, gaps and tie order.

## How far the finding travels

The planned challenger was **combined interval**. Compared with pitch alone, it gained 11,804,251 joint hits and lost 10,400,217. Both rules succeeded on 96,686,128. The net change was +1,404,034 hits, or +0.70 percentage points. Only day B1 improved. Removing B1 changes the sign. It fails the stated consistency check.

The strongest secondary joint score was **spectrum direction**, 55.51%. Its gain of +2.16 points survives every single-day exclusion, yet only two days improved. One clip explains why those observations can coexist. **Z01 alone adds 4,771,224 hits over pitch, more than the total gain of 4,327,284.** Z02 on the same day partially cancels this. Omitting just Z01 reverses the overall change to -0.23 points. This extra clip check was exploratory.

Every Δ below is a difference from pitch in percentage points. Omissions remove only the named query recordings. Their trajectories remain in the rival pool. These ranges describe the observed archive, with no assumption that its clips or days were sampled independently.

| Day | Clips | Pitch | Direction | Interval | Direction Δ | Interval Δ | Without day, direction Δ | Without day, interval Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| B1 | 3 | 24.52% | 49.98% | 45.77% | +25.46 | +21.25 | +0.27 | -0.97 |
| B2 | 2 | 73.01% | 72.09% | 70.12% | -0.91 | -2.89 | +2.32 | +0.89 |
| B3 | 3 | 83.34% | 94.05% | 83.25% | +10.71 | -0.09 | +1.46 | +0.76 |
| B4 | 3 | 49.18% | 47.22% | 46.57% | -1.97 | -2.61 | +2.49 | +0.97 |
| B5 | 11 | 60.63% | 60.12% | 58.67% | -0.51 | -1.96 | +3.17 | +1.71 |
| B6 | 18 | 47.23% | 46.74% | 47.22% | -0.49 | -0.01 | +4.32 | +1.28 |

| Rule | Lowest joint | Highest joint | Better clips | Worse clips | Omit one, min Δ | Omit one, max Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Pitch only | 50.50% at -2 s | 64.31% at -28 s | 0 | 0 | +0.00 | +0.00 |
| Spectrum direction | 52.99% at +3 s | 66.44% at -28 s | 12 | 12 | -0.23 | +4.65 |
| Combined interval | 51.31% at -1 s | 67.03% at -27 s | 13 | 14 | -1.72 | +3.07 |

## What chance means here

One uniform choice among five flights gives 20% before any support checks. A uniform choice of one flight and one of the 61 corrections has four shorter success windows at the clock boundaries. Over all 61 injected errors there are 299 within-tolerance pairs of seconds, so chance is 299 / 18,605 = 1.61%. If a guess must also have support, the corresponding flight and joint figures are 17.94% and 1.41%. These guesses leave unsupported draws as failures. They never redraw.

There are 82,251 ways to select four rivals. If the paired path beats w other paths, exactly “w choose 4” of the sets put it first. For shared wins count only rivals beaten under both rankings. This counts every set by integer arithmetic and preserves paired gains and losses. The [tests](https://github.com/nazeeh111/Skyharmonic/blob/main/tests/test_tournament.py) also count explicit subsets on small inputs. The local reconstruction cross-checks a five-way slice and the earlier sampled results.

### Change the number of candidate flights

All scores here require **both** the paired flight and the clock within two seconds.

| Flights | Sets | Time support | Pitch | Spectrum | Direction | Peak | Interval | Uniform guess | All unsupported |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 95,160 | 4.30% | 61.84% | 58.50% | 62.95% | 61.93% | 61.75% | 4.02% | 784 |
| 5 | 200,692,440 | 1.78% | 53.36% | 50.51% | 55.51% | 54.65% | 54.06% | 1.61% | 31 |
| 10 | 517,072,922,080 | 0.87% | 45.34% | 43.72% | 49.07% | 47.53% | 46.86% | 0.80% | 0 |
| 20 | 168,172,765,160,400 | 0.39% | 37.73% | 36.71% | 41.83% | 39.61% | 39.38% | 0.40% | 0 |
| 40 | 2,440 | 0.00% | 33.07% | 29.59% | 34.55% | 31.72% | 33.61% | 0.20% | 0 |

A forced choice can select a flight even when every path lacks support. This table isolates that effect for pitch. “Uniform ties” gives 1 divided by the number of flights as credit on an entirely unsupported set. The fixed tie order gave the same number of unsupported wins across methods.

| Flights | Pitch first | Supported first | Uniform ties | No-support wins |
| --- | ---: | ---: | ---: | ---: |
| 2 | 81.49% | 81.27% | 81.68% | 214 |
| 5 | 67.95% | 67.95% | 67.95% | 0 |
| 10 | 56.76% | 56.76% | 56.76% | 0 |
| 20 | 46.42% | 46.42% | 46.42% | 0 |
| 40 | 40.08% | 40.08% | 40.08% | 0 |

## Can the scores decide when to abstain?

For a screened signal, require pitch, direction and interval to name the same flight. The first rule also requires the first two time estimates to be within two seconds of the interval estimate. The stricter rule requires all three to name the same second. Both report the interval estimate. The three calculations share the same recording and paths.

| Motion | Rule | Answers | Answer rate | Wrong answers | Right if answered | False after removal | False on swap |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | Within 2 s | 131,707,706 | 65.63% | 42,711,334 | 67.57% | 121,786,539 (60.68%) | 844,518,284 (60.11%) |
| Original | Exact second | 56,046,653 | 27.93% | 17,475,501 | 68.82% | 36,857,337 (18.37%) | 267,188,276 (19.02%) |
| Reversed motion | Within 2 s | 84,003,975 | 41.86% | 84,003,975 | 0.00% | 87,326,662 (43.51%) | 590,440,154 (42.03%) |
| Reversed motion | Exact second | 2,180,220 | 1.09% | 2,180,220 | 0.00% | 2,509,142 (1.25%) | 18,534,650 (1.32%) |
| Two hours late | Within 2 s | 75,567,166 | 37.65% | 75,567,166 | 0.00% | 66,019,509 (32.90%) | 526,677,746 (37.49%) |
| Two hours late | Exact second | 4,326,110 | 2.16% | 4,326,110 | 0.00% | 2,230,976 (1.11%) | 18,511,960 (1.32%) |

For each row the original set and the four-rival removal each have 200,692,440 comparisons. Swaps pair each sound with **five unrelated** paths in 1,404,847,080 comparisons. Reversed and late motion deliberately violate the reference. **Every answer on these controls counts as wrong.** These are large false-answer rates, even with exact agreement. Neither rule decides whether to accept a field result.

The next table is a diagnostic only. It counts coincidences with the original flight label and injected second even under an invalid motion model. Reversal uses the actual frame mask. The late test shifts the trajectories by two hours. Residual interpolation support can still make that test nonempty.

| Motion | Paired support | Empty sets | Time | Pitch | Spectrum | Direction | Peak | Interval |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 2189 | 31 | 1.78% | 53.36% | 50.51% | 55.51% | 54.65% | 54.06% |
| Reversed motion | 2191 | 30 | 1.78% | 0.00% | 0.01% | 0.00% | 0.00% | 0.00% |
| Two hours late | 427 | 72,387,480 | 1.18% | 1.87% | 2.78% | 2.76% | 2.85% | 3.76% |

## Every recording

Each row represents 61 clock errors and 5,017,311 five-way sets. “Supported clocks” counts injected errors with any support on the paired path. The three percentages require both labels. Gained and lost compare interval against pitch. The last two columns count all exact-agreement answers with and without the paired flight.

| Clip | Day | Supported clocks | Pitch | Direction | Interval | Gained | Lost | Exact answers | False on removal |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Z01 | B1 | 61 | 4.58% | 99.68% | 99.66% | 4,770,558 | 0 | 0 | 24 |
| Z02 | B1 | 61 | 68.98% | 50.27% | 37.65% | 0 | 1,571,856 | 854,016 | 1,052,034 |
| Z03 | B1 | 0 | 0.00% | 0.00% | 0.00% | 0 | 0 | 8,272 | 8,272 |
| Z04 | B2 | 61 | 46.01% | 44.19% | 40.24% | 20,615 | 310,430 | 1,703,904 | 1,761,183 |
| Z05 | B2 | 61 | 100.00% | 100.00% | 100.00% | 0 | 0 | 0 | 364 |
| Z06 | B3 | 61 | 100.00% | 100.00% | 100.00% | 0 | 0 | 4,688,307 | 1,670,128 |
| Z07 | B3 | 61 | 73.75% | 99.53% | 75.09% | 88,830 | 21,420 | 0 | 16,368 |
| Z08 | B3 | 61 | 76.28% | 82.62% | 74.65% | 301,210 | 382,900 | 402,930 | 1,351,995 |
| Z09 | B4 | 61 | 3.66% | 3.13% | 5.18% | 124,950 | 49,159 | 3,185,258 | 1,213,831 |
| Z10 | B4 | 61 | 100.00% | 100.00% | 100.00% | 0 | 0 | 4,688,307 | 423,654 |
| Z11 | B4 | 61 | 43.88% | 38.52% | 34.53% | 0 | 469,102 | 1,376,534 | 1,867,415 |
| Z12 | B5 | 61 | 82.00% | 91.42% | 83.01% | 446,466 | 395,850 | 3,453,555 | 1,655,565 |
| Z13 | B5 | 61 | 100.00% | 100.00% | 99.68% | 0 | 16,206 | 4,688,307 | 557,239 |
| Z14 | B5 | 61 | 2.36% | 3.06% | 4.87% | 130,339 | 4,495 | 282,692 | 1,547,479 |
| Z15 | B5 | 61 | 100.00% | 100.00% | 100.00% | 0 | 0 | 0 | 0 |
| Z16 | B5 | 61 | 100.00% | 100.00% | 100.00% | 0 | 0 | 0 | 10,944 |
| Z17 | B5 | 54 | 0.00% | 0.00% | 0.00% | 0 | 0 | 2,145 | 0 |
| Z18 | B5 | 61 | 83.83% | 83.96% | 84.05% | 23,976 | 13,124 | 4,682,349 | 2,680,027 |
| Z19 | B5 | 61 | 100.00% | 100.00% | 99.68% | 0 | 16,206 | 4,688,307 | 1,270,194 |
| Z20 | B5 | 61 | 98.77% | 82.87% | 74.08% | 0 | 1,238,696 | 0 | 0 |
| Z21 | B5 | 0 | 0.00% | 0.00% | 0.00% | 0 | 0 | 293,979 | 293,979 |
| Z22 | B5 | 0 | 0.00% | 0.00% | 0.00% | 0 | 0 | 1,004,671 | 1,004,671 |
| Z23 | B6 | 61 | 100.00% | 4.75% | 8.20% | 0 | 4,606,056 | 0 | 2,026,772 |
| Z24 | B6 | 61 | 0.55% | 0.00% | 0.00% | 0 | 27,405 | 0 | 0 |
| Z25 | B6 | 61 | 99.83% | 91.76% | 99.35% | 0 | 23,976 | 0 | 88,831 |
| Z26 | B6 | 61 | 0.77% | 3.55% | 0.57% | 15,219 | 25,236 | 229,950 | 446,633 |
| Z27 | B6 | 61 | 50.41% | 85.85% | 85.64% | 1,912,206 | 144,710 | 0 | 303,174 |
| Z28 | B6 | 61 | 4.15% | 4.75% | 6.16% | 156,066 | 55,231 | 2,374,999 | 2,543,100 |
| Z29 | B6 | 0 | 0.00% | 0.00% | 0.00% | 0 | 0 | 1,316,127 | 1,316,127 |
| Z30 | B6 | 61 | 0.01% | 0.00% | 0.00% | 0 | 378 | 358,240 | 359,653 |
| Z31 | B6 | 61 | 100.00% | 100.00% | 100.00% | 0 | 0 | 0 | 696,842 |
| Z32 | B6 | 61 | 68.78% | 68.65% | 68.23% | 0 | 27,840 | 673,297 | 2,384,546 |
| Z33 | B6 | 61 | 100.00% | 100.00% | 100.00% | 0 | 0 | 4,688,307 | 1,644,796 |
| Z34 | B6 | 61 | 63.60% | 94.12% | 94.45% | 1,547,734 | 0 | 2,948,429 | 664,440 |
| Z35 | B6 | 61 | 24.97% | 11.64% | 7.99% | 0 | 851,645 | 2,043,742 | 2,087,228 |
| Z36 | B6 | 61 | 2.96% | 0.00% | 6.01% | 301,665 | 148,296 | 0 | 413,746 |
| Z37 | B6 | 61 | 46.33% | 87.20% | 80.71% | 1,725,330 | 0 | 0 | 679,783 |
| Z38 | B6 | 61 | 100.00% | 100.00% | 100.00% | 0 | 0 | 4,688,307 | 1,280,246 |
| Z39 | B6 | 61 | 84.48% | 84.48% | 84.94% | 23,310 | 0 | 721,722 | 1,536,054 |
| Z40 | B6 | 61 | 3.39% | 4.58% | 7.69% | 215,777 | 0 | 0 | 0 |

<details>
<summary>All 61 clock errors across the 40 recordings</summary>

Each row has 3,290,040 sets. Negative errors make the supplied time early. Gains and losses compare interval against pitch, holding the sound, clock and competing paths fixed.

| Error (s) | Supported clips | Pitch | Direction | Interval | Interval gains | Interval losses |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| -30 | 35 | 61.86% | 63.22% | 61.78% | 152,150 | 154,795 |
| -29 | 35 | 62.48% | 66.22% | 64.11% | 171,701 | 118,105 |
| -28 | 35 | 64.31% | 66.44% | 66.25% | 202,810 | 138,845 |
| -27 | 35 | 55.24% | 58.16% | 67.03% | 469,703 | 81,564 |
| -26 | 35 | 54.45% | 57.39% | 66.84% | 496,512 | 88,894 |
| -25 | 35 | 54.03% | 57.23% | 55.29% | 210,106 | 168,660 |
| -24 | 35 | 53.84% | 56.99% | 55.29% | 210,106 | 162,115 |
| -23 | 36 | 53.50% | 56.64% | 54.94% | 212,709 | 165,230 |
| -22 | 36 | 53.17% | 56.52% | 54.29% | 204,939 | 167,888 |
| -21 | 36 | 53.17% | 56.38% | 54.07% | 197,799 | 167,888 |
| -20 | 36 | 52.98% | 55.89% | 53.63% | 197,799 | 176,659 |
| -19 | 36 | 52.25% | 55.79% | 53.27% | 202,625 | 168,880 |
| -18 | 36 | 52.25% | 55.36% | 53.11% | 197,169 | 168,880 |
| -17 | 36 | 52.25% | 55.30% | 53.11% | 197,169 | 168,880 |
| -16 | 36 | 52.03% | 54.90% | 52.84% | 197,169 | 170,420 |
| -15 | 36 | 52.03% | 54.81% | 52.80% | 197,169 | 171,750 |
| -14 | 36 | 52.03% | 54.76% | 52.77% | 197,169 | 172,890 |
| -13 | 36 | 51.73% | 54.54% | 52.74% | 202,129 | 168,868 |
| -12 | 36 | 51.24% | 54.32% | 52.41% | 197,169 | 158,909 |
| -11 | 36 | 51.16% | 54.30% | 52.15% | 197,169 | 164,420 |
| -10 | 36 | 51.16% | 54.11% | 52.13% | 197,169 | 164,980 |
| -9 | 36 | 51.13% | 54.07% | 52.00% | 193,515 | 165,000 |
| -8 | 36 | 50.98% | 54.07% | 51.98% | 193,515 | 160,750 |
| -7 | 36 | 50.92% | 53.60% | 51.97% | 193,515 | 158,946 |
| -6 | 36 | 50.72% | 53.59% | 51.53% | 193,515 | 166,881 |
| -5 | 36 | 50.67% | 53.59% | 51.53% | 193,515 | 165,110 |
| -4 | 36 | 50.54% | 53.46% | 51.53% | 197,169 | 164,704 |
| -3 | 36 | 50.54% | 53.22% | 51.42% | 193,515 | 164,824 |
| -2 | 36 | 50.50% | 53.21% | 51.42% | 193,515 | 163,284 |
| -1 | 36 | 50.63% | 53.00% | 51.31% | 189,455 | 167,205 |
| +0 | 36 | 50.63% | 53.00% | 51.31% | 189,455 | 167,205 |
| +1 | 36 | 50.63% | 52.99% | 51.54% | 197,225 | 167,289 |
| +2 | 36 | 50.63% | 52.99% | 51.76% | 204,365 | 167,345 |
| +3 | 36 | 50.77% | 52.99% | 52.01% | 206,817 | 166,015 |
| +4 | 36 | 51.13% | 53.46% | 52.01% | 194,987 | 166,015 |
| +5 | 36 | 51.13% | 53.70% | 52.05% | 198,262 | 168,065 |
| +6 | 36 | 51.47% | 53.94% | 52.16% | 191,717 | 168,906 |
| +7 | 36 | 51.62% | 54.20% | 52.29% | 191,717 | 169,806 |
| +8 | 36 | 51.76% | 54.20% | 52.52% | 194,992 | 169,806 |
| +9 | 36 | 51.76% | 54.20% | 52.52% | 194,992 | 169,806 |
| +10 | 36 | 52.26% | 54.35% | 52.65% | 185,072 | 172,291 |
| +11 | 36 | 52.26% | 54.60% | 52.65% | 185,072 | 172,291 |
| +12 | 36 | 52.55% | 54.60% | 52.70% | 187,386 | 182,335 |
| +13 | 36 | 52.55% | 54.60% | 52.81% | 187,386 | 178,681 |
| +14 | 36 | 52.95% | 54.84% | 52.81% | 174,160 | 178,681 |
| +15 | 36 | 53.17% | 54.84% | 52.81% | 167,615 | 179,276 |
| +16 | 36 | 53.17% | 55.00% | 52.78% | 167,615 | 180,237 |
| +17 | 36 | 53.17% | 55.02% | 53.04% | 176,051 | 180,237 |
| +18 | 36 | 53.53% | 55.02% | 53.04% | 164,083 | 180,237 |
| +19 | 36 | 53.73% | 55.03% | 53.04% | 157,538 | 180,237 |
| +20 | 36 | 53.93% | 55.05% | 53.30% | 159,429 | 180,237 |
| +21 | 36 | 54.36% | 55.30% | 53.73% | 159,429 | 180,237 |
| +22 | 36 | 54.87% | 55.72% | 54.02% | 144,519 | 172,742 |
| +23 | 36 | 55.09% | 55.77% | 54.44% | 145,815 | 167,286 |
| +24 | 36 | 55.61% | 56.03% | 54.44% | 137,379 | 175,966 |
| +25 | 36 | 55.85% | 56.04% | 54.44% | 137,379 | 183,680 |
| +26 | 36 | 55.85% | 56.45% | 57.32% | 219,630 | 171,151 |
| +27 | 36 | 56.34% | 56.49% | 57.06% | 194,988 | 171,151 |
| +28 | 36 | 61.34% | 58.99% | 56.78% | 121,173 | 271,419 |
| +29 | 36 | 60.85% | 58.80% | 55.25% | 112,737 | 297,047 |
| +30 | 36 | 56.12% | 57.14% | 52.70% | 105,597 | 218,316 |

</details>

## Reproduce

Run `python3 -S tools/check_tournament.py` in the scorer or reproduction tree. This recomputes every count from redacted ranks, verifies their frozen input digests and cross-checks the interactive grid. Rebuilding the measurements from recordings is a separate [offline step](reproduction.md). Source recordings, paths, identifiers, nominal times and coordinates stay outside this package. A time recovered here is relative to a published convention. Unknown recorder bias, source drift, unobserved aircraft and the selection of these recordings remain open limitations.
