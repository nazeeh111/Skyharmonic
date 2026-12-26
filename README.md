# Skyharmonic

**Where and when did this flyover reach the recorder?** Skyharmonic compares the pitch in a sound file with archived civil flight paths. It tests which places and start times fit together, keeps competing explanations and can return no match.

[Open Sound match](https://nazeeh111.github.io/Skyharmonic/) · [Download the apps](https://github.com/nazeeh111/Skyharmonic/releases/latest) · [Flight map](https://nazeeh111.github.io/Skyharmonic/explorer.html) · [Study](https://nazeeh111.github.io/Skyharmonic/explorer.html#pairs) · [Developer guide](docs/development.md)

## Try it without a recording

1. [Check a place and time](https://nazeeh111.github.io/Skyharmonic/#pair-check). In the opening simulation, only 238 of the 4,902 combinations of shaded cell and start second have weight. Choose **Best time here** to see a pair that fits.
2. Choose **Add a crossing flight**. The displayed area falls from 8.40 to 0.39 km². Select **Closest approach** and **Zoom to fit** to see how far the plane moves while its sound travels. Press **Play**, then **Undo Doppler**.
3. Select **Test prediction**, then **Reveal the sound**. Two methods can fit the same hidden audio. Try **Reverse section** to test their predictions again.
4. [Replay a false match](https://nazeeh111.github.io/Skyharmonic/#swap). Two sounds from different simulated recorders still yield a small area and a one-second interval. [Inspect the failures](docs/pair-check.md).
5. [Try equal-height flights](https://nazeeh111.github.io/Skyharmonic/#mirror). Select **Remove true flight** and **Check example**. With the audio unchanged, the area halves and the generated recorder disappears from it.

<a href="https://nazeeh111.github.io/Skyharmonic/"><img src="docs/assets/sound-match.jpg" width="820" alt="Simulated recorder comparison with a changing pitch, moving aircraft, highlighted area and start time"></a>

*The first three short examples use saved synthetic fits. Recalculate runs them again. All other comparisons run locally from the waveform. Use **New simulation** for a new pair or **Scan full example** to find three passes in a 4:24 recording. Field accuracy is unknown.*

## Start with your own sound

Use only a reviewed recording from your consenting, enrolled stationary site. The [offline workflow](docs/match.md) needs a declared **20 × 20 km** square, approximate elevation, a local **.sky** traffic archive and the first sample’s UTC time within **30 seconds**. Sound alone cannot establish an arbitrary date or location. Use the [separate custody procedure](docs/protocol/field.md) for blind trials.

1. Unzip **Skyharmonic-Live.zip**. Run **Prepare Day** for the public UTC date. Disconnect and open **Skyharmonic-Match.html**.
2. Choose the recording, supply your local receipt and confirm permission. Run **Find flyovers** on a WAV up to 45 minutes. Review, listen to and edit up to three suggestions. A short 12–120 second clip also works.
3. Enter the search window, area, elevation and local archive. Compare the passes. The app can keep alternative regions or withhold an answer when paths, timing or audio disagree.

The matcher reads files in memory and blocks network connections. It cannot authenticate a consent receipt. Keep third-party recordings and identifying material out. Keyboard controls and numerical chart alternatives are built in.

## What sound added

| Known-reference question | Result |
| --- | --- |
| Did pitch recover the injected clock shift within two seconds with the paired path supplied? | 27 of 40 files, compared with 4 before fitting |
| Did the correct flight rank first among five with ±30 s uncertainty? | 68.3% in pitch order, 59.9% in the earlier spectrum search, 22.1% with the pitch order reversed |
| Were both flight and clock right within two seconds? | 55.3% of repeated choices |
| How often did the strict ordered rule answer? | 3 of 40 files. All correct accepted answers came from one recording |

These are 512 groupings of the same 40 selected recordings at known references. The example locations are virtual. [Clock experiment](docs/clock-check.md) · [Hidden audio and controls](docs/prediction-check.md) · [Every timing decision](results/prediction.json) · [Simulation outcomes](docs/simulation-check.md)

The first automatic cut captured the scale-adjusted contour on 39 of 40 recordings. Only nine matched absolute pitch. In 16 three-minute generated windows over real traffic the solver answered twice. In eight favourable additional windows it answered four times. [Signal test](docs/recording-check.md) · [Traffic and timing tests](docs/traffic-check.md)

## Explore flights

[Open the explorer](https://nazeeh111.github.io/Skyharmonic/explorer.html) · [Download the standalone HTML](https://github.com/nazeeh111/Skyharmonic/raw/refs/heads/main/Skyharmonic.html) · [Read the manuscript](output/pdf/Skyharmonic.pdf) · [See the study ledger](results/ledger.csv) · [Compare data sources](docs/data.md)

![Simulated traffic, flight detail and UTC playback in the Skyharmonic viewer](docs/assets/explorer.jpg)

*The initial map is a simulation. No private recordings, receiver positions or actual movement database are bundled.*

## Start listening

1. [Open the viewer](https://nazeeh111.github.io/Skyharmonic/explorer.html) and press **Hear flight** for a synthesized ten-second pass. Pick another plane to change the speed, pitch and direction.
2. For real traffic, choose **Live**, enter a city or airport and start updates. **Hear live** follows the selected aircraft’s reports relative to that airport. Updates stop after 15 minutes, when you hide the tab or when a request fails.
3. **Local mic** shows the ambient spectrum on your device after permission. To hear the mic, put on headphones and opt into local monitoring before starting. Nothing is recorded or sent. It cannot identify an aircraft. The synthesized sound and mic display run separately.

## Live on your computer

For automatic traffic on browsers that block the provider, [get Skyharmonic Live](https://github.com/nazeeh111/Skyharmonic/releases/latest) and unzip it. Open **Skyharmonic.command** on Mac or **Skyharmonic.cmd** on Windows. Python 3.12 is enough. From a terminal, use `python3 -m sky --port 0 --open --live`. No API key or account is needed. [Sound, privacy and setup](docs/listen.md)

## Try a flight

1. Open **Skyharmonic.html** in a current browser. Search for **SIM101** and choose the matching row. Select **Isolate track** and play. The time control accepts UTC. Use the bracket keys to move one minute at a time.
2. Click **Inspect gap** to jump to the missing interval after **16:17 UTC**. Amber marks the break on the timeline. Select **Resume at next report** to return to an observed position. A hollow aircraft normally sits between two reports. Where the interval exceeds 45 seconds, the marker disappears. A dashed path indicates later archived history.
3. Select **Live** and choose a public airport such as JFK, LHR or SIN. The local server requests a current 80-nautical-mile snapshot from adsb.lol. On GitHub Pages some responses lack cross-origin permission. Use **Open the airport feed**, paste the JSON or select **Choose snapshot files**. For instant replay, select two or more responses from the same airport together. Pick a time beneath the map title. A **Reported** position shows exactly what was in that response. The viewer reads all files locally. Direct refresh is on demand and preserves the previous view on error.
4. To explore an entire day, use the folder control to open a private indexed **.sky** file from disk. Aircraft search accepts callsign, type, registration or ICAO address. City and airport search use a local map.

Civil coverage is deliberately conservative. A missing report does not establish that an aircraft was absent. This is a research tool and is unsuitable for navigation or operational decisions.

## Index a real day locally

Use Python 3.12 and keep several gigabytes free. In the project folder open **Prepare Day.command** on Mac or **Prepare Day.cmd** on Windows. From a terminal on any platform, substitute the public UTC date of interest in this command.

```sh
python3 -m sky.day 2026-12-15
```

The importer requests a global day. It sends no recording or site information. It checks the release listing before download, verifies source digests before indexing and prints the resulting file path. Repeat the command after an interruption. Add `--offline` to use local files only. Existing bundles are checked by directory checksum and source metadata.

Open `.local/data/2026-12-15.sky` with the folder button. For a multi-day library, repeat the steps for each day and run `python3 -m sky --open`. If the device blocks local ports, the launcher offers the standalone HTML. The server also discovers indexed [saved snapshots](docs/reproduction.md#inspect-a-live-response). Neither the publisher nor a map tile server receives your pan, search or playback history. [Data formats and limits](docs/data.md)

### What a real day looks like

The [December 15, 2026 playback checks](results/traffic.json) covered all 64,426 source files. The filter kept 46,716,427 of 94,795,882 reports across 17,735 aircraft and 105,551 service segments. Valid interpolation brackets covered 91.86% of elapsed time inside those segments. This says nothing about aircraft that never reported.

The local .sky file is about 936 MB. The viewer read 4.4 MB to open its directory. It reconstructed selected tracks in four regions, including a date-line crossing window, and rejected a corrupted directory. First reads can be slow in dense regions. Repeating the four windows gave identical observations without extra file reads. [Method and timings](docs/data.md#full-day-checks)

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

### What happened with continuous traffic?

The first simulation used constructed flight opportunities. The uncertainty rule answered 14 of 20 times, with median error 360 m and P90 1,034 m among answers. The table compares exactly 12 accepted answers per policy at 90% retrospective coverage. All positions are virtual.

| Policy | Mean area (km²) | Median wait (min) | Median CPU (ms) |
| --- | ---: | ---: | ---: |
| Next pass | 0.474 | 23.94 | 53.33 |
| Geometry | 0.665 | 30.94 | 52.92 |
| Uncertainty | 0.459 | 27.73 | 53.64 |
| All passes | 0.126 | 45.00 | 88.48 |

The first three policies can inspect three passes including discards. The all-pass comparator uses the full window without an inspection cap. Each policy selects its own accepted subset. Matching empirical coverage uses the revealed virtual answers and cannot set a future threshold. The development sample was too small for the requested calibration rank.

In the [independent traffic run](results/background.json) we froze a day of real airline reports before assigning virtual listeners and generating sound. Under the short forecast and six-second delay all three budgeted rules abstained in all 32 windows. The all-pass rule answered once and missed by 8.42 km. Removing measurement errors alone left an 8.32 km miss. [See the failure analysis](results/failure.json) and the [longer forecast comparison](results/background-long.json). No positive answer rate was shared by all four policies. With longer forecasts all four abstained in every window. [Short-horizon ledger](results/background-ledger.csv) · [Long-horizon ledger](results/background-long-ledger.csv) · [All inspection decisions](results/)

**Field study remains open.** Zero of 12 development sessions and zero of 20 blind trials have been collected. No external preregistration or field accuracy is claimed.

Run `python3 tools/verify.py --require-day --show virtual` for an offline check of the published comparisons. [Download verification and package contents](docs/release.md)

## Privacy and rights

Use the offline study only with consenting, enrolled stationary sites in a declared region and window. The public viewer has no recording upload or location lookup for media. The scoring process needs no model or network. The optional interpretation command can send a reviewed count summary only after a separate, exact approval. Never submit recordings, precise locations, archive extracts or participant information in issues.

Flight databases derived from [adsb.lol](https://www.adsb.lol/) contain information made available under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Source recordings retain their own terms. [Data sources, attribution and reuse](docs/data.md)
