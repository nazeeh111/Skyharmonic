# Find a flyover in a recording

[Open Sound match](https://nazeeh111.github.io/Skyharmonic/) or open **Skyharmonic-Match.html** locally. The first example generates a new 42-second waveform, measures its pitch, and compares three simulated flights. Try **Missing aircraft** or **Steady tone** to see the app decline a match. [Flight map](https://nazeeh111.github.io/Skyharmonic/explorer.html) opens the separate live and archive explorer.

## Your own enrolled site

Use an exploratory recording from your own consenting, enrolled stationary site. Keep blind trial material under the [separate field protocol](protocol/field.md). Never use this screen to locate a third party. Do not send recordings, positions, receipts or identifiers to anyone.

1. Get the standalone matcher from the [downloads](https://github.com/nazeeh111/Skyharmonic/releases/latest). Prepare the local [indexed archive](../README.md#index-a-real-day-locally) before disconnecting. Include at least 110 seconds before the nominal start and 30 seconds after the end. The 110 seconds allow for a clock error and up to 80 seconds of acoustic delay. The window is intentionally bounded.
2. Disconnect and open the matcher in a modern browser. Select **Open recording** or drop a 12–120 second clip containing one pass. Include both approach and departure. PCM WAV up to 64 MiB is preferred. Browser-decodable compressed clips up to 8 MiB may also work. Avoid speech and remove unrelated material. For a trimmed clip, use the updated time of the first sample.
3. Enter the approximate recording start in UTC to the second. Select the .sky file and the original local consent receipt for the site. Enter the centre of your declared 20 × 20 km region and approximate ground elevation. Leave the true receiver position out. Confirm your authority, then choose **Compare flights**.
4. Inspect **Pitch over time**, the spatial regions and the UTC distribution together. Switch paths to see which regions and times remain under a particular flight. Clear the session with **Reset to example**. Close the tab after use.

The browser checks for a nonempty UTF-8 receipt and requires an explicit attestation. The operator verifies the document, site, recording, enrollment and permission. The page cannot independently authenticate those facts. The numerical code receives only a mono signal, relative tracks and their declared frame. The page reads no GPS tags or file creation timestamps as evidence. It has no API calls, persistent storage, telemetry or microphone access. A content security policy disables network connections. The map and documentation links navigate to separate pages.

## How to read a result

- The bright cells represent more relative model weight. The area reports the size of a set containing at least 90% of spatial weight, including ties. Numbers mark peaks of connected regions. Each regional percentage sums its included cells, so the list need not total 100%. Coordinates are grid cell centres. The metre-scale precision of a field deployment has not been established.
- Each regional time range is conditional on the cells in that region. The overall clock plot is a separate marginal. Its highlight spans the central 90% of the time weights. The reported time is the **start of the clip**, not the instant the aircraft was directly overhead. Spatial and time summaries do not form a 90% joint guarantee.
- The pitch graph overlays the best-fit prediction from the highest-weight qualifying path, or the selected path. A single straight path can admit two mirror regions. A position farther along the track can trade off against a different clock error.
- A path share is conditional on the listed possibilities and the thresholds below. Even one remaining path can be wrong. There is no calibrated probability that an aircraft was present, nor an unrestricted search for an unknown country, date or flight.

## Exploratory calculation

The implementation in [inference.js](../web/inference.js) reuses the archive reader and adapts the acoustic study’s [spectral trace and propagation calculation](../sky/study/audio.py). The field estimator and its preregistered rules are unchanged.

1. Band-limit the audio at 4096 samples/s. Use 0.75 s Hann windows spaced 0.25 s apart, a 4096-point transform and median background removal. Before consulting any flight data, trace a predominantly falling narrowband peak between 55 and 950 Hz with dynamic programming. Reject inadequate support, duration or pitch change.
2. Seek local archive blocks around the declared centre. Split tracks on unsupported gaps over 40 s, jumps, ground states and invalid speeds. Require at least three observations per fragment and evaluate only supported arrival times. Heights above ground are approximated with geometric altitude where supplied, otherwise pressure altitude, minus one local elevation. Wind, terrain, reflections, source RPM changes, overlapping aircraft and missing surveillance can all distort the result.
3. Evaluate a 64 × 64 grid of 312.5 m cells, 61 possible start offsets at one-second intervals and three sound speeds of 333, 340 and 347 m/s. Use equal prior weights across these hypotheses and track fragments. Solve the arrival equation inside each segment. With distance r and sound speed c, arrival is emission plus r/c. The received frequency equals an unknown steady emitted frequency times c/(c + radial velocity), positive velocity pointing away. Predictions are tabulated every half-second.
4. Profile the unknown log source frequency with a mean across up to 23 uniformly spaced ridge points. Weight by exp(−8 × mean squared log-frequency error / (2 × 0.022²)). Contributions over 0.012 mean squared error are negligible and omitted. The scale and eight effective observations are engineering assumptions, not learned calibration.
5. Require each path's best hypothesis to pass an all-frame check. Root mean square log error must be at most 0.015, squared error at most 35% of the flat-tone variance, and error below 75% of the better of two simple drift fits (linear in Hz or log Hz). Reject sweeps already fitting within 0.003 log error. A path that fails contributes no weight. Return **No match** when none qualify. Thresholds were revised using generated controls, including a false match when a flight was missing. These controls are development tests.
6. Sum weights across surviving hypotheses and normalize. Show joint evidence through region-conditioned time intervals. Report alternatives instead of forcing a unique recording location.

## Checks

Run `node tests/match.cjs` for generated waveforms and controls. With the complete December 15, 2026 archive, run `node tests/match.cjs .local/data/2026-12-15.sky`. That test constructs a virtual receiver and a synthetic waveform by independent propagation inversion along a real archived flight. It checks whether the known place and time fall in the two marginal summaries. The first testable synthetic geometry is a software check with no claim of field accuracy. Run `node tests/match-ui.cjs` with the development packages and Python 3.12 for the local file workflow.
