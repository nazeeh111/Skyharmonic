# Offline release checks

A checkout contains the viewer, its editable browser code, the numerical methods, the redacted outcome tables and the manuscript. The separately downloadable scorer contains the study modules, protocols, aggregate verifier, public results and synthetic tests.

The **Skyharmonic-Live.zip** package includes Sound match, the day importer and the separate flight map with live traffic, aggregate study and manuscript. The [listening guide](listen.md) covers microphone consent, sound generation and live refresh behavior. The research scorer remains separate.

## Use a distribution

Verify `SHA256SUMS` in the download folder with `shasum -a 256 -c SHA256SUMS` on macOS or `sha256sum -c SHA256SUMS` on Linux. Unpack the scorer or reproduction ZIP into a fresh directory. Enter the top-level folder and run `python3 tools/verify.py --require-day` with Python 3.12. The process reads the distributed records offline and checks the actual counts, matched comparisons, code hashes and denominators.

Use [the field protocol](protocol/field.md) for custody and enrollment. Run the synthetic rehearsal before any field study. The field tool is in `sky/study/field.py`. Never send the study vault or a private analysis package to the public app.

## Build from a checkout

Run the [reproduction checks](reproduction.md). After the numerical reports are available, rebuild the PDF, the application report and finally the viewer. Review the rendered product, run the unit tests and confirm the exact staged file inventory with `python3 tools/check_public.py`. Commit the reviewed files. Then run `python3 tools/release.py VERSION` with a new local label.

The builder writes a new `dist/VERSION` folder. The ZIP comment identifies the commit. All three ZIPs are reopened and each byte compared with the committed tree. All source paths are relative to their package. Use `--preview` only when checking an explicitly incomplete release. A preview cannot substantiate a full-day result.

The GitHub Pages branch is `codex/pages`. It contains `.nojekyll`, two copies of the offline matcher (`index.html` and `Skyharmonic-Match.html`), the map (`explorer.html`) and `output/pdf/Skyharmonic.pdf`. The release builder performs no GitHub writes. The verified download links in each GitHub release point to a specific commit on `codex/downloads`. Confirm deployment against the reviewed files and check the simulation, mobile view, PDF and saved-snapshot fallback after publishing.
