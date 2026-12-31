# Offline release checks

A checkout contains the viewer, its editable browser code, the numerical methods, the redacted outcome tables and the manuscript. The separately downloadable scorer contains the study modules, protocols, aggregate verifier, public results and synthetic tests.

The **Skyharmonic-Live.zip** package includes Sound match, the day importer and the separate flight map with live traffic, aggregate study and manuscript. The [listening guide](listen.md) covers microphone consent, sound generation and live refresh behavior. The research scorer remains separate.

## Use a distribution

Verify `SHA256SUMS` in the download folder with `shasum -a 256 -c SHA256SUMS` on macOS or `sha256sum -c SHA256SUMS` on Linux. Unpack the scorer or reproduction ZIP into a fresh directory. Enter the top-level folder and run `python3 tools/verify.py --require-day` with Python 3.12. The process reads the distributed records offline and checks the actual counts, matched comparisons, code hashes and denominators.

Use [the field protocol](protocol/field.md) for custody and enrollment. Run the synthetic rehearsal before any field study. The field tool is in `sky/study/field.py`. Never send the study vault or a private analysis package to the public app.

## Build from a checkout

Run the [reproduction checks](reproduction.md). With the checked outcomes available, first rebuild the application report, then the PDF and the two apps. Review the rendered product, run the unit tests and confirm the exact staged file inventory with `python3 tools/check_public.py`. Commit the reviewed files. Then run `python3 tools/release.py VERSION` with a new local label.

The builder writes a new `dist/VERSION` folder. The ZIP comment identifies the commit. The builder checks local Markdown links against the files included in each package. All three ZIPs are reopened and each byte compared with the committed tree. All source paths are relative to their package. Use `--preview` only when checking an explicitly incomplete release. A preview cannot substantiate a full-day result.

The GitHub Pages branch is `codex/pages`. It contains `.nojekyll`, two copies of the offline matcher (`index.html` and `Skyharmonic-Match.html`), the map (`explorer.html`) and `output/pdf/Skyharmonic.pdf`. The release builder performs no GitHub writes. The verified download links in each GitHub release point to a specific commit on `codex/downloads`. Confirm deployment against the reviewed files and check the simulation, mobile view, PDF and saved-snapshot fallback after publishing.

## Benchmark and interface checks

- Test [the sound exchange](specificity-check.md) in both cohorts and the [whole-pass forecast](unheard-check.md) under all controls. Confirm that stopping, changing a pass or opening another example discards the previous answer.
- In the source package run `python3 -S tools/workbench.py benchmarks`. For a fresh calculation of the predictions and original seals, `python3 -S tools/workbench.py replay` takes substantially longer.

