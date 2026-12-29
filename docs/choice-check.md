# How much could better scheduling have rescued?

[Try the 32 windows](https://nazeeh111.github.io/Skyharmonic/explorer.html#choice) · [Design](choice-design.md) · [Every inspection and outcome](../results/choice.json) · [Baseline design](background-design.md)

At a six-second delay all seven rules limited to three inspections declined all 32 windows. Even with knowledge of the outcome of every inspection, only four windows contained a combination that could pass the acceptance gates. Just two contained a combination that could also finish within 1 km. **All four were at the same virtual site.** Under the original estimator, scheduling alone could not produce an answer within 250 m that day.

## What was frozen

Use all civil forecast opportunities in the [previous archive replay](https://github.com/nazeeh111/Skyharmonic/blob/main/results/background.json) near SFO, 15 December 2026 UTC. The sealed traffic stream contains real observations. The four stationary locations, uncertain clocks, event arrivals, inferred ranges and speeds are simulated, with errors based on the published Doppler comparisons. A projected tone is used only when choosing among forecasts. There is no observed waveform in this selection experiment.

Each rule sees only previously received forecasts. Quality is revealed at the end of the reserved two minutes. Each inspection costs one slot, including an invalid signal or a rejected measurement. Releasing new geometry at completion changes only the second score. It cannot affect earlier choices. We checked the earlier policies against the same log and probability calculations, then locked 96 windows across three delays before comparing with the generated answers. Scoring reproduced the 480 overlapping public baseline rows. An early serialization failure on the first window was corrected before the successful run. Every arm was regenerated in a fresh directory.

### What hindsight can establish

The measurement gate checks only the reading and path for that inspection. Under these rules any failed inspection can be dropped from a hindsight combination without changing its estimate. Enumerate every nonempty subset of up to three **usable** passes, in chronological completion order. Test the number of subsets against the sum of the numbers of singletons, pairs and triples. Repeat the enumeration with the updated geometry, since it can change eligibility of a reading. For scoring the ceiling, require the best location to be one of the accepted outputs.

This upper bound gives hindsight free access to measurements and truth. It applies to the fixed estimator, gates, forecasts, simulated readings and inspection budget. A different acoustic model or a field protocol excluding duplicate observations can have a different bound. It is not an operating policy.

| Delay (s) | Path | Eligible | Usable | Windows with none usable | Subsets | Accepted subsets | Windows answered | Within 1 km | Within 250 m |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | forecast | 369 | 54 | 16 | 688 | 149 | 5 | 2 | 0 |
| 0 | updated | 369 | 59 | 15 | 982 | 299 | 4 | 2 | 1 |
| 6 | forecast | 341 | 49 | 17 | 526 | 78 | 4 | 2 | 0 |
| 6 | updated | 341 | 54 | 16 | 752 | 197 | 2 | 1 | 0 |
| 30 | forecast | 299 | 73 | 11 | 500 | 59 | 7 | 1 | 0 |
| 30 | updated | 299 | 78 | 11 | 677 | 50 | 6 | 0 | 0 |

There are 32 windows per row. The last three columns count windows having **any** qualifying subset. The updated fit gives 197 accepted combinations, up from 78 at six seconds, yet covers only two windows. Concentration in a few busy intervals is substantial. A changed delay also changes which reports determine forecasts and simulated measurements. More usable measurements at 30 seconds cannot be interpreted as a benefit of slower delivery.

## The seven rules and the unlimited comparator

Next reserves the next eligible flight. Geometry rewards crossing directions. Uncertainty uses the expected spread of arrival and range predictions. Reach uses the current position and time distribution to estimate whether an event would arrive in the inspection. Distance adds a reward for pairs of listener positions more than 500 m apart that could both hear the event. Separation requires their pitch shapes to be incompatible under a 2% common allowance as well. Defer waits if enough already visible alternatives outrank the one expiring now. All passes exceeds the inspection limit and is reported separately.

The primary comparison was Separation against Reach at six seconds. The released inspection diagnostics and all non-timing outcome fields for those two rules were identical in all 32 primary windows at **each** delay. We do not infer unique flight identities from anonymous diagnostics. Of 3,798 jointly reachable, spatially distinct draws on the selected six-second passes, 3,638 already passed the pitch condition. Distance also used 12 observations and made no decisions. The experiment provided no evidence of improved selection from the shape test.

| Rule | Inspected | Discarded | Used | Answers | Refitted | Used after | Answers after | Wait (min) | CPU (ms) | CPU after (ms) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Next | 86 | 75 | 11 | 0 | 44 | 12 | 0 | 11.04 | 0.18 | 0.69 |
| Geometry | 85 | 76 | 9 | 0 | 42 | 10 | 0 | 12.97 | 0.20 | 0.76 |
| Uncertainty | 85 | 77 | 8 | 0 | 37 | 9 | 0 | 12.03 | 1.16 | 1.64 |
| Reach | 86 | 74 | 12 | 0 | 50 | 13 | 0 | 12.34 | 1.67 | 2.26 |
| Distance | 86 | 74 | 12 | 0 | 49 | 13 | 0 | 12.33 | 1.41 | 1.86 |
| Separation | 86 | 74 | 12 | 0 | 50 | 13 | 0 | 12.34 | 1.39 | 1.88 |
| Defer | 85 | 73 | 12 | 0 | 48 | 13 | 0 | 11.96 | 1.58 | 2.15 |
| All passes | 341 | 292 | 49 | 1 | 163 | 54 | 2 | 45.00 | 0.34 | 7.64 |

Wait and process CPU in this table are medians over 32 windows at six seconds. Wait ends at completion of the third inspection or at 45 minutes for fewer than three. All passes always waits 45 minutes. CPU after includes scheduling and the additional replay with updated paths. Every new policy calculated the shared diagnostic counts, even if it used only a subset. Times depend on the computer. No charge for shared traffic preparation or the offline simulator is included.

Of the 341 eligible inspections, 284 simulated readings were invalid before the estimator checked speed and timing. The original fit rejected eight more. A geometry update at completion recovered five and lost none. The unlimited original fit accepted only G20. Its 2.30 km² region missed the site, and its point missed by 8.42 km. The updated fit accepted G28 and G32 with errors of 1,036 and 1,212 m. The first region contained its site, the second excluded it. This illustrates why distance over 1 km and exclusion by a reported region are separate errors.

At zero delay, Geometry and Uncertainty each answered one window and both missed by 2,219 m with the site outside the region. No capped rule answered with updated geometry, or at 30 seconds under either path calculation. With no cap at zero seconds there was one answer with original geometry and four with updated paths. At 30 seconds there were six and five. None of these unlimited answers at any delay was within 1 km.

### Wrong associations

Every answer with a corrupted association counts as a failure. A two-hour shift and a missing original association yielded no answers at six seconds. Across the 32 missing-association windows, 31 packets had no earlier substitute. The same original path is never reinstated by a later update. The control operates per association. A flight can still be a distractor for a different association.

With measurements swapped across windows, Geometry, Uncertainty, Reach, Distance and Separation each answered once. Defer answered twice. With updated geometry, only the unlimited run answered, once. G12 had no donor forecast to substitute, so that swap window contributes no evidence of discrimination. Discards still count. See the [full control rows](../results/choice.json) for the reasons, invalid flags, intervals and candidate counts.

## Matched area, wait and compute

There was no common positive answer count under the acceptance rule, even for the primary pair alone. The next table **forces eight rankings per rule**, including abstentions, to illustrate the trade-off. Rank by the estimator score prior to revealing truth, excluding cases with inconsistent observations or no usable reading. At a tied probability threshold, interpolate the two enclosing areas to match 90% empirical coverage. This is retrospective and can compare different windows. Each row gives mean area in km² at matched coverage, original empirical coverage of the nominal regions, and the same quantities after updates. Wait and process CPU here are **means across all 32 windows**, counting the original inspections.

| Rule | Area | Raw coverage | Updated area | Raw updated | Wait (min) | CPU (ms) | CPU after (ms) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Next | 211.73 | 75% | 69.84 | 75% | 17.91 | 4.68 | 9.98 |
| Geometry | 278.00 | 50% | 251.14 | 62.5% | 19.59 | 3.73 | 8.38 |
| Uncertainty | 279.62 | 50% | 257.16 | 62.5% | 18.68 | 4.13 | 8.38 |
| Reach | 285.51 | 62.5% | 237.27 | 75% | 19.51 | 6.31 | 12.04 |
| Distance | 285.51 | 62.5% | 237.27 | 75% | 19.35 | 6.07 | 11.63 |
| Separation | 285.51 | 62.5% | 237.27 | 75% | 19.51 | 5.89 | 11.25 |
| Defer | 205.84 | 75% | 70.41 | 87.5% | 19.30 | 6.02 | 11.43 |
| All passes | 275.11 | 37.5% | 88.26 | 50% | 45.00 | 17.69 | 38.59 |

The eight selected windows for Reach and Separation coincide in both geometries. The initial and updated sets need not coincide. Four and eight are the common forced counts in the original comparison. Updating the paths allows a ninth in the full group and a tenth in the primary pair. [The ledger](../results/choice.json) records all counts, windows, boundary probabilities, forced reasons, work and selected-window costs. There is no observed 90% prospective guarantee.

## Site concentration

Each row contains eight windows on one archived day. Empty counts windows with no **usable** pass, including those with forecasts. Usable and Tested are counts of individual measurements and subsets. Possible and Close count windows with an accepted answer and with one within 1 km. The final five columns repeat the calculations using updated paths.

| Site | Empty | Usable | Tested | Possible | Close | Updated empty | Usable | Tested | Possible | Close |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S1 | 6 | 3 | 4 | 0 | 0 | 5 | 4 | 5 | 0 | 0 |
| S2 | 4 | 8 | 14 | 0 | 0 | 4 | 8 | 14 | 0 | 0 |
| S3 | 6 | 2 | 2 | 0 | 0 | 6 | 2 | 2 | 0 | 0 |
| S4 | 1 | 36 | 506 | 4 | 2 | 1 | 40 | 731 | 2 | 1 |

This is an exposure comparison on a single day with four simulated sites. There is no between-day estimate or independent field precision estimate. The interleaved assignment to sites means site differences can also reflect their assigned times.

## Every 45-minute window at six seconds

Intervals start at midnight UTC with G01. The first three counts give eligible opportunities and the Separation rule's inspections and usable observations. The next four are hindsight counts for the whole interval, followed by the four corresponding updated counts. Here Hit counts **subsets** within 1 km, not windows. G13 and G18 had no eligible passes. No capped rule answered any row.

| Window | Site | Eligible | Inspected | Used | Usable | Tested | Accepted | Hit | Updated usable | Tested | Accepted | Hit |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| G01 | S1 | 15 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| G02 | S2 | 16 | 3 | 1 | 2 | 3 | 0 | 0 | 2 | 3 | 0 | 0 |
| G03 | S3 | 11 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| G04 | S4 | 10 | 3 | 0 | 2 | 3 | 0 | 0 | 2 | 3 | 0 | 0 |
| G05 | S1 | 18 | 3 | 0 | 2 | 3 | 0 | 0 | 2 | 3 | 0 | 0 |
| G06 | S2 | 17 | 3 | 1 | 1 | 1 | 0 | 0 | 1 | 1 | 0 | 0 |
| G07 | S3 | 9 | 3 | 0 | 1 | 1 | 0 | 0 | 1 | 1 | 0 | 0 |
| G08 | S4 | 12 | 3 | 2 | 6 | 41 | 1 | 1 | 6 | 41 | 0 | 0 |
| G09 | S1 | 9 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| G10 | S2 | 12 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| G11 | S3 | 8 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| G12 | S4 | 4 | 3 | 1 | 1 | 1 | 0 | 0 | 1 | 1 | 0 | 0 |
| G13 | S1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| G14 | S2 | 3 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| G15 | S3 | 4 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| G16 | S4 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| G17 | S1 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 0 | 0 |
| G18 | S2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| G19 | S3 | 3 | 3 | 1 | 1 | 1 | 0 | 0 | 1 | 1 | 0 | 0 |
| G20 | S4 | 14 | 3 | 0 | 3 | 7 | 1 | 0 | 3 | 7 | 0 | 0 |
| G21 | S1 | 7 | 3 | 1 | 1 | 1 | 0 | 0 | 1 | 1 | 0 | 0 |
| G22 | S2 | 6 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| G23 | S3 | 13 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| G24 | S4 | 12 | 3 | 1 | 4 | 14 | 0 | 0 | 6 | 41 | 0 | 0 |
| G25 | S1 | 10 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| G26 | S2 | 20 | 3 | 0 | 2 | 3 | 0 | 0 | 2 | 3 | 0 | 0 |
| G27 | S3 | 16 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| G28 | S4 | 15 | 3 | 2 | 7 | 63 | 10 | 0 | 7 | 63 | 20 | 0 |
| G29 | S1 | 18 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| G30 | S2 | 15 | 3 | 0 | 3 | 7 | 0 | 0 | 3 | 7 | 0 | 0 |
| G31 | S3 | 18 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| G32 | S4 | 24 | 3 | 2 | 13 | 377 | 66 | 4 | 15 | 575 | 177 | 9 |

Run `python3 -S tools/check_choice.py` from the scorer or source tree for the independent count, gate and ranking audit. The public [rank counts](../results/choice-profiles.json) let the verifier reconstruct each matched area without spatial surfaces. The [reproduction instructions](reproduction.md) give the full day replay. Real progress on this result would require a change to observation coverage, signal quality, geometry or estimation beyond this particular set of scheduling rules.
