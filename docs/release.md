# Offline release checks

A checkout contains the viewer, its editable browser code, the numerical methods, the redacted outcome tables and the manuscript. The separately downloadable scorer contains the study modules, protocols, aggregate verifier, public results and synthetic tests.

The **Skyharmonic-Live.zip** package includes Sound match, the day importer and the separate flight map with live traffic, aggregate study and manuscript. The [listening guide](listen.md) covers microphone consent, sound generation and live refresh behavior. The research scorer remains separate.

## Use a distribution

Verify `SHA256SUMS` in the download folder with `shasum -a 256 -c SHA256SUMS` on macOS or `sha256sum -c SHA256SUMS` on Linux. Unpack the scorer or reproduction ZIP into a fresh directory. Enter the top-level folder and run `python3 tools/verify.py --require-day` with Python 3.12. The process reads the distributed records offline and checks the actual counts, matched comparisons, code hashes and denominators.

Use [the field protocol](protocol/field.md) for custody and enrollment. Run the synthetic rehearsal before any field study. The field tool is in `sky/study/field.py`. Never send the study vault or a private analysis package to the public app.

## Build from a checkout

Run the [reproduction checks](reproduction.md). After the numerical reports are available, rebuild the PDF, the application report and finally the viewer. Review the rendered product, run the unit tests and confirm the exact staged file inventory with `python3 tools/check_public.py`. Commit the reviewed files. Then run `python3 tools/release.py VERSION` with a new local label.

The builder writes a new `dist/VERSION` folder. The ZIP comment identifies the commit. The builder checks local Markdown links against the files included in each package. All three ZIPs are reopened and each byte compared with the committed tree. All source paths are relative to their package. Use `--preview` only when checking an explicitly incomplete release. A preview cannot substantiate a full-day result.

The GitHub Pages branch is `codex/pages`. It contains `.nojekyll`, two copies of the offline matcher (`index.html` and `Skyharmonic-Match.html`), the map (`explorer.html`) and `output/pdf/Skyharmonic.pdf`. The release builder performs no GitHub writes. The verified download links in each GitHub release point to a specific commit on `codex/downloads`. Confirm deployment against the reviewed files and check the simulation, mobile view, PDF and saved-snapshot fallback after publishing.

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
- Saved provider responses passed local ingestion and playback checks. The fresh adsb.lol request returned HTTP 403 in the release environment and the public browser could not read the response. The explorer kept the simulation available. No end-to-end live latency was measured in this check.
- Local microphone lifecycle tests use simulated devices. No new field recordings were collected. Windows launcher behaviour still needs a Windows host. The [recording comparison](recording-check.md) uses the verified first-edition audio and second-edition manual references. The separate second-edition raw archive could not be downloaded for byte-level comparison.