- Use the [reproduction guide](reproduction.md) for an offline recount. Compare each displayed five-flight result with the 40-by-61 rank matrix. Check the accessible clock ledger, all five candidate counts and both endpoints. Rotating the display must keep the selected recording and clock.
- Test both clean and corrupted [turning cases](turning-check.md), including a no-match case, the shift controls and the simulated answer reveal. A pose inspection leaves the original support unchanged. A whole-pass forecast worker rejects waveform or result fields.
- Verify the live pointer using two distinct airport responses and the provider selector in both directions. The captions must identify saved data. Exercise a corrected timestamp, an older position in a newer feed and a stale position under an otherwise current feed. Use the [provider notes](data.md#live-response-and-replay) to distinguish measured behavior from access limitations.
- The search speed ratio is specific to 320 prefix searches over the benchmark day. No end-to-end timing or field accuracy follows from it.

## Stereo check in 4.2

A mono mix can erase a flyover. We tested whether the [channel warning](match.md#when-the-channels-cancel) can catch this failure before the Doppler search. The tests use the same scan and scoring code as 4.1.

| Input to the scanner | Pass suggestions on 12 synthetic recordings |
| --- | ---: |
| Identical left and right | 12 of 12 |
| One side inverted, averaged as before | 0 of 12 |
| Inverted pair, listener chooses left | 12 of 12 |
| Inverted pair, listener chooses right | 12 of 12 |

Run `node tests/channels.cjs --stress` in the source or scorer. Each row uses the same first pass from each turning simulation with seeds 41001 through 41012, written as two-channel 16-bit PCM. Each inversion triggered the warning. Either selection returned the same window boundaries as ordinary stereo. The ordinary stereo runs reproduced the original samples, windows and overview exactly. These deliberately constructed cases test recovery of a signal. They do not measure how frequently this fault occurs, whether a pass is correctly identified or where it was recorded.

With the [local archive inputs](recording-check.md), `python tools/check_channels.py` uses the central 36 seconds or the full clip if shorter. The test converts each reference waveform to 4,096 Hz mono and constructs matching and opposite stereo pairs in memory using 32-bit floats. All 40 ordinary excerpts matched the prior decoder sample for sample. All 40 inverted pairs triggered the warning. Each selected side reproduced its own samples, including its sign. No padding was needed. The inversion was added for the test. Only the signal enters the comparison.

Run `node tests/session.cjs --long` in the source checkout for the 45-minute, 48 kHz stereo simulation. The scanner selected three passes and kept the simulated site and clock in their shared region. The largest read was 2,304,572 bytes from a 518,400,116-byte virtual file.

## Clock check and saved replies in 4.1

Run `npm run test:clock` with the optional UI packages. The three-pass [clock check](https://nazeeh111.github.io/Skyharmonic/#clock-test) should show 56.58% with one missing pass at ±2 s. The original grid point should retain 54.98%. The best share at the next setting should be 5.61%. Check the selected threshold, the worst case, numeric table, cancellation, switching pass counts and return to the original answer. The [independent calculation](tolerance-math.md) and [synthetic checks](tolerance-check.md) use distinct inputs.

Open [the masked simulation exercise](https://nazeeh111.github.io/Skyharmonic/#clock-cases), reveal the first case and confirm that one tied solution meets both targets. Check that moving to another case hides the previous errors. `python3 -S tools/check_clock_loss.py` verifies the integer witnesses and exclusions.

Run `npm run test:replies`. The [five-reply demonstration](https://nazeeh111.github.io/Skyharmonic/explorer.html#replies) includes a repeated position, an older report and an empty response. Confirm the selected track survives both directions. Set `SKY_SNAPSHOTS` to a local index to exercise its own observations. The optional index check in 4.0 expected the original replies under a fixed directory. In 4.1 the index alone suffices.

## Space, clock and evidence in 4.0

- Use the [quick checks](https://github.com/nazeeh111/Skyharmonic/blob/main/docs/development.md) in the source package, then the full interface, extended and limits commands. Use [reproduction](reproduction.md) for fresh numerical replays. A public recount, an input replay and a deployed browser check answer different questions.
- Recheck the exact synthetic tie, the orientation sweep, gaps in the time set, bounded and unresolved outcomes, and the three false-precision swaps. Inspect the stored case against independent arrival roots. Rebuild all seven nine-sample teaching grids. A changed allowance or recording must clear the old result.
- The desktop package contains both offline apps, the public-airport launcher and the day importer. It includes reading copies of selected experiment sheets. Use the scorer or full source for verification. Neither distribution contains recordings, study station coordinates, raw traffic or a key.
- Inspect the 32-window day, original and updated geometry and balanced-site comparison. Forced rankings must remain separate from voluntary decisions. Verify all 40 source checks, every inspection including discards, all inputs to the displayed counts and the sealed-profile ranks.
- Confirm the one-step file selection, receipt gate, cancellation, microphone lifecycle with simulated devices and sound arrival from archived reports. Check a local day with `SKY_DISK` and public saved provider frames. This does not establish hardware microphone operation, Windows behavior or current delivery from a provider.

- The exact [disc check](radius-check.md) uses all 480 continuous comparisons. It tightened finite radii and changed zero decisions. A search with no witnessed fit must remain unresolved even when its outer radius is under 40 m.
- Recheck the [480 projection proofs](projection-check.md) and all 17 proposed covers. Eight previously open cases were empty and four admitted a verified cover. This expert check on generated signals is separate from the interactive general search. The proof bundle is included with the scorer and complete source.
- Use the two marked audio excerpts to compare the lowest and highest corrected frequencies. Confirm the result is unchanged by listening. Timing gaps, cancellation and clearing the session must not leave playable excerpts.
- The [airport check](data.md#live-response-and-replay) distinguishes a direct provider response, manual import, browser fetch and local automatic refresh. Check all saved times after a replay, including an empty response. The public demo makes no automatic request at startup.

## Place and time in 3.1

The [pair experiment](pair-check.md) keeps the 3.0 fit and tests what can be read from its joint weights. Recheck the opening example, inspect a mismatched pair and then the strongest time at the same cell. Neither choice may change the original estimate. In the two-pass example the zoomed view must contain both aircraft at closest approach and five seconds either side, with no motion of the background. The swapped-audio example must label its false answer and never reveal a common recorder.

## What was checked for 3.0

- The [ordered pitch comparison](clock-check.md) and [prediction experiment](prediction-check.md) reproduced all 80 anonymous recording-and-clock rows. Source hashes bind the computations to their inputs. The earlier single-tone ranking and the variable-source errors remain available.
- Editing only the middle of a manually selected synthetic WAV changed the revealed test counts and made the ordinary matcher decline. Its pre-reveal prediction and training status were identical. The dialog tests also cover silence, a reversed centre, a different passage and equal support masks.
- The UI checks exercise fast starter examples, text tables and keyboard seeking, the clock projection, a new simulated pair, a missing path, permission revocation, cancellation, archive time coverage and a virtual receiver in the full 15 December 2026 index. The ordinary solver has the same location thresholds as version 2.0.
- All 12 [generated pairs](simulation-check.md) produced results in the stable-tone condition. All 12 changing-pitch pairs and 12 omission controls returned no combined result. These are software checks.
- The current live feed could not be verified through this environment’s HTTP 403 network block. The manual saved-snapshot route remains available. No microphone hardware, Windows installation, prospective enrollment or GPS reveal was used.

## What was checked for 2.0

- The [read-only archive replay](../tools/recheck.py) reproduced the published outcome rescoring, original fixed-reference subset, curve fits, reconstructed profile comparisons and event-time rankings. It compares the numerical records directly and omits only the machine-specific timing field of the subset analysis.

- The browser workflow was exercised with generated sounds, a local simulation index and the complete December 15, 2026 traffic day. The day retained 46,716,427 reports. The file-control test generates a virtual pass under an eligible path, then tests an unrelated recording against the same traffic. The [timing experiments](traffic-check.md) use additional windows and retain the failures.
- The offline scanner streamed a generated 48 kHz stereo WAV lasting 45 minutes. It selected three different flyovers. The maximum single read was 2,304,572 bytes, out of 518,400,116. The test continues through validation, three trajectory comparisons and a joint check at the known cell and clock.
- Tests compare the tile filter with an exhaustive search over 2,248,704 sampled positions and clock combinations per example. Other tests address contradictory clocks, duplicate audio, invalid inputs, cancellation, corrupted archives, short flight coverage, unrelated tones and the number of cells actually painted.
- In the reference listening test, moving the generated signal to the correct emission clock changed its initial and final frequency peaks from 352 and 192 Hz to 237 Hz at both ends. Real background sound will also be retimed. The correction is never fed back to the scorer.
- Saved provider responses passed local ingestion and playback checks. A fresh adsb.lol request returned HTTP 403 on the command line and automatic fetching in the public browser failed. The direct airport link opened two fresh provider replies. Paste and local replay worked in both directions. The [verification note](data.md#live-response-and-replay) distinguishes position age from delivery latency.
- Local microphone lifecycle tests use simulated devices. No new field recordings were collected. Windows launcher behaviour still needs a Windows host. The [recording comparison](recording-check.md) uses the verified first-edition audio and second-edition manual references. The separate second-edition raw archive could not be downloaded for byte-level comparison.

## Checks added for the decision experiments

- Run `python3 -S tools/repeat.py --status` and `python3 -S tools/workbench.py benchmarks`. Confirm the precision example and common-clock bound in [Sound match](match.md). Confirm that no clock setting overwrites the full result.
- Check the [complete assignment](lineup-check.md) against the independent solver. Compare all 164 original links across the two groups and four scoring rules. In the newer group four stable whole-curve gain assignments are wrong.
- Run the roster exclusion check only on the authorized fixed references. Keep all inputs and individual scores on the analysis machine. Source rebuilding and public verification have separate commands in the [reproduction guide](reproduction.md).
