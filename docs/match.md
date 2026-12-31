# Match a flyover recording

[Try Sound match](https://nazeeh111.github.io/Skyharmonic/) · [Get the offline app](https://github.com/nazeeh111/Skyharmonic/releases/latest) · [Open the flight map](https://nazeeh111.github.io/Skyharmonic/explorer.html)

Skyharmonic estimates **which parts of a declared 20 × 20 km square and which start seconds within ±30 s** fit a flyover. It needs the square, approximate UTC, approximate ground elevation and a local flight archive. Sound alone cannot determine an arbitrary date or locate a recording anywhere on Earth.

## Check the clock and a missing pass together

[Open the three-pass simulation](https://nazeeh111.github.io/Skyharmonic/#clock-test). For a supported fit choose **Test 250 m and 2 seconds**, then **Clock check**.

1. Select **All passes** or **Allow one missing**. The latter tests the complete fit and every single omission. With one pass only the complete comparison is available.
2. Set the largest plausible shared timestamp error. This is additional to the ±30 s search for your recorder start. It moves all times together. Download delay alone does not shift a correctly timestamped point.
3. Choose how much model weight one fixed answer should retain. The app shows the largest allowed error meeting that target and what happens at the next step. If timing alone cannot meet it, inspect missing flights, alternative paths and the original signal.
4. Compare **Original grid point** with **Best model share**. The first keeps the supported point from the strongest region. The second can move to any centre. **Proposed shift** gives the distance and time change between those two answers. A stronger share can still miss the actual location or time.
5. Read **Starts that can keep** for every start time meeting your selected target somewhere in the square. A dot represents one instant. A line includes both ends. The offsets are relative to the supplied UTC. Different starts may need different positions. A gap means that no position meets the target at those times.
6. Open **Show the proposed answer and all clock bounds** to read the proposed UTC and position relative to your search centre. The table includes all 13 settings. Each row may choose a different answer. Within one row the answer stays fixed for every shift and omission. Changes between steps occur at half-second boundaries because possible starts are sampled once per second.

In the simulation, losing a pass leaves at best 56.58% at ±2 s and 5.61% at ±2.5 s. The limit depends on the supplied grids. It cannot tell you how good your clock really is. A peak can be concentrated at an incorrect time, and more passes cannot establish an absolute clock reference by themselves.

### Which answer holds up?

[Choose before seeing the answer](https://nazeeh111.github.io/Skyharmonic/#clock-cases). Inspect all 15 three-pass fits from a separate set of 64 simulations. Pick the original map point, the highest model share, or **Reveal without choosing**. Both answers face the same timing and position test. A hit needs at most 250 m error and at most half a second of nominal time error to accommodate the entire additional ±1.5 s shift.

Open **What happened across all 64 sessions?** to jump to a gain, a loss or an exact tie. The comparison shows aggregate errors from a fixed exercise. It cannot evaluate your recording. The [integer check](time-options-check.md) explains how one tied alternative can rescue an error and why changing ties cannot rescue five others.

## Check a single answer

[Try the precision check](https://nazeeh111.github.io/Skyharmonic/#reach). Click **Test 250 m and 2 seconds** below the main finding on a successful match. If you selected an individual path or a single second, return to all paths and times. The check uses the entire weight grid for the selected pass or the combined evidence. A declined fit stays declined.

Choose **All passes** to find the disk and time window that cover the largest fraction of the grid. **Allow one missing** finds one centre that works as well as possible in its weakest comparison, including each omission. The bars show what that same centre covers after each change. The point can lie between recorded samples. It never replaces the original map. The map, clock and this diagnostic all use the same inferred model.

The example has buttons for one, two or three synthetic passes. These change only the comparison inside the dialog. Real sessions use the passes already reviewed. Use the **Move the clock** slider to check other starts at the same place. The clock chart uses all selected passes. Use the arrow keys to move a second at a time. Choose **Reset time** to restore the summary.

[Try a shared clock error](https://nazeeh111.github.io/Skyharmonic/#clock-bias). If every report uses the same wrong clock, adding more passes cannot identify the time reference. Move **Possible common error**. The three quantities give the weakest share when keeping the summary start, the best such share when choosing a start at the same place, and a ceiling ignoring place. A bound of ±3 seconds makes the extreme answers six seconds apart. No two-second estimate can cover both. The main recording start stays unchanged.

[Geometry](reach-math.md) · [Three-pass comparisons](reach-check.md) · [Clock bounds](reference-check.md)

## Try a match without a file

[Hide a whole pass](https://nazeeh111.github.io/Skyharmonic/#unheard) or open the basic example and choose **Add a crossing flight**. Choose **Hold out a pass**. Before revealing the sound, switch between traffic alone, place alone, time alone and both. The band shows the middle 80% of the predicted pitch changes. The new calculation does not use the hidden pass’s measured pitch, path shortlist or combined answer.

Choose **Hear prediction** to hear the median change on a single 240 Hz tone. Choose **Compare with sound**. The dots show measured changes. **Compare tones** then plays the prediction and measurement in that order, both over one second with the same starting frequency. A lower score means a closer forecast. Moving a model estimate can make a false match look more precise. The original decision stays in view when you close the comparison. Select **Hear interval** to play only that part of the unmodified sound with short fades at its ends. Use the slider to hear the previous or next comparison. The text table contains the same 17 intervals and shows gaps explicitly. Changing the withheld pass makes a new forecast.

When all 17 pairs are present, **Show strongest rival** overlays the same changes with their timing shifted. The check preserves complete predicted curves, then compares the fit with traffic alone across the original and 16 cyclic orders. A different order can score higher. The crosses are hypothetical. Playback always uses the original interval. These [simulation benchmarks](unheard-check.md) show why a smaller pitch error alone cannot validate the recording position. The [two-sound check](specificity-check.md) tests discrimination separately.

The clock chart combines weights at the exact same spatial sample under independent clocks. It tests differences from −60 to +60 s. An extra four seconds means the held pass would prefer a correction four seconds later than the others. The highest-weight differences may form separate groups. A missing zero flags a disagreement under the model. It cannot tell which device is wrong. The [four-second fault](https://nazeeh111.github.io/Skyharmonic/#clock-fault) even points in the opposite direction. The test never edits the clip or the clock. [How it works](unheard-design.md)

### Look between grid points

Select a region in a joint answer and choose **Refine this region**. The comparison tries to improve one point with the same flight paths and the original pitch tests. Clear **Use phase when clear** for the original frequency measurements. **Smooth flight paths** is optional when phase is enabled. A result must still fit the original segments. Change to another region to repeat the comparison. Return to all times if you pinned a single second. No refinement can turn a no-match outcome into a position.

Try [a turning flight](https://nazeeh111.github.io/Skyharmonic/#turning). Choose **Check example**, then change the path model. The first example gets worse. Choose **New simulation** for other cases. Cases 8201–8203 give a quick comparison. Other numbers rerun the search using newly generated curves. The separate [error ledger](turning-check.md) counts every trial.

## A one-minute tour

1. Select **Scan full example**. The app scans a simulated 4:24 recording, marks the three passes and compares them against simulated traffic.
2. Pick **Pass 1**, then **Combined**. Select a numbered region to see its flight path and start interval. Tap a clock bar or drag the time slider to ask which places fit a particular second. Choose **All times** to return to the estimate.
3. Tap the spectrogram to seek and press **Play**. The plane marks where the sound was emitted. A line connects it to the illustrated receiver. The signed percentage shows how much the model shifts the source pitch as the plane approaches or recedes. The measured pitch and predicted Doppler curve share a time axis. Toggle **Pitch guides** to see the spectrum itself. The cursor marks the measured pitch at the selected time. On the built-in example choose **Hear key moments** for a short comparison. **Undo Doppler** plays the same samples on the selected model’s emission clock. The tone should sound steadier if that model explains it. This changes the timing of all sounds, including interference. It cannot independently confirm the result.
4. **Check example** reveals the simulated recorder and known time. **Review passes** lets you listen, move or remove a cut. Try **Missing aircraft** and **Steady tone** to see how the app withholds a match.

The separate, shorter **Simulated flyover** example adds more clips with **Add a crossing flight** and **Add third flight**. The clips start eight minutes apart. The first pass admits solutions on both sides of a straight flight. More than one group of cells can occur on the same side.

| Short example | Area of the displayed cells | Central start offset interval |
| --- | ---: | ---: |
| First pass | 8.40 km² | −28 to +28 s |
| First two | 0.39 km² | +6 to +8 s |
| All three | 0.39 km² | +6 to +8 s |

The true offset in this generated example is +7 s. The third pass adds no reduction in these two summaries. The full recording example uses 36-second cuts instead of 42-second clips. Its three-pass result concentrates on one display cell and a single second. Shorter cuts can change which curves survive the model checks. There is no evidence of single-cell field precision. A smaller area can still miss the true location. The [tests on recorded sound](recording-check.md) and the [virtual receiver check](traffic-check.md) answer separate questions.

## Explore the evidence

- **Add a crossing flight** compares the same recorder from another direction. **What does each pass add?** shows the result after leaving out one observation at a time. The clock span is the difference between the upper and lower time quantiles. It can be zero on this one-second grid.
- **Closest approach** seeks to the arrival of sound emitted at the nearest supported part of the path. With **Show sound delay** on, the solid plane shows emission. The outlined plane shows where it had moved when that sound reached the recorder. When both points overlap or one lies beyond the map, read the displacement beside the chart.
- **How time moves the search area** plots all model weight by second and east or north displacement, including weight outside the displayed 90% region. Each column sums over the other horizontal direction. A sloping line can mean that changing the assumed clock shifts the feasible recorder location along a flight path. A trend describes the weighted samples. It is not a measured atmospheric effect. Select a column or use the time slider.
- **Test prediction** fits the outer sections without the middle of the selected pass. This runs separately even when a fixed pass failed the ordinary comparison. **Reveal the sound** compares the flight and a generic smooth curve. **Reverse section** tests the same two predictions against reversed sound. **Compare several tones** compares agreement after correcting the sound with the same time coverage as the uncorrected reference. Read the [masked signal test](prediction-check.md) and [relative clock results](clock-check.md).
- Choose **New simulation** for a reproducible pair with a hidden answer. Change the pitch or drop a flight to see what fails. [All twelve simulated pairs](simulation-check.md) are separate from the 40 published reference signals. The original three short demonstrations use precomputed synthetic grids. Select **Recalculate** to rerun them from the audio. Scans of the long example and all user recordings always recompute.

### Can this place and time go together?

In **Simulated flyover**, open **Check a place and time together** under the map. The map and clock summarize the same evidence in different ways. In this example, the 86 shaded cells and 57 whole seconds suggest 4,902 combinations. Just 238 carry any weight. The combinations inside both summaries hold 86.1% of the total model weight.

1. Choose a shaded cell or use the list. The outline follows your choice. Cell centres are in kilometres from the centre of the declared square. Each cell is 312.5 m wide.
2. Select **Try a mismatch** when available. The place and the second each have weight, but no position tested in this cell fits that second. Select **Best time here** to see the strongest second for that cell.
3. Choose another second in the menu or tap the chart. The chart compares all cells with just your chosen cell. Each row scales to its own peak. Read the percentages to compare actual shares. The menu spans all 61 tested seconds, including seconds outside the headline interval.

This check leaves the estimate, selected flight and clock slider unchanged. Return to **All times** and **All paths** if the check is hidden. A zero means no support on this grid under this model. Real field accuracy is unknown. [Read the simulation results](pair-check.md)

**Zoom to fit** frames the shaded cells and the selected pass near closest approach when the flight is within the search square. It stays still while the recording plays. A marker too close to the edge is hidden. Select **Full 20 km** to widen the view.

### A wrong answer that looks precise

Choose [Mirrored flights](https://nazeeh111.github.io/Skyharmonic/#mirror) and select **Check example**. Two opposite places have exactly the same predicted Doppler shift. **Remove true flight** keeps the audio and drops one source path. Select **Check example** again. The displayed area has halved and now excludes the simulated recorder. Restore the flight to bring back all alternatives.

In **New simulation**, choose **Replay a false match**. This replays case 106 with the second sound from case 107. The model still finds an area of 0.20 km² and a one-second start range. There is no common recorder. The app can label the false match because it generated the swapped inputs. It cannot recognize this error for an unknown recording. Switching to **Pass 1** restores that pass’s own simulated answer.

**Swap the second sound** uses the next case number. Cases 112 and 712 wrap to the beginning of their twelve-case group and 999999 wraps to 1. All three demonstration links use synthetic inputs only. [Check a pair](https://nazeeh111.github.io/Skyharmonic/#pair-check) · [Replay the failure](https://nazeeh111.github.io/Skyharmonic/#swap) · [Explore all 24 cases](https://nazeeh111.github.io/Skyharmonic/explorer.html#pairs)

### Two places, one sound

[Open the crossing flights](https://nazeeh111.github.io/Skyharmonic/#twins) or choose **Two places, one sound**. Use **Hear A** and **Hear B** to switch between two generated predictions. The initial signal can come from either point even after the third pass. The starts differ by 36 seconds. Rotate the third flight, try **Best turn** and compare the two curves. The largest instantaneous difference and the strongest change of shape occur at different turns.

Try **Test the generated sound**. **Phase refinement** uses the local rate of phase change on sufficiently isolated tones. Switch back to **Tracked pitch** to see the effect of extraction errors. Most real recordings contain multiple sounds. None of the 40 archived reference clips passed the conservative single-tone display gate. See the [geometry and limitations](geometry.md).

### A misleading fit

[Try swapping the sound](https://nazeeh111.github.io/Skyharmonic/#precision). Choose **Original pair**, then **Swap second sound**. The two original recordings were generated at one position. The replacement came from a different simulated recorder. At ±2% pitch allowance, the false pair leaves a tighter set than the original. A small region cannot establish whether two sounds belong together.

Use the arrow keys on **Browse fits by time**. Each step links a tested start to one actual position. Pale squares show all places the calculation could not exclude. Mint outlines keep only squares still possible at that start. The results use different amounts of subdivision, so sample counts cannot measure the relative likelihood of the two cases.

### What else fits?

[Open the pitch control](https://nazeeh111.github.io/Skyharmonic/#limits). Move **Pitch allowance** to vary how much the inferred source pitch may change after correcting for flight motion. The percentage includes imperfections in measurement and flight data. It has no calibration as an aircraft specification. A higher limit admits more explanations.

- **Farthest places** and **Earliest & latest** show actual tested alternatives. The corrected lines can use different carrier frequencies. A gap between supported seconds remains a gap.
- [Hear the two moments that set the limit](https://nazeeh111.github.io/Skyharmonic/#moments) marks the lowest and highest corrected frequencies for a single fit. Select A or B. Play the same excerpts in time order before and after retiming. Each uses a 0.75-second window with a short fade. The windows can overlap. Both must have path support for corrected playback. The table shows time into the pass, measured pitch and corrected pitch. Correction affects background sound too.
- **Test at** asks how many samples would have to change to meet another allowance while holding the path, sound speed, place and clock fixed. Sort the corrected frequencies and find the largest contiguous group whose highest and lowest frequencies can share a carrier. All remaining samples would have to change. Checking the next extreme at each end also shows the best possible limit after leaving out one sample. A single measurement can matter a lot. These controls never edit the audio or remove evidence from the match.
- **Check between centres** adds eight points per square. The test keeps location and clock coupled across the selected passes. An amber outline means the square has unresolved times and no positive sample. The [24 generated scenes](limits-check.md) include genuine fits missed by both grids.
- **Check fractional times** also searches between seconds. It subdivides the whole region and time window while ruling out impossible boxes. One point and start must be able to cover every remaining fit within 250 m and two seconds for a bounded result. The centre of that covering region need not itself fit. A conflict, no compatible box and an unresolved calculation have different meanings. [Method and checks](continuous-check.md)
- **Browse fits by time** links each accepted sample to a specific clock correction. **Show covering circles** draws the smallest disc containing the tested fits and the smallest disc enclosing every corner of every surviving box. The true minimum radius in the model lies between them. See the [geometry check](radius-check.md). The circle centres are mathematical aids and can fall outside all compatible regions.
- **Cancel check**, switching inputs or changing the allowance discards partial results. The main probability map and its decision remain unchanged. A bounded set does not authenticate the flight, certify GPS accuracy or override a no-match decision.

A [separate experiment](projection-check.md) checks each of the 480 simulated cases with integer bounds and explicit counterexamples. Those additional checks apply only to the generated trajectories.

### Keyboard and text

Tab moves between controls. On the playback slider, Space plays or pauses, left and right move 0.1 seconds, and Shift with an arrow skips five seconds. Use the independent start-time slider to test seconds without changing the estimate. Select a numbered result beneath the map to inspect a region. **Read the charts as text** gives time, measured pitch, model pitch and travel time in a table. The numeric pass editor is an alternative to moving a cut on the waveform. Escape closes the guide or the prediction dialog. Closing the dialog discards its prediction and stops its audio.

## Your own stationary recorder

The **Open recording** button and drag-and-drop accept one recording. You can also include one .txt receipt and one .sky file together, in any order. If your browser cannot fill the other controls, choose the files individually. Replacing the recording clears the preceding selection and authorization. The app reads the audio only after you provide the receipt, confirm permission and start a scan or comparison. The three step buttons move focus between permission, passes and flight data. To compare a short file directly, skip scanning and complete the archive settings. When possible the app checks the time span against the selected archive before the comparison. A covered time window still may lack a flight path.

Use only a reviewed recording from your own enrolled, consenting site. Exclude third-party investigations and recordings containing bystanders or conversations. Keep blind trials under the [field protocol](protocol/field.md). This app can accept a local text receipt and an operator attestation. It cannot authenticate a receipt, independently verify consent or lock a field answer.

### When the channels cancel

If a recording sounds fine in headphones but almost disappears when the two sides are combined, the scan could miss a pass. Skyharmonic pauses before looking for pitches. Choose **Use left channel** or **Use right channel** to rerun the same action on that side. **Keep original mix** uses the usual average, even if silent. The label beside the recording shows your choice. Use **Reset channels** to start over. Once you have cuts, the reset button warns that it clears them too. Changing the recording or permission clears the choice. The original audio stays on your device and is never edited.

This check applies to two-channel recordings. It compares the energy of the average waveform with the mean energy of the two sides after subtracting their separate means in one-second blocks. It triggers at a loss of at least 20 dB across the file, or at most 1% of the original energy left. Silence and constant offsets alone do not trigger it. A short cancellation surrounded by loud unrelated sounds can still go undetected. The check cannot tell which channel is better or whether a plane was present.

For a blinded comparison, fix the channel rule before inspecting passes. Never choose a side by its location score or count a rescan as a new trial.

### Prepare the flight data first

Download and unzip **Skyharmonic-Live.zip**. With Python 3.12 installed, open **Prepare Day.command** on Mac or **Prepare Day.cmd** on Windows. Enter a public UTC date. From a terminal, an equivalent command in the package folder is

```sh
python3 -m sky.day 2026-12-15
```

Replace the date with the relevant day. Allow several gigabytes for the download and indexes. Keep the terminal open and note the printed path to the resulting `.sky` file. On Mac, use Command + Shift + G in the file picker to enter a path in the hidden `.local` directory. This separate importer uses the date only. It can resume a download and a partially built day index. `--offline` prevents network requests. Existing bundles are checked by directory checksum and source metadata. This does not verify every observation block up front.

Allow at least 110 seconds of history before the first selected window and 30 seconds after the last. The 110 seconds cover 30 seconds of clock uncertainty and up to 80 seconds of sound propagation. The current matcher requires one index covering all windows. If the day ends inside a window, the app will decline it. An aircraft can still be absent even when the archive spans the whole interval.

### Open the recording offline

1. Disconnect and open **Skyharmonic-Match.html** from the package. Choose **Open recording** or drop a file. Provide the local enrollment receipt and confirm permission. Use a fresh copy of the app if you cannot verify the origin of the file.
2. For a WAV between 12 seconds and 45 minutes, choose **Find flyovers**. The scan uses the audio alone. Listen to the suggestions and keep up to three distinct flyovers. Edit the start and duration or click the waveform to reposition the selected window. You can also mark a pass the detector missed. A suggestion is a review aid.
3. Supply the UTC of **the first sample of the original file**, to the second. Select the local `.sky` file. Enter the previously declared square’s centre and approximate elevation in metres above sea level. If the centre was a public airport, use the offline airport search. Keep the actual recorder coordinates out.
4. Choose **Compare selected passes**. You can cancel while the app is working. If a pass lacks support, inspect the separate passes and the reasons under **What qualified?**. Keep the unsuccessful outcomes in your records.
5. **Reset to example** clears the in-memory session and stops audio. The matcher has no network connection or persistent session store. The separate map and its live feed have their own [controls](listen.md).

WAV support includes 8, 16, 24 and 32-bit integer PCM and 32-bit float, 1–8 channels, 4–192 kHz, up to 2 GiB. The reader seeks to sample ranges and skips descriptive chunks. For a 12–120 second clip, you can go directly to **Compare flights**. Browser-decodable compressed clips up to 8 MiB may work. Browser decoding is less predictable than PCM. To compare separate clips, give the elapsed whole seconds from the first start, including gaps. Keep them in order and within 45 minutes of the first start. Trimmed clips require the corresponding new first-sample UTC.

## Read the result

The area covers at least 90% of the model weight after summing over clock offsets. Ties at the cutoff stay in the set. The histogram sums over location, with a central 90% start interval. Separate projections can both contain the answer while the actual pair has no support. A regional percentage uses total weight as its denominator, so the displayed percentages can sum to less than 100%. Regions connect adjacent cells, including diagonals. The position shown for a region is one supported sample in its highest-weight cell.

**Explore a start time** conditions the map on the assumed second while keeping the original histogram visible. The map is suppressed when that second has less than one thousandth of the peak clock weight. When viewing a particular flight path, choose **All paths** to restore this control.

Only retain a combined result when every pass fits at a common position and clock shift. Weather, altitude errors, nonconstant engine speed, echoes, clock drift, repeated tones and missing tracks can all invalidate a match. A displayed weight is conditional on the available paths and model. There is no calibrated probability of a correct answer or a valid field precision claim.

## Calculation

1. Mix to mono or use the selected channel, then resample to 4,096 Hz. Use a 0.75 s Hann window every 0.25 s and a 4,096-point transform. Remove stationary frequency content and local spectral background. Follow a spectral ridge with a continuity cost. Refine each supported frequency by fitting through three bins.
2. Scan 36 s windows at 12 s steps, including the final window. For a shorter file, use its whole seconds. Require support in at least a third of the frames for an automatic suggestion. Rank by contour duration, support, contrast and direction. Separate suggested starts by at least 90 seconds. Use at most three proposals. Manual cuts still pass through the subsequent signal checks.
3. Read nearby airborne track fragments from the local index. Prefer geometric altitude when available, fall back to pressure altitude and subtract the specified ground elevation. Reject unsupported gaps and speeds. Do not extrapolate. The solver uses a local tangent plane, a 64 × 64 grid of 312.5 m display cells, nine interior positions per cell, 61 integer clock offsets and sound speeds 333, 340 and 347 m/s.
4. For each traced arrival time solve `t = u + distance(u) / c` on the supported straight segment. Here `u` is emission time and `c` is the sound speed. The predicted pitch is the source pitch times `c / (c + radial_velocity(u))`, where positive velocity means receding. Fit one unknown log source frequency by its mean residual. The graphic uses the same model. It can offer corrected playback only when the trajectory spans the full clip.
5. Reject a simple linear or exponential sweep with log RMS error below 0.003. For every remaining position, offset, path and speed, require all measured frames to be covered. The RMS limit is the smallest of 0.015, a jitter allowance, 75% of the smallest error from a linear sweep in Hz, a linear sweep in log Hz and a cubic in log Hz, and the square root of 35% of flat-tone variance. The jitter allowance starts at 0.005 and adds 2.5 times an estimate based on the median absolute second difference of log pitch. These engineering thresholds were developed on controls. A smooth bend originally passed unrelated flight tests, which motivated the extra cubic comparison. It uses least squares on normalized elapsed time, without any flight data. The [timing experiment](traffic-check.md) preserves the earlier decisions. Search shortcuts bound the minimum possible error across a tile and the partial residual within a trajectory. They cannot create a weight.
6. For a surviving hypothesis of log RMS error `r`, assign relative weight `exp(-4 (r / 0.022)^2)`. This uses eight effective observations to limit the apparent precision of correlated frames. Sum over the path and speed alternatives. The normalized result is sensitive to this assumed scale and the supply of fragments in the index.
7. Multiply the per-pass weights **at the identical subcell position and clock offset** before pooling the nine samples into a displayed cell. Reject if any pass fails or if the largest product of peak-normalized grids is below 0.05. This last check is a heuristic. Shared atmospheric or altitude biases can make the result too narrow.

The scan and manual editing tools are exploratory. Their use does not implement the field rule of three inspections including discards. That rule, chronological replay and delayed feeds remain in the separate study scorer.

## Software checks

Run from the source checkout using Node 24. The first five checks use generated audio. The optional archive argument also exercises independent sound propagation from a real trajectory to a virtual receiver. No real observer location is estimated.

```sh
node tests/listening.cjs
node tests/channels.cjs
node tests/channels.cjs --stress
node tests/session.cjs --long
node tests/worker.cjs
node tests/grid.cjs
node tests/match.cjs .local/data/2026-12-15.sky
node tests/match-ui.cjs
```

The last check requires the development packages and Python 3.12. Set the environment variable `SKY_DISK` to the complete December 15, 2026 archive path to run the optional virtual flyover and unrelated-audio control through the file pickers. The application itself does not require Node or an account.
