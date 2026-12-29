# What sound added in the earlier archive studies

These sections preserve the results available before the [pitch and geometry study](geometry.md), [spectrum comparison](spectrum-check.md) and [pass selection analysis](choice-check.md). All used selected public references or virtual listening sites.

Open **Study** to toggle the Doppler overlay, compare one pass with two and inspect each virtual session. Try **V04** for an empty window or **V01** for an example of false confidence. [Manuscript source and text edition](https://github.com/nazeeh111/Skyharmonic/tree/main/manuscript) · [Offline scorer](../sky/study/field.py) · [How to reproduce the results](reproduction.md)


### Starting with the sound itself

The [direct recording test](../results/waveforms.json) used 40 original WAVs and 40 original tracks at the publisher’s known references. It compared the middle 24 seconds of each recording with five candidate tracks whose recording midpoints were aligned. With ±30 seconds of clock uncertainty, **the spectral comparison picked the right track 59.9% of the time**. Peak energy timing reached 20.4% and random choice was 20%. With exact clocks the spectrum reached 73.3%.

These rankings reuse the same passages across 512 candidate groupings. When allowed to decline, the stricter rule answered for just two recordings from one day. Only 577 of its 1,024 answers were right. Removing the true track still yielded 888 false answers in 20,480 groupings. The score does not establish that a particular aircraft can be identified reliably.

### Starting with a selected tone

We recovered **14,349 frequency measurements across 40 flyovers** from [Pathak’s published plots](https://zenodo.org/records/24075029). The full-curve fit distinguished 75.0% of deliberately simultaneous five-way choices. Time alone got 19.2%, close to the 20% chance level. With the original separated clip windows, timing alone picked all 40. This comparison only asks which supplied track best matches the signal.

Does the fitted curve help once the arrival time is known? In a [second five-way test](event-design.md) with ±30 s clock uncertainty, event timing alone identified 26.5%. Adding fitted speed and distance raised that to **77.7%**. Swapping these values between groups while keeping event timing fixed brought it down to 24.2%. In **Study**, change **Clock uncertainty** to compare this with exact UTC. These are forced choices with the correct track present.

The harder question is when to refuse a match. In a separate 40-profile comparison over a common 24-second interval, the initial rule made **17 correct first choices** and still answered **38 times when the true track was removed**. The stricter exploratory rule kept one correct answer and one false match. This failure prevents a reliability claim.

- [40 measured curve refits](../results/refit.json), [reconstructed profile controls](../results/figure-tracks.json) and [figure validation](figure-design.md)
- [12 original track comparisons](../results/pathak.json), [anonymous signal checks](../results/anonymous.json) and [AircraftWitness rescoring](../results/witness.json)
- [Simulated session ledger](../results/ledger.csv), [matched-rate comparison](../results/replay.json) and [study design](archive-design.md)
- [How to score a study](protocol/intake.md), [reproduction](reproduction.md) and [component credits](lineage.md)

All 40 first-edition recording and track pairs passed the [archive checks](waveform-design.md). Every track digest matched AircraftWitness and all 14,349 measured markers agreed with the second-edition plots. Version 2 supplied the published clock and reference table. The version 2 raw ZIP remained unavailable for a byte-level audio comparison. These analyses, the initial 12-pair subset and the anonymous diagnostic overlap.

### What happened with continuous traffic?

The first simulation used constructed flight opportunities. The uncertainty rule answered 14 of 20 times, with median error 360 m and P90 1,034 m among answers. The table compares exactly 12 accepted answers per policy at 90% retrospective coverage. All positions are virtual.

| Policy | Mean area (km²) | Median wait (min) | Median CPU (ms) |
| --- | ---: | ---: | ---: |
| Next pass | 0.474 | 23.94 | 53.33 |
| Geometry | 0.665 | 30.94 | 52.92 |
| Uncertainty | 0.459 | 27.73 | 53.64 |
| All passes | 0.126 | 45.00 | 88.48 |

The first three policies can inspect three passes including discards. The all-pass comparator uses the full window without an inspection cap. Each policy selects its own accepted subset. Matching empirical coverage uses the revealed virtual answers and cannot set a future threshold. The development sample was too small for the requested calibration rank.

In the [independent traffic run](../results/background.json) we froze a day of real airline reports before assigning virtual listeners and generating sound. Under the short forecast and six-second delay all three budgeted rules abstained in all 32 windows. The all-pass rule answered once and missed by 8.42 km. Removing measurement errors alone left an 8.32 km miss. [See the failure analysis](../results/failure.json) and the [longer forecast comparison](../results/background-long.json). No positive answer rate was shared by all four policies. With longer forecasts all four abstained in every window. [Short-horizon ledger](../results/background-ledger.csv) · [Long-horizon ledger](../results/background-long-ledger.csv) · [All inspection decisions](../results/)

**Field study remains open.** Zero of 12 development sessions and zero of 20 blind trials have been collected. No external preregistration or field accuracy is claimed.

Run `python3 tools/verify.py --require-day --show virtual` for an offline check of the published comparisons. [Download verification and package contents](release.md)
