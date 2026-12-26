# Recovering an artificial clock shift from the order of a tone

[Design and development choices](clock-design.md) · [Recording-level ledger](../results/prediction.json) · [Interactive results](https://nazeeh111.github.io/Skyharmonic/explorer.html#prediction)

**Can a sound identify the paired trajectory and the right second at the same time?** A timing cue can give away a flight. Instead, centre each candidate path on its own recording’s midpoint. Supply an integer timestamp error chosen uniformly from −30 to +30 seconds. Rank by how steadily the observed tone would have sounded at the source after correcting for motion. The clock search covers each integer within ±30 seconds of the supplied value.

All references are fixed. No observer location is searched. The same 40 selected signals recur in 512 five-way partitions. A random ranking has a 20% chance of winning. With equal prior weight on each whole second, a five-second interval around an interior candidate has five of 61 possible shifts. The empirical initial count below is from one fixed jitter draw for each file.

## Three questions with different denominators

1. With the paired trajectory supplied, **27 of 40** recording clocks were recovered within two seconds of their unperturbed time. Four supplied clocks were already that close. Nine fits returned the nominal time exactly, 13 missed by one second and five missed by two. Seven more were within five seconds, two missed by seven, and four lacked a supported fit at the correct path. These differences measure recovery of an injected shift. The publisher’s own clock error is unknown.
2. Choose among five paths, including the paired one. The ordered pitch comparison placed it first in **13,986 of 20,480** repeated choices. Reversing only the observed pitch order and gaps gave **4,521**. Even poor traces must pick a winner in this exercise. Ties and empty comparisons use the same independent order for all methods.
3. Require both the paired trajectory and a supported clock within two seconds. The result was **11,322 of 20,480** repeated choices, or 55.3%. Within five seconds it was 13,441, or 65.6%. With the option to abstain, a separate strict rule answered for only three recordings. It incorrectly answered 96 times when the target was absent.

| Forced first choice | Exact UTC | ±30 s |
| --- | ---: | ---: |
| Uniform guess, expected | 20.0% | 20.0% |
| Peak energy | 18.0% | 20.4% |
| Earlier archive spectrum search | 73.3% | 59.9% |
| Several tones, three comparisons pooled | 76.6% | 63.6% |
| Ordered pitch trace | 78.4% | 68.3% |
| Trace order reversed | 22.3% | 22.1% |

The ordered rule ranks automatically extracted points on the entire 24-second clip. Reversal reflects the already measured trace around the clip midpoint. The [separate middle test](prediction-check.md) fits on two outer sections, then evaluates the withheld sound. Its reversal leaves those sections intact. The controls answer different questions.

## How much did the day matter?

The first 22 signals informed the choice of error measure. We froze it before scoring the last 18 with this rule. All passages had been used in earlier related work. Day 6 is an engineering check on one reused collection. Performance on other days or recording equipment remains unknown.

| Block | Files | Earlier spectrum | Ordered | Reversed | Initial ±2 s | Fitted ±2 s | Flight and ±2 s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| B1 | 3 | 45.3% | 54.2% | 26.6% | 0 | 1 | 20.9% |
| B2 | 2 | 71.0% | 67.0% | 84.9% | 0 | 2 | 67.0% |
| B3 | 3 | 91.1% | 83.3% | 48.6% | 0 | 3 | 83.3% |
| B4 | 3 | 58.3% | 71.5% | 23.7% | 0 | 2 | 45.6% |
| B5 | 11 | 62.2% | 77.4% | 13.5% | 2 | 7 | 61.9% |
| B6 | 18 | 54.8% | 62.2% | 14.9% | 2 | 12 | 52.6% |
| First five | 22 | 64.1% | 73.3% | 27.9% | 2 | 15 | 57.4% |
| All | 40 | 59.9% | 68.3% | 22.1% | 4 | 27 | 55.3% |

Clock columns count files at the known path. Other columns count first choices within each day, with equal weight per recording. B2 contains two recordings and the reversed order won more often than the original. The ordered rule lost to the earlier search on B2 and B3. Across signals, 18 improved, 13 tied and nine worsened.

The descriptive difference from the earlier spectrum search is +8.37 percentage points, or 1,714 more hits. Resampling the six source-day blocks with replacement while holding partitions fixed gives a central 95% range of +1.03 to +13.09 points over all 46,656 ordered resamples. The small number of days, overlapping candidate sets and method development on this corpus preclude an independent generalization claim.

## Allowing no answer

Screen the signal and require a unique leader scoring above every supported non-pair outside that signal’s day. There were 36 signals passing the pitch screen. Being a supported candidate is a separate requirement. A swapped signal carries its own clock, screen, threshold and day. As in the earlier test, swaps use a donor outside the candidate group.

| Clock | Files answered | Answers | Correct | Path removed | Swapped sound | Two hours late | Reversed trace |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Exact UTC | 2 | 572 | 512 | 60 | 64 | 0 | 0 |
| ±30 s | 3 | 608 | 512 | 96 | 121 | 0 | 0 |

Each arm has 20,480 scheduled comparisons. Every primary, omission and swap group had at least one supported path. Only 13,185 late groups did. Under clock uncertainty, Z10 supplied all 512 correct accepted answers. Z02 and Z11 supplied 45 and 51 incorrect ones. The sixth day supplied none. The method can repeatedly select the wrong path. We keep it separate from the production location solver.

## Reproduction

After [preparing the research inputs](reproduction.md), run `python3 -m sky.study.prediction` offline to replay the ordered and masked experiments. Without the private inputs, `python3 -S tools/check_prediction.py` checks both clock conditions, previous baseline counts, control denominators, joint timing counts and method digests. Reproduce timing and sensor controls on generated cases with `node tests/forecast.cjs`. The anonymous records never contain the sign of an actual correction, original times, site coordinates or aircraft identifiers.
