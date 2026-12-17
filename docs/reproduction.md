# Reproduction

The map and archive index use Python 3.12 standard library code. The numerical suite uses NumPy and SciPy. Vector reconstruction uses pypdf. The document build uses ReportLab. The working directory for all commands is the repository root.

## Offline first use

Open the self-contained HTML directly or serve the project locally with `python3 -m sky`. The default example is simulated. If a verified date index exists in `.local/data`, the Python app prefers it. Files selected in the viewer are read by its local File API.

Use `python3 tools/verify.py` for a standard-library check of the release. It recomputes aggregate errors and resource counts from the scored outcomes, checks the variant grid, opportunity budget, matched counts and plan hashes, and reconciles the abbreviated ledger. A successful check establishes internal consistency. Reproduction from the original licensed inputs is a separate step.

```sh
python3 -m unittest -v tests.test_traffic
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m unittest discover -s tests -v
```

Use Python 3.12 on macOS or Linux. Optional interaction checks require Node 22+ and the developer dependencies in package.json. With them installed, run `npm test` and `node tests/disk.cjs PATH.sky`. These checks use a DOM implementation, a native canvas renderer and local byte ranges. They are distinct from a deployed browser test. The HTTP test exercises the real handler using a socket pair.

### Inspect a live response

Run `python3 -m sky.live --airport JFK --output .local/data/check.sqlite` to fetch once and reject a stale reply. The server also fetches on demand when you press **Get live traffic**. On a static site a browser can deny cross-origin access. Choose the airport in **Live**, open the provider link, save the JSON locally and select it through **Choose snapshot file**. To replay multiple saved responses, use `python3 -m sky.live .local/sources/hub01.json .local/sources/hub02.json --output .local/data/captures.sqlite` with your own local file names and run `python3 -m sky`. In the saved collection choose an original response from the selector under the map title. The **Reported** badge identifies the last observation actually present in that reply. Its UTC and age come from the provider. Empty responses stay empty. Dragging the timeline between replies uses ordinary track support. Reports more than 45 seconds apart cannot create a continuous path. Use `python3 -m sky --open` to open the local viewer automatically. Keep these source files and all indexes out of the release.

## Retrieve the public inputs

Run this stage before disconnecting. The [provider notes](data.md) specify licenses and sources. The study does not take a private upload or query live traffic.

```sh
.venv/bin/python tools/prepare.py aircraftwitness
.venv/bin/python tools/prepare.py zenodo --table-only
.venv/bin/python tools/prepare.py figures
.venv/bin/python tools/prepare.py subset
```

If a checked-out copy of the pinned AircraftWitness revision is already available, use `tools/prepare.py aircraftwitness --from-dir PATH`. The script verifies all eleven required files, including the KML digest table.

For the exact fixed-reference experiment, use the credited subset, not the entire raw archive. The release includes neither input. If downloading is unavailable, place the publisher's README.txt and final_results_40_cases.csv in a local folder, then run `tools/prepare.py zenodo --table-only --from-dir PATH` with the same Python interpreter. Input digests are checked. The subset archive contributes KML and measured frequency tables, each linked to a case by the KML digest in the benchmark. The independent anonymous detector diagnostic uses the twelve original WAV examples from [Tesselate’s Doppler Lab](https://tesselate.ca/doppler/), loaded one at a time. Save as Sample-01.wav through Sample-12.wav in a private directory and run `tools/prepare.py anonymous --from-dir PATH`. The helper checks a collection digest before copying anything. No sample-to-flight join is performed.

If the version 2 raw archive is available, `tools/prepare.py zenodo` also retrieves the complete ZIP. Running the forward experiment with that ZIP present requests a distinct 40-waveform extension. Do not pool that extension with the 12-curve run. The original-file results use the 40-row table, 12 frequency CSVs, one paired WAV and a 12-clip anonymous signal test. These denominators overlap.

