# Skyharmonic

**Follow a civil flight, replay its reports and see where the evidence runs out.** Skyharmonic combines a worldwide ADS-B explorer with a separate, offline study of what aircraft sound adds to a known time window.

[Open the explorer](https://nazeeh111.github.io/Skyharmonic/) · [Download the standalone HTML](https://github.com/nazeeh111/Skyharmonic/raw/refs/heads/main/Skyharmonic.html) · [Read the manuscript](output/pdf/Skyharmonic.pdf) · [See the study ledger](results/ledger.csv) · [Compare data sources](docs/data.md)

![Simulated traffic, flight detail and UTC playback in the Skyharmonic viewer](docs/assets/explorer.jpg)

*The initial map is a simulation. No private recordings, receiver positions or actual movement database are bundled.*

## Try a flight

1. Open **Skyharmonic.html** in a current browser. Search for **SIM101** and choose the matching row. Select **Isolate track** and play. The time control accepts UTC. Use the bracket keys to move one minute at a time.
2. Click **Inspect gap** to jump to the missing interval after **16:17 UTC**. Amber marks the break on the timeline. Select **Resume at next report** to return to an observed position. A hollow aircraft normally sits between two reports. Where the interval exceeds 45 seconds, the marker disappears. A dashed path indicates later archived history.
3. Select **Live** and choose a public airport such as JFK, LHR or SIN. The local server requests a current 80-nautical-mile snapshot from adsb.lol. On GitHub Pages some responses lack cross-origin permission. Use **Open the airport feed**, save its JSON and select **Choose snapshot files**. For instant replay, select two or more responses from the same airport together. Pick a time beneath the map title. A **Reported** position shows exactly what was in that response. The viewer reads all files locally. Direct refresh is on demand and preserves the previous view on error.
4. To explore an entire day, use the folder control to open a private indexed **.sky** file from disk. Aircraft search accepts callsign, type, registration or ICAO address. City and airport search use a local map.

Civil coverage is deliberately conservative. A missing report does not establish that an aircraft was absent. This is a research tool and is unsuitable for navigation or operational decisions.

## Index a real day locally

Use Python 3.12. The explorer needs only the standard library. Keep several gigabytes free for the original parts and the two local indexes.

```sh
python3 tools/prepare.py day --date 2026-12-15
python3 -m sky.archive --resume .local/sources/v2026.12.15-planes-readsb-prod-0.json .local/sources/v2026.12.15-planes-readsb-prod-0.tar.* -o .local/data/2026-12-15.sqlite
python3 -m sky.bundle .local/data/2026-12-15.sqlite
```

An interrupted index build can be restarted with the same command. Each checkpoint commits 500 input files. The importer verifies the source digests before resuming and preserves existing completed files.

Open `.local/data/2026-12-15.sky` with the folder button. For a multi-day library, repeat the steps for each day and run `python3 -m sky --open`. If the device blocks local ports, the launcher offers the standalone HTML. The server also discovers indexed [saved snapshots](docs/reproduction.md#inspect-a-live-response). Neither the publisher nor a map tile server receives your pan, search or playback history. [Data formats and limits](docs/data.md)

## What can sound add?

Open **Study** to toggle the Doppler overlay, compare one pass with two and inspect each virtual session. Try **V04** for an empty window or **V01** for an example of false confidence. [Manuscript source and text edition](manuscript/) · [Offline scorer](sky/study/field.py) · [How to reproduce the results](docs/reproduction.md)


### Starting with the sound itself

The [direct recording test](results/waveforms.json) used 40 original WAVs and 40 original tracks at the publisher’s known references. It compared the middle 24 seconds of each recording with five candidate tracks whose recording midpoints were aligned. With ±30 seconds of clock uncertainty, **the spectral comparison picked the right track 59.9% of the time**. Peak energy timing reached 20.4% and random choice was 20%. With exact clocks the spectrum reached 73.3%.

These rankings reuse the same passages across 512 candidate groupings. When allowed to decline, the stricter rule answered for just two recordings from one day. Only 577 of its 1,024 answers were right. Removing the true track still yielded 888 false answers in 20,480 groupings. The score does not establish that a particular aircraft can be identified reliably.

### Starting with a selected tone

We recovered **14,349 frequency measurements across 40 flyovers** from [Pathak’s published plots](https://zenodo.org/records/24075029). The full-curve fit distinguished 75.0% of deliberately simultaneous five-way choices. Time alone got 19.2%, close to the 20% chance level. With the original separated clip windows, timing alone picked all 40. This comparison only asks which supplied track best matches the signal.

Does the fitted curve help once the arrival time is known? In a [second five-way test](docs/event-design.md) with ±30 s clock uncertainty, event timing alone identified 26.5%. Adding fitted speed and distance raised that to **77.7%**. Swapping these values between groups while keeping event timing fixed brought it down to 24.2%. In **Study**, change **Clock uncertainty** to compare this with exact UTC. These are forced choices with the correct track present.

The harder question is when to refuse a match. In a separate 40-profile comparison over a common 24-second interval, the initial rule made **17 correct first choices** and still answered **38 times when the true track was removed**. The stricter exploratory rule kept one correct answer and one false match. This failure prevents a reliability claim.

- [40 measured curve refits](results/refit.json), [reconstructed profile controls](results/figure-tracks.json) and [figure validation](docs/figure-design.md)
- [12 original track comparisons](results/pathak.json), [anonymous signal checks](results/anonymous.json) and [AircraftWitness rescoring](results/witness.json)
- [Simulated session ledger](results/ledger.csv), [matched-rate comparison](results/replay.json) and [study design](docs/archive-design.md)
- [How to score a study](docs/protocol/intake.md), [reproduction](docs/reproduction.md) and [component credits](docs/lineage.md)

All 40 first-edition recording and track pairs passed the [archive checks](docs/waveform-design.md). Every track digest matched AircraftWitness and all 14,349 measured markers agreed with the second-edition plots. Version 2 supplied the published clock and reference table. The version 2 raw ZIP remained unavailable for a byte-level audio comparison. These analyses, the initial 12-pair subset and the anonymous diagnostic overlap.

The 12 development and 20 check scenarios use virtual listeners. The separate field study has **zero completed sessions**.

Run `python3 tools/verify.py --show virtual` for an offline check of the published comparisons. [Download verification and package contents](docs/release.md)

## Privacy and rights

Use the offline study only with consenting, enrolled stationary sites in a declared region and window. The public viewer has no recording upload or location lookup for media. The scoring process needs no model or network. The optional interpretation command can send a reviewed count summary only after a separate, exact approval. Never submit recordings, precise locations, archive extracts or participant information in issues.

Flight databases derived from [adsb.lol](https://www.adsb.lol/) contain information made available under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Source recordings retain their own terms. [Data sources, attribution and reuse](docs/data.md)
