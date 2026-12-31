# Skyharmonic

**Where and when did this flyover reach the recorder?** Play a passing aircraft, follow its changing pitch and compare it with civil flight paths. Skyharmonic shows which places and start times fit together. It can keep several possibilities or return no match.

[**Try Sound match**](https://nazeeh111.github.io/Skyharmonic/) · [Live flight map](https://nazeeh111.github.io/Skyharmonic/explorer.html#live) · [Benchmarks](BENCHMARKS.md) · [Download](https://github.com/nazeeh111/Skyharmonic/releases/latest) · [Paper](output/pdf/Skyharmonic.pdf)

## How much clock error can the answer survive?

[**Try the clock check**](https://nazeeh111.github.io/Skyharmonic/#clock-test). Three flyovers agree. What if we lose a flight and all the timestamps share a clock error? Skyharmonic tests one place and time against every allowed shift and every single omission. It shows which combination does the most damage.

[![In the three-pass simulation, the weakest model share drops from 56.58% at ±2 seconds to 5.61% at ±2.5 seconds.](docs/assets/clock-check.png)](https://nazeeh111.github.io/Skyharmonic/#clock-test)

Choose **Allow one missing** and **Keep at least 50%**. The limit in this example is **±2 seconds**. Move to ±2.5 s to see why. The jumps come from the one-second grid. The [independent calculation](tools/tolerance_exact.py) checked all 52 entries in the teaching example. See [64 new simulations and controls](docs/tolerance-check.md) for how the model behaved on other signals.

**Why the app keeps the original answer.** In 64 new simulations, 15 three-pass matches qualified. Optimizing the score improved it on all 15. Across the entire ±1.5 s error range, the original point met the simulated target **11 times**, the optimized centre **6**. The other 49 sessions were declines. Two of 192 deliberately invalid controls also produced matches.

[**Which answer would you keep?**](https://nazeeh111.github.io/Skyharmonic/#clock-cases) Choose before seeing the simulated truth. One case has two equally scoring answers and only one works. An [integer calculation](docs/time-options-check.md) shows that even perfect hindsight about ties could lift the optimized score to just **7 hits out of 15**. The recording matcher keeps the original fit and shows how far an alternative would move.

## What would change the answer?

[**Test one answer in your browser**](https://nazeeh111.github.io/Skyharmonic/#reach). Pick **2 passes**. One place and time can cover 100% of the model weight within 250 m and two seconds. Allow either pass to disappear and the best share in the weaker comparison drops to **3.04%**. Choose **3 passes** to see the minimum rise to **67.15%**. The demo uses simulated sound. These percentages measure model concentration. Field accuracy is unknown.

[Try a shared clock error](https://nazeeh111.github.io/Skyharmonic/#clock-bias) · [Why nine disk shapes are enough](docs/reach-math.md) · [Read every result](docs/reach-check.md)

## Can one flyover predict another?

[**Hold out a whole pass**](https://nazeeh111.github.io/Skyharmonic/#unheard). Two simulated flights crossed the same recorder. The app hides the second sound and forecasts how its pitch should change using the first flight and traffic reports. Choose **Hear prediction**, then **Compare with sound**. Scrub the forecast, compare tones and try the strongest rival timing.

| Try next | What to look for |
| --- | --- |
| [Swap two sounds](https://nazeeh111.github.io/Skyharmonic/explorer.html#exchange) | Compare predictions for two recorders. Find an exchange that beats the correct assignment. |
| [Match the entire set](https://nazeeh111.github.io/Skyharmonic/explorer.html#lineup) | Forbid one link and follow the chain. Find a wrong answer that survives all 289 deletions. |
| [Change the clock by four seconds](https://nazeeh111.github.io/Skyharmonic/#clock-fault) | A convincing match survives. The separate clock comparison flags a conflict, but its strongest offset has the wrong sign. |
| [Look between grid points](https://nazeeh111.github.io/Skyharmonic/#refine) | Compare two estimates of place and time. Try phase measurement, then reveal the simulated answer. |
| [Follow a turning flight](https://nazeeh111.github.io/Skyharmonic/#turning) | Smoothing the path makes the first result worse. Case 8202 declines. Try 8203 to see an improvement. |
| [Explore all 61 clock errors](https://nazeeh111.github.io/Skyharmonic/explorer.html#benchmarks) | Change how many flights compete. Check which conclusions depend on a single recording. |

All examples run without an account, microphone or upload. To analyze an enrolled recording, [start with the local app](#start-with-a-recording).

## What the benchmarks show

<a href="https://nazeeh111.github.io/Skyharmonic/explorer.html#benchmarks"><img src="docs/assets/benchmarks.png" width="960" alt="At known positions the spectrum direction recovered both the flight and clock in 55.51% of sets. Pitch scored 53.36%, time support 1.78% and uniform guessing 1.61%."></a>

- **40 real recordings, fixed receiver positions.** In the five-flight test, pitch recovered the paired flight in 67.95% of sets and both flight and time in 53.36%. The 200,692,440 comparisons reuse those same clips. One clip reverses the small lead of the spectrum-direction method.
- **A better forecast can fool you.** The first pass improved 21 of 23 forecasts for the held-out sound in a turning-flight simulation. It also improved 21 of 23 after swapping in unrelated sounds. The [assignment test](docs/specificity-check.md) compares both pairings directly.
- **A stricter test.** On 18 scorable cases from 24 new simulations, the whole-curve method chose the correct pairing 135 times out of 153. Separate intervals got 112. Both got 5 of 6 non-overlapping pairs. With all sounds competing at once, the whole-curve gain ranked the correct sound first only twice.
- **A stable error.** The same score recovered just one correct link when all 18 sounds had to be used once. [All four links](docs/lineup-check.md) that survived every permitted deletion were wrong. In a separate test on the published recordings, 393 of 885 stable links under the spectrum-direction rule had the [wrong flight](docs/roster-check.md).
- **One answer after a missing pass.** In 24 fresh simulated triples the model returned seven three-pass matches. The [two proposed summaries](docs/reach-check.md) hit both targets on those seven. A swapped sound also gave a tight false match. In [48 further sessions](docs/reference-check.md) with altered audio, the three-pass grid met both targets on 12 of 12 answers and declined 36. The centre chosen to withstand an omission hit 11 of 12. A common timestamp error can defeat either method.
- **24 simulated turning-flight pairs.** Sixteen got an answer. Median error on those same answers fell from 103.8 m on the grid to 54.2 m with smoother paths. Eight of 24 wrong clocks still produced a match. **No field accuracy has been measured.**
- **46.7 million archived reports.** A batch of 320 prefix searches ran 10.96× and 16.34× faster in two measured runs, including index setup. The ordered results agreed exactly. These are search timings on one heavily loaded computer.

[Read the complete benchmarks](BENCHMARKS.md) · [Reproduce the study](docs/reproduction.md) · [Run the checks](docs/development.md) · [Keyboard and screen guide](docs/interface-check.md) · [Download the scorer](https://github.com/nazeeh111/Skyharmonic/releases/latest)

## Check a result that looks too good

<a href="https://nazeeh111.github.io/Skyharmonic/"><img src="docs/assets/sound-match.jpg" width="860" alt="A simulated pass in Sound match with measured pitch, predicted motion and possible recording regions"></a>

### Listen to the same sound in two places

[Open the experiment](https://nazeeh111.github.io/Skyharmonic/#twins). Three flight paths cross. The two possible recording sites are **3.98 km apart** and their start times differ by **36 seconds**. In this constructed case, the pressure waves agree at both sites.

1. Choose **Hear A** and **Hear B**. Both predictions have the same changing pitch.
2. Choose **Turn 90°**. Listen again and watch the curves separate.
3. Try **Best turn**. The largest pitch gap occurs at 180°. The turn that best distinguishes the shapes in this example is 97°. A different engine tone can absorb much of a large frequency gap.
4. Choose **Test the generated sound**. Compare the structured example with what the pitch tracker actually recovered.

The [proof and assumptions](docs/geometry.md) explain why more crossing paths can preserve the same ambiguity. The [Lean files](proof/README.md) check the algebraic steps. These examples use simulated signals.

### What else fits?

| Try this | What to look for |
| --- | --- |
| [Check a place and time](https://nazeeh111.github.io/Skyharmonic/#pair-check) | Only 238 of 4,902 combinations in the two shaded summaries have joint weight. Choose **Best time here**. |
| [Hear the key moments](https://nazeeh111.github.io/Skyharmonic/#moments) | Compare the same two samples before and after Doppler correction. See how much one measurement can move the result. |
| [Check every simulation](https://nazeeh111.github.io/Skyharmonic/explorer.html#proofs) | A 39.4 m circle around all remaining possibilities can hide an empty set. Inspect all 480 decisions. |
| [Change the pitch allowance](https://nazeeh111.github.io/Skyharmonic/#limits) | Add a crossing flight. Compare the measured pitch with flight motion. Check between cell centres, then **Check fractional times**. |
| [Swap only the sound](https://nazeeh111.github.io/Skyharmonic/#precision) | Switch between two recordings from the same simulated site and a mismatched pair. The wrong pair looks more precise. |
| [Replay a false match](https://nazeeh111.github.io/Skyharmonic/#swap) | Sounds from two different virtual recorders can yield a small area and a one-second interval. |
| [Remove the correct flight](https://nazeeh111.github.io/Skyharmonic/#mirror) | The same audio can produce a smaller region that excludes its source. |
| [Hear a moving flight](https://nazeeh111.github.io/Skyharmonic/explorer.html#arrival) | Scrub the timeline to compare when a tone left the aircraft with when it reached a virtual airport. |

A model weight measures agreement under specific assumptions. The separate pitch check asks whether a **single** answer could cover all compatible explanations within 250 m and two seconds. Its possible outcomes include a conflict, an empty set and an unresolved search. No field accuracy claim follows.

## Start with a recording

Use only reviewed audio from your own consenting, enrolled stationary site. Start with a declared **20 × 20 km** square, approximate elevation, a local **.sky** traffic archive and the first sample’s UTC time within **30 seconds**. An arbitrary date and location cannot be recovered from sound alone.

1. Unzip [Skyharmonic Live](https://github.com/nazeeh111/Skyharmonic/releases/latest). Use **Prepare Day** for the public UTC date, then disconnect and open **Skyharmonic-Match.html**.
2. Choose **Open recording**. You can select one sound, the local .txt consent receipt and the .sky archive together. Confirm permission before opening the audio.
3. Use **Find flyovers** on a WAV up to 45 minutes. Listen to and edit up to three suggested passes. A short clip can go straight to comparison.
4. Enter the declared area, elevation and approximate UTC. Compare the passes. Select a region, scrub the spectrogram or use **Undo Doppler** to hear a predicted correction. Choose **Test 250 m and 2 seconds** to see how much weight one answer can cover. The chart and its keyboard controls give the same readings.

**A plane you can hear disappears in the scan?** Stereo microphones can record opposite waveforms. If mixing the channels nearly erases the sound, Skyharmonic pauses. Choose left, right or the original mix. In [12 simulated flyovers](docs/release.md#stereo-check-in-42), mixing opposite channels lost every suggestion. Either channel recovered all 12. This checks the scan stage only.

The [offline matcher](docs/match.md) blocks network connections and holds files in memory. It cannot authenticate consent. Keep third-party recordings and identifying material out. Blind trials require the [separate custody protocol](docs/protocol/field.md).

## Explore civil flights

[Open the map](https://nazeeh111.github.io/Skyharmonic/explorer.html) or [choose a live airport](https://nazeeh111.github.io/Skyharmonic/explorer.html#live). Search by callsign, registration, type, ICAO address, airport or city. Check source and age before relying on a position. Missing traffic, gaps and interpolated segments are labeled. A missing report cannot establish an empty sky. Do not use the viewer for navigation.

[**Replay five simulated replies**](https://nazeeh111.github.io/Skyharmonic/explorer.html#replies). Choose **What changed?**, then **Inspect older position**. Step back one reply to see a newer position in the earlier message. Step back again to find a reply with no eligible tracks. The selected track stays selected.

![Simulated traffic, flight detail and UTC playback in Skyharmonic](docs/assets/explorer.jpg)

**Live** requests traffic around a public airport only after a deliberate action. A fresh feed may contain an old position. The viewer reports both ages and pauses live sound for stale or out-of-order updates. **Hear live** synthesizes a tone from received motion reports. **Local mic** displays nearby sound with permission. Its optional headphone monitor has no recording or flight attribution. The two channels are separate. The [listening guide](docs/listen.md) explains sound arrival, refresh, browser restrictions and saved snapshots.

### Live on your computer

If **Get live traffic** fails, follow **Open the airport feed**. Copy its full response back to the viewer and verify the UTC preview. Choose **Open pasted data** to view one snapshot. For a timeline choose **Keep for replay**, reload the feed later, paste again and choose **Open replay**. These observations keep their provider times and are always marked as saved.

For automatic updates, use the local Live package with Python 3.12. Run **Skyharmonic.command** on macOS, **Skyharmonic.cmd** on Windows or the following command from the package folder.

```sh
python3 -m sky --port 0 --open --live
```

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

## Run the checks

From a checkout or the reproduction ZIP, use Python 3.12 and Node 24. These checks run offline.

```sh
python3 -S tools/workbench.py quick
python3 -S tools/repeat.py --status
```

For the independent clock check, run `node tests/tolerance.cjs`. Use `python3 -S tools/workbench.py resume` for a long replay of the generated waveforms and scores. The same command resumes a stopped run. The [reproduction guide](docs/reproduction.md) also covers the independent optimizer and the licensed source checks.

## Earlier checks and negative results

| Question | Result and scope |
| --- | --- |
| Can sound identify one of five candidate flights? | [Pitch order](docs/clock-check.md) ranked the paired path first 68.3% of the time, versus 20% chance. The earlier spectrum search gave 59.9%. |
| Does the rest of the spectrum help with time? | [Directional alignment](https://nazeeh111.github.io/Skyharmonic/explorer.html#spectrum) alone gave 11,725 joint flight and clock hits versus 11,322 for pitch. Adding it to pitch changed none of the joint hits. |
| Can a model recognize missing flights? | The [held-out-day model](https://nazeeh111.github.io/Skyharmonic/explorer.html#learning) declined every voluntary comparison. Dropping omission training led to 1,576 false answers on removals. |
| Can a map hide a fit? | [Nine probes per cell](https://nazeeh111.github.io/Skyharmonic/explorer.html#finite) missed three of the six planted pairs known to fit at ±0.50%. Cell centres missed all six. |
| Would better scheduling solve the problem? | At six seconds of delay, [testing all 526 combinations](https://nazeeh111.github.io/Skyharmonic/explorer.html#choice) of up to three usable passes yielded accepted answers in only four of 32 virtual windows. None were within 250 m. |
| Could a different recording site change that? | [Swap time windows](https://nazeeh111.github.io/Skyharmonic/explorer.html#assignment) across four virtual sites. In 128 combinations, only one site produced any accepted subset. |

The [integer checker](docs/projection-check.md) reproduced all 468 earlier definite decisions and resolved the remaining 12. In 480 simulation comparisons, 348 had no fit, 115 had alternatives too far apart and 17 admitted a single cover within 250 m and two seconds. The 14 genuine covers, from ten scenes, contained their virtual recorders. **Three mismatched pairs passed too.** These are repeated model checks on generated sound.

Recording comparisons use 40 selected public flyovers at the publisher’s fixed reference points. The 20,480 grouping trials reuse those signals. Location tests use generated listeners. The day experiment uses archived traffic and simulated measurements. **Field work remains open**, with 0 of 12 development sessions and 0 of 20 blind trials. There is no external preregistration or measured blind accuracy.

[Earlier archive results](docs/archive-results.md) · [Every choice and control](results/choice.json) · [Four sites](docs/allocation-check.md) · [Continuous search](docs/continuous-check.md) · [Exact circle checks](docs/radius-check.md) · [Acoustic methods](docs/spectrum-check.md) · [Scorer](SCORER.md) · [Manuscript source](manuscript/) · [Development](docs/development.md) · [Release verification](docs/release.md)

## Privacy and rights

The numerical comparisons run locally. No generative model scores a flight or a location. Optional interpretation through the OpenAI Responses API needs explicit approval for one exact redacted count summary. Never post recordings, precise locations, archive extracts or participant information in issues.

Derived flight databases contain information from [adsb.lol](https://www.adsb.lol/) under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Source recordings retain their own terms. [Compare rights, pricing, coverage and latency](docs/data.md) · [Prior work](docs/lineage.md)