The separate [figure comparison](figure-design.md) uses the publisher’s two vector documents, `frequency_vs_time_40_cases.pdf` and `results_for_all40_flights.pdf`. The Zenodo record has a Preview and Download option for each. For an existing local copy use `python3 tools/prepare.py figures --from-dir PATH`. Both MD5 checks must pass. Local geometric paths and numerical series are processed in memory. The output retains comparison statistics. The 40 plotted curves include the 12 cases with original files.

The [timing comparison](event-design.md) gives every informed rule the same sound arrival estimate, draws disjoint donors for the corrupted features and reruns the five-way ranking under two clock assumptions. Its per-profile and per-day counts are in [event.json](../results/event.json). The 512 partitions reuse 40 passages. They do not create independent trials.

## Compute offline

Disconnect before processing. The modules block Python socket creation and name resolution as an additional precaution. This is not an operating-system security boundary.

```sh
.venv/bin/python -m sky.study.witness
.venv/bin/python -m sky.study.pathak
.venv/bin/python -m sky.study.figure_tracks
.venv/bin/python -m sky.study.event
.venv/bin/python -m sky.study.anonymous
.venv/bin/python -m sky.study.simulate reproduction-1
.venv/bin/python -m sky.study.profiles reproduction-1 --pin DIGEST
.venv/bin/python -m sky.study.report
.venv/bin/python -m sky.portable
```

The simulation seals its plan, predictions and surfaces before evaluating. The run name must be unused. Substitute the exact 64-character value printed by the previous command for `DIGEST` and keep it outside the results directory. Rerun scoring with `python -m sky.study.simulate reproduction-1 --verify DIGEST`. Execution times depend on machine load. The 12 development and 20 check simulations exercise workload and budget accounting. Anyone with the seed can recreate the virtual sites, so these are not blinded field data.

The profiles command discards all spatial information. For each synthetic probability surface it keeps the rank of the truth cell and counts of grid cells included just below and above each candidate boundary. This allows `tools/verify.py` to recalculate every empirical matched-coverage area, forced abstention count, wait and median CPU value directly from the distributed files.

Compare [the ledger](../results/ledger.csv) against [all 1,083 policy and control outcomes](../results/trials.json). The 25 occupied UTC windows, 12 virtual development sessions and 20 virtual checks each have 19 variants. The other 263 bins of the nine-day reference interval have no archived clip. An empty bin is not a quiet recording. If processing the background stream, prepare the full index from [the main instructions](../README.md), then run `python -m sky.study.background day-1 --index .local/data/2026-12-15.sqlite`. That control uses measured traffic and simulated sound.

The app's report contains only published counts and simulations. A redacted interpretation preview is available through `python -m sky.interpret`. It has no network side effect. The optional `--approve` flag sends the exact previewed JSON to the OpenAI Responses API only when its digest matches. Use only with authorization, with the process environment configured. No keys are read from files. The request disables response storage. [Provider data controls](https://developers.openai.com/api/docs/guides/your-data) still apply. No model contributes to any measurement, answer or score.

For the prospective, separately custodied field workflow, see [the protocol](protocol/field.md). Do not place consent forms, GPS keys, voice recordings, raw flight logs or private analysis outputs in version control.

### Confirm archive coverage and actual seeks

After indexing the full day, these checks compare four regional windows, including one crossing the date line. They check aircraft searches, track reconstruction, inter-report midpoints, gaps, SQLite query plans, browser byte ranges and a deliberately invalid directory digest. No individual identifiers are printed.

```sh
node tests/disk.cjs .local/data/2026-12-15.sky > .local/disk.json
python3 tools/benchmark.py .local/data/2026-12-15.sqlite --require-day --disk-json .local/disk.json
```

For material you fetched locally, append one `--snapshot PATH` per saved reply. Age in this test uses file modification time and can include substantial human delay. Byte counts are deterministic for the same input file. Wall times are sensitive to caching and other system load.
