# The same traffic at four virtual sites

[Change the schedule](https://nazeeh111.github.io/Skyharmonic/explorer.html#assignment) · [Design](allocation-design.md) · [128 outcomes and exact counts](../results/allocation.json) · [Independent recount](https://github.com/nazeeh111/Skyharmonic/blob/main/tools/check_allocation.py)

All four windows that could produce an answer in the [original replay](choice-check.md) were assigned to S4. Was that just the time of day? We repeated **every window at all four virtual sites**. S4 had 15 windows with some acceptable combination of up to three usable passes. The other sites had none. The association with site therefore survives matching on time in this simulation. There is no estimate of the corresponding effect at real sites.

## Hold the clock and traffic fixed

The data cover one civil traffic day near SFO, 15 December 2026 UTC. Give each generated position the same received forecasts, six-second delay, window clock error, flight ordering and measurement error draws within a window. Moving a virtual receiver can change the closest observed flight segment, the range and speed used to generate the observation and whether the measurement passes the gate.

The original 32 windows occupy one diagonal of this 32-by-4 table. All original assignments, inspection counts, accepted estimates, errors and subset counts had to agree with the first replay. Each virtual position uses the same 20 km square and ±30 second search. We used the original forecasts throughout. An early run lacked an empty lookup for updated paths. After adding it explicitly we restarted before analyzing the crossed scores. The completed run sealed all 128 sets of predictions before computing further distances.

## Site differences on matched windows

Numbers under S1 through S4 count windows out of 32, using that site throughout. The last three columns partition the 32 windows. Mixed means at least one recorder had the opportunity and at least one other did not. None and All mean the sites agreed.

| Hindsight condition | S1 | S2 | S3 | S4 | Mixed | None | All |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Any usable observation | 14 | 6 | 7 | 26 | 25 | 3 | 4 |
| Any accepted answer | 0 | 0 | 0 | 15 | 15 | 17 | 0 |
| Accepted within 1 km | 0 | 0 | 0 | 3 | 3 | 29 | 0 |
| Accepted within 250 m | 0 | 0 | 0 | 0 | 0 | 32 | 0 |

Across these 128 site and window pairs, 53 had any usable observation. The exhaustive three-inspection comparison evaluated 1,536 nonempty subsets. S4 accounted for 1,433 of them. Just three of its windows had an accepted estimate within 1 km. **No subset at any site produced an accepted answer within 250 m.** Hindsight can ignore a bad pass before spending a slot, an advantage unavailable to the actual selectors.

## The full sensitivity to assignment

For a schedule, select one recorder in each 45-minute window, using each recorder exactly eight times. The 32 windows remain in their original order. There are 32! / (8!)⁴ = **99,561,092,450,391,000** assignments. The exclamation mark means multiply all integers from one through the preceding number. We counted all assignments exactly by combining partial schedules with the same site totals and success count. The observed column is the original assignment. The mean and median weight all assignments equally.

| Condition | Observed | Minimum | Mean | Median | Maximum |
| --- | ---: | ---: | ---: | ---: | ---: |
| Any usable observation | 15 | 4 | 13.25 | 13 | 23 |
| Any accepted answer | 4 | 0 | 3.75 | 4 | 8 |
| Accepted within 1 km | 2 | 0 | 0.75 | 1 | 3 |
| Accepted within 250 m | 0 | 0 | 0 | 0 | 0 |

Only one recorder can produce any accepted subset in this simulation. That gives an independent check on the integer distribution. Choose eight windows for S4. To obtain exactly k answerable windows, choose k of its 15 productive windows and 8 − k of the other 17. Divide the other 24 windows among three labeled sites with eight each. For the 1 km outcome use 3 productive windows and 29 other windows. This is the hypergeometric distribution multiplied by the number of balanced schedules. The public verifier checks the exact counts with ordinary integer arithmetic as well as this formula.

| Count of qualifying windows | Schedules with this many answers possible | Share | Schedules with this many possible hits within 1 km |
| ---: | ---: | ---: | ---: |
| 0 | 230,106,591,128,700 | 0.2311% | 40,627,349,016,046,650 |
| 1 | 2,761,279,093,544,400 | 2.7735% | 44,320,744,381,141,800 |
| 2 | 12,300,243,234,879,600 | 12.3545% | 13,488,922,202,956,200 |
| 3 | 26,650,527,008,905,800 | 26.7680% | 1,124,076,850,246,350 |
| 4 | 30,750,608,087,199,000 | 30.8862% | 0 |
| 5 | 19,328,953,654,810,800 | 19.4142% | 0 |
| 6 | 6,442,984,551,603,600 | 6.4714% | 0 |
| 7 | 1,035,479,660,079,150 | 1.0400% | 0 |
| 8 | 60,910,568,239,950 | 0.0612% | 0 |

A randomly chosen balanced schedule would have no opportunity within 1 km in about 40.8% of assignments. This percentage describes a finite set of assignments. It does not estimate the probability of future success. Even choosing the assignments with hindsight cannot yield more than eight answerable windows or three 1 km opportunities. A constant count across assignments can still hide site differences if one site always succeeds and others never do.

## What happened without hindsight

Only Next, Separation and the unrestricted All rule were tested in this extension. Next inspected 344 passes and used 53. Separation inspected 344 and used 59. Each answered three times. All inspected 1,364 and used 189, answering five times. Each rule faced eight empty site-window pairs out of 128. **All 11 accepted outputs were more than 1 km away and all 11 reported regions excluded the simulated receiver.** Some outputs use the same windows and flights.

| Window | Rule | Charged | Error (m) | Absolute clock error (s) | Area (km²) | Covered |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| G02 | Next | 3 | 8299.1 | 44.18 | 4.000 | No |
| G05 | Separation | 3 | 2836.2 | 21.22 | 3.594 | No |
| G06 | All | 17 | 2750.9 | 4.13 | 1.109 | No |
| G07 | All | 9 | 3031.3 | 20.23 | 0.719 | No |
| G07 | Next | 3 | 2892.5 | 24.85 | 4.531 | No |
| G07 | Separation | 3 | 2892.5 | 24.85 | 4.531 | No |
| G20 | All | 14 | 8422.3 | 40.47 | 2.297 | No |
| G29 | Next | 3 | 2851.4 | 23.27 | 3.234 | No |
| G29 | Separation | 3 | 2851.4 | 23.27 | 3.234 | No |
| G30 | All | 15 | 3652.5 | 31.81 | 1.172 | No |
| G31 | All | 18 | 1922.5 | 13.38 | 2.656 | No |

Every answer in this table came from S4. Distance is error of the reported point. Covered records whether the simulated position was inside the nominal 90% model region. Observations are hypothetical readings transferred from published errors onto actual traffic reports. They are not microphone data.

## All 32 windows

Times are UTC. G01 starts at midnight. No site had any accepted subset within 250 m. The source ledger includes every inspection, reason for abstention, alternative mass, work count and coverage flag for all three rules.

| Window | Original site | Any usable | Any accepted subset | Any within 1 km |
| --- | --- | --- | --- | --- |
| G01 | S1 | S4 | S4 | — |
| G02 | S2 | S1, S2, S3, S4 | S4 | — |
| G03 | S3 | S1, S4 | S4 | — |
| G04 | S4 | S4 | — | — |
| G05 | S1 | S1, S4 | S4 | — |
| G06 | S2 | S1, S2, S3, S4 | S4 | — |
| G07 | S3 | S2, S3, S4 | S4 | — |
| G08 | S4 | S4 | S4 | S4 |
| G09 | S1 | S4 | — | — |
| G10 | S2 | S3, S4 | — | — |
| G11 | S3 | S4 | — | — |
| G12 | S4 | S4 | — | — |
| G13 | S1 | — | — | — |
| G14 | S2 | S1 | — | — |
| G15 | S3 | S1 | — | — |
| G16 | S4 | S1 | — | — |
| G17 | S1 | — | — | — |
| G18 | S2 | — | — | — |
| G19 | S3 | S1, S2, S3, S4 | — | — |
| G20 | S4 | S1, S4 | S4 | — |
| G21 | S1 | S1, S4 | — | — |
| G22 | S2 | S4 | — | — |
| G23 | S3 | S4 | S4 | S4 |
| G24 | S4 | S4 | — | — |
| G25 | S1 | S4 | — | — |
| G26 | S2 | S2, S3, S4 | S4 | — |
| G27 | S3 | S4 | — | — |
| G28 | S4 | S1, S4 | S4 | — |
| G29 | S1 | S4 | S4 | — |
| G30 | S2 | S1, S2, S3, S4 | S4 | — |
| G31 | S3 | S1, S4 | S4 | — |
| G32 | S4 | S1, S4 | S4 | S4 |

Run `python3 -S tools/check_allocation.py` from the scorer or reproduction package for a recount. The [reproduction guide](reproduction.md) gives the full replay with the sealed day. This comparison changes one factor in a small model. The generated sites, selection of a single traffic day, error model, clipped flight segments and fixed estimator limit its interpretation. None of these windows replaces an enrolled trial.
