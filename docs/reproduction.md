# Reproduction

The map and archive index use Python 3.12 standard library code. The numerical suite uses NumPy and SciPy. Vector reconstruction uses pypdf. The document build uses ReportLab. The working directory for all commands is the repository root.

## Check the benchmark tables first

[Open the public benchmarks](https://github.com/nazeeh111/Skyharmonic/blob/main/BENCHMARKS.md). For a quick numerical check use the scorer or the reproduction package. These commands need no raw recordings, coordinates, keys or network connection.

```sh
python3 -S tools/verify.py --require-day
python3 -S tools/check_tournament.py
python3 -S tools/check_performance.py
python3 -S tools/check_refinement.py
python3 -S tools/check_turning.py
python3 -S tools/check_unheard.py
python3 -S tools/check_specificity.py
python3 -S tools/check_reach.py
python3 -S tools/check_roster.py
python3 -S tools/check_reference.py
node tests/reach.cjs
node tests/reference.cjs
node tests/lineup.cjs
node tests/interval.cjs
node tests/specificity.cjs
node tests/search.cjs
node tests/refinement.cjs
node tests/turning.cjs
node tests/unheard.cjs
```

In a **reproduction ZIP or checkout**, `python3 -S tools/benchmark_report.py --check` reconstructs the Markdown and SVG and compares them with the shipped files in memory. The benchmark uses fixed public inputs. Use `--write` only when deliberately refreshing those reports. The [measured performance](runtime-check.md) separates archive search, opening the directory, reading a region, cached replay and numerical fitting. `node tools/benchmark.cjs` runs the synthetic workload. Append the full path to the checked December 15 .sky file for the archive workload. Never commit local inputs or replace a published timing observation with the current machine's result.

## Resume an interrupted experiment

Run `python3 -S tools/repeat.py --status` to check saved summaries and list unfinished groups. Run `python3 -S tools/repeat.py` to compute everything. The command copies only the numerical inputs named by each protocol into a separate directory under `.local/replay`. An existing summary must match the published bytes. Predictions are fixed before grading. Pick one group to limit a run.

| Group | Computation |
| --- | --- |
| `straight` | Rebuild the 48 straight-flight pairs and whole-pass predictions |
| `curved` | Rebuild 24 turning flights and their controls |
| `exchanges` | Cross all predictions and sounds in the discovery set |
| `new-exchanges` | Repeat with the new set |
| `precision` | Compare each of 24 triples under nine conditions |
| `clocks` | Test 48 more triples, two channels and three possible clock labels |
| `tolerance` | Rebuild 64 triples with a new channel, five comparisons per session and a joint bound on timing and omissions |

For example, `python3 -S tools/repeat.py precision` can take time. Repeat that command after an interruption. The tool checks the stored inputs and verified completion before reusing any summary. A new input fingerprint, Node version or CPU architecture selects a different directory. Never merge runs across environments. A corrupt file stops the run and is left untouched. In the full repository, `python3 -S tools/workbench.py resume` also checks the rendered benchmark pages. For an independent cold replay use `python3 -S tools/workbench.py replay` instead. Neither action downloads real inputs.

Use `python3 tools/check_lineup.py` with the numerical packages to verify every [artificial assignment](lineup-check.md) by directly solving the exclusions. The separate command `python3 tools/check_roster_raw.py` requires the checked recordings and fixed public reference trajectories. It reruns all clock rounds and re-solves the [missing-flight tests](roster-check.md). It never searches for an unknown site.

## Reproduce the combined clock and omission check

Use the reproduction or scorer package for all the commands below. Run `python3 -S tools/check_tolerance.py` to verify the decision records and recompute the counts. Run `node tests/tolerance.cjs` to independently check the 52 teaching values, 18 small cases and all 13 clock bounds. The reference calculation uses Python integers after reconstructing the stored weights. Set `PYTHON` to a Python 3.12 executable if needed. `node tools/check_nominal.cjs` rebuilds all 408 decisions in the two earlier studies and compares the new optima at zero bias. It can resume from checked records under `.local/nominal`.

The full `python3 -S tools/repeat.py tolerance` replay starts at generated waveforms. It stores local per-session decisions before it checks the original commitment and compares with the generated answers. A new local lock can be made with `node tools/tolerance.cjs --lock` in a fresh checkout. Use `--resume` for an interrupted lock. Only after all predictions are sealed, run `node tools/tolerance.cjs --score DIGEST` with the printed 64-character digest. Keep the decision folder intact. The [case ledger](tolerance-check.md) includes outcomes for every refusal and invalid control.

### Independently check the tied answers

The [time-window follow-up](time-options-check.md) came after the original comparison. Use `python3 -S tools/check_time_options.py` for the anonymous counts. With Node installed, `python3 -S tools/check_clock_loss.py` verifies the exact maxima, time exclusions and actual joint witnesses for the supported cases. The certificate contains sparse integer weights for the simulations. The short path never synthesizes a waveform. Use `node tests/time-options.cjs` for the separate continuous-clock profile tests. To rebuild both from generated input, run `node tools/time-options.cjs` and `python3 -S tools/check_clock_loss.py --rebuild`.

## Rebuild the original controls

For a full simulated replay, run the following in order. The first two commands synthesize, solve and score every case and control against the recorded prediction commitments. The third rebuilds the cached synthetic examples and verifies their exact values. The first script takes much longer than a public recount.

```sh
node tools/refinement.cjs
node tools/turning.cjs
node tools/turning-examples.cjs
node tools/unheard.cjs
node tools/specificity.cjs
```

The fourth command also reconstructs the original position and clock commitments while fixing every held-pass forecast without the second waveform. The last command locks all complete curves in each group before scoring the crossed assignments. These runs can take hours. Use [the forecast ledger](unheard-check.md) and [all assignments](specificity-check.md) for the stored evidence.

Read the [two straight-flight conditions](refinement-check.md), the [independent curved-flight experiment](turning-check.md) and the [withheld-pass design](unheard-design.md). The recorded seals separate stages within a local deterministic experiment. A field study would require independent custody. The comparison application keeps no real user files in its example table.

## Reproduce the 4.0 experiments

The [scorer](https://github.com/nazeeh111/Skyharmonic/releases/latest) and the complete source archive both include the anonymous ledgers and the programs to check them. Use `python3 -S tools/verify.py --require-day` from either package. Run `python3 -S -m unittest tests.test_new_reports` to exercise specific failure cases. Work in a fresh distribution so an old manifest or a modified simulation cannot silently replace an input. The smaller Live package is for using the apps.

**Fully generated checks** require only Node 24. The first three commands are quick. The exhaustive checks can take substantially longer. They do not require media or a network connection.

```sh
node tests/geometry.cjs
node tests/thresholds.cjs
node tests/continuous.cjs
node tests/disc.cjs
node tests/geometry.cjs --measured
node tests/turn.cjs
node tests/envelope.cjs --full
node tools/limits.cjs --examples
node tools/twin-grids.cjs
node tools/enclosure-examples.cjs
node tools/limits.cjs
node tools/enclosure.cjs
node tools/precision.cjs
node tools/continuous.cjs --check-samples
node tools/radius.cjs
```

The [analytic argument](geometry.md) specifies the physical assumptions. [Lean build instructions](../proof/README.md) cover the algebraic parts and the numerical counterexample. The continuous experiment has a distinct clock domain and tests every returned cover against the earlier grid. The [finite radius audit](radius-check.md) recomputes all surviving boxes and all compatible samples, checks the time-labeled set digests, then verifies the support geometry with integers. No private clip or station is an input. The full source distribution also provides `python3 -S tools/workbench.py limits`.

**Independent generated proofs** use no external recordings. The [case-by-case report](projection-check.md) explains the difference between an initial unresolved search and a checked exclusion. Start with these offline commands. The arithmetic checker reads the compact simulation bundle included in the scorer. Both optional replays rebuild signals with Node and can be slow.

```sh
python3 -S tools/check_projection.py
python3 -S -m unittest tests.test_projection
python3 -S tools/check_covers.py
node tools/cover-truth.cjs
python3 -S tools/check_projection.py --inputs
python3 -S tools/check_projection.py --solve
```

**Fixed-reference replay** needs the checked first-edition audio, the second-edition tables and figures, the AircraftWitness checksums, the pinned Python requirements and Node. Follow the staging steps below first. Run offline, with the local Python environment active.

```sh
python -m sky.study.waveforms --check
python -m sky.study.prediction
python -m sky.study.allowance
python -m sky.study.learning
python -m sky.study.spectrum
python -m sky.study.tournament
```

Each command compares a new calculation with the public record. The [clock sweep](tournament-check.md) recomputes three sets of ranks from fixed reference recordings, checks previously sampled contests and counts every rival set. It holds receiver locations fixed. The 40 reference positions remain fixed. All 512 partitions, time perturbations, no-match controls and days reuse the same signals. A held-out day is a split for fitting. It cannot turn previously examined recordings into a prospective test.

**Chronological replay** uses the separate December 15 traffic day. Run `python -m sky.study.background day-1 --index .local/data/2026-12-15.sqlite` as described below, once only, in a fresh study tree. From the same root, use the following commands. Choose a new label if an earlier calculation has already used yours.

```sh
python -m sky.study.choice choices-1 --stream day-1
python -m sky.study.choice_profiles choices-1 --pin ANSWER_SEAL
python -m sky.study.allocation sites-1 --stream day-1
```

Substitute the 64-character answer seal from the first command. Keep it locally, separately from the run folder. The first command verifies all non-timing fields in 1,536 records and 96 hindsight comparisons. Its paired scores use the same inspections. The second reconstructs rank counts and the third repeats all 128 virtual combinations including the original 32. A separate integer calculation verifies the distribution across balanced schedules. Public rank counts alone suffice to recalculate matched areas. The replay commands have no field-data option. Never publish the private run folders, intermediate probability maps, sealed positions or forecasts.

## Sound match

The [place and time experiment](pair-check.md) uses 24 generated pairs and three controls for each. From the source, reproduction or scorer folder, use `python3 -S tools/check_pairs.py` to check the saved rows. Run `node tools/pairing.cjs` to rebuild the signals, fit the tracks, compare both orderings, and verify every result in memory. The optional `--candidate` mode saves new files under `.local/pairs-v31`. Use `--resume` for an interrupted candidate run. Source hashes must still match. The program never replaces the distributed outcomes.

The 3.0 checks use the same public reference signals and add no field data. Run `python3 -S tools/check_prediction.py` in the source or scorer package to recompute [ordered and joint timing outcomes](clock-check.md), [hidden sound controls](prediction-check.md), source hashes and day sensitivity. Run `python3 -S tools/check_scenes.py` for the [simulator](simulation-check.md). For source editing and test commands see the developer guide in the complete checkout.


Open `Skyharmonic-Match.html` for the self-contained audio app. The example contains synthetic tones and flights only. Follow the [recording guide](match.md) for data limits and tests. The archive experiments are separate from private field scoring.

- [Pitch extraction](recording-check.md) has a public count check, `python3 -S tools/recording_check.py`. With the pinned waveform data, repeat the numerical comparison offline using `python3 tools/recording_check.py --replay`.
- [Window timing](traffic-check.md) uses the complete local day index and generates its own waveforms. The app and experiment use the same browser solver. The `--scan`, `--transfer` and `--audit` modes test automatic selection, new examples and the point at which each comparison stopped. No unknown listener is sought in published recordings.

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

Run `python3 -m sky.live --airport JFK --output .local/data/check.sqlite` to fetch once and reject a stale reply. The server fetches on demand when you press **Get live traffic**. Turn off the 20-second auto-update option first if you want only one sample. [Live and sound controls](listen.md) describe the two sound modes and the launcher. On a static site a browser can deny cross-origin access. Choose the airport in **Live**, open the provider link, save the JSON locally and select it through **Choose snapshot files**. To replay a sequence directly on Pages or in the downloaded HTML, choose multiple files for the same airport in one selection. The viewer sorts up to 60 replies within 24 hours and rejects conflicting reports. Each file can be up to 12 MiB, with a 48 MiB total limit. Use the response selector to inspect the provider’s original clock. The temporary timeline disappears on reload.

For a portable file, run `python3 -m sky.live .local/sources/hub01.json .local/sources/hub02.json --output .local/data/replies.sky` using your own local response paths and an unused output name. Open that file directly in the viewer. The arrows step through actual replies. **What changed?** compares the timestamps on matching track segments across adjacent replies. An older position in a later reply is preserved.

To keep a local index across launches, use `python3 -m sky.live .local/sources/hub01.json .local/sources/hub02.json --output .local/data/captures.sqlite` with your own local file names and run `python3 -m sky`. In the saved collection choose an original response from the selector under the map title. The **Reported** badge identifies the last observation actually present in that reply. Its UTC and age come from the provider. Empty responses stay empty. Dragging the timeline between replies uses ordinary track support. Reports more than 45 seconds apart cannot create a continuous path. Use `python3 -m sky --open` to open the local viewer automatically. Keep these source files and all indexes out of the release.

## Retrieve the public inputs

Run this stage before disconnecting. The [provider notes](data.md) specify licenses and sources. The study does not take a private upload or query live traffic.

```sh
.venv/bin/python tools/prepare.py aircraftwitness
.venv/bin/python tools/prepare.py zenodo --table-only
.venv/bin/python tools/prepare.py figures
.venv/bin/python tools/prepare.py subset
.venv/bin/python tools/prepare.py waveforms
```

If a checked-out copy of the pinned AircraftWitness revision is already available, use `tools/prepare.py aircraftwitness --from-dir PATH`. The script verifies all eleven required files, including the KML digest table.

### Keep the archive editions separate

- **Publisher’s measurements.** `zenodo --table-only` stages the version 2 README and final results table. If the files are already local, use `tools/prepare.py zenodo --table-only --from-dir PATH`. Version 2 supplies the clock of the first WAV sample and the fixed, publisher-supplied references. The procedure never searches for a recording site.
- **Earlier 12-case comparison.** `subset` stages the credited research subset for reproducing the initial 12-curve test and the figure validation. That comparison uses one paired WAV. Keep the version 2 raw ZIP outside this installation for this step. With that file present, the older `sky.study.pathak` automatically uses a different input set. Never add these cases to the larger cohort as independent observations.
- **Complete waveform comparison.** `waveforms` retrieves the four version 1 research ZIPs from [Zenodo 23424278](https://doi.org/10.5281/zenodo.23424278). Run `tools/prepare.py waveforms --mirror` for the [pinned research copy](https://github.com/Kumaryan12/soundleak/tree/92e0ee250453f28608a0a66b6e1dba2448d6e4eb/data/real/pathak) used here. Use `--from-dir PATH` for an existing directory containing the original ZIP basenames. Rerun a partial remote transfer to resume. [Archive records and checksums](waveform-sources.json) identify the exact sizes, original MD5s and SHA256s. The code reads verified triples in memory, without unpacking files into the project tree.
- **Anonymous detection check.** Obtain the twelve original WAV examples from [Tesselate’s Doppler Lab](https://tesselate.ca/doppler/), save as Sample-01.wav through Sample-12.wav in a private directory and run `tools/prepare.py anonymous --from-dir PATH`. A set digest is required. There is no sample-to-flight join. This exercise overlaps the original research collection.

Run `python -m sky.study.waveforms --validate-only` offline to check all 40 track hashes against AircraftWitness, require 40 distinct PCM streams and compare 14,349 measured CSV entries to the plotted points in version 2. The [direct comparison](waveform-design.md) then processes only the pinned research data. Keep all signals and individual trajectories local. For an optional second-edition audit in a separate copy, stage the complete raw ZIP with `tools/prepare.py zenodo`, then use `python -m sky.study.waveforms --verify-v2` to compare PCM, format and track identity. That check prints a receipt without replacing the published run. It was unavailable here.

The separate [figure comparison](figure-design.md) uses the publisher’s two vector documents, `frequency_vs_time_40_cases.pdf` and `results_for_all40_flights.pdf`. The Zenodo record has a Preview and Download option for each. For an existing local copy use `python3 tools/prepare.py figures --from-dir PATH`. Both MD5 checks must pass. Local geometric paths and numerical series are processed in memory. The output retains comparison statistics. The 40 plotted curves include the 12 cases with original files.

The [timing comparison](event-design.md) gives every informed rule the same sound arrival estimate, draws disjoint donors for the corrupted features and reruns the five-way ranking under two clock assumptions. Its per-profile and per-day counts are in [event.json](../results/event.json). The 512 partitions reuse 40 passages. They do not create independent trials.

## Compute offline

Use `python3 -m sky.study.prediction` from the source or scorer distribution to repeat both the ordered and withheld comparisons from the checked private research inputs. It requires the same virtual environment, Node 24 and the prepared waveform study inputs below. The procedure sends mono samples and relative motion ratios into a local child process. No user media arguments or network services are involved. It verifies all 80 decision records, including controls. To recompute the simulated aircraft cases without those input files, run `node tools/scenes.cjs`.


For a read-only numerical comparison after preparing the pinned AircraftWitness outcomes, first-edition subset, second-edition tables and figure files, use `.venv/bin/python tools/recheck.py`. This compares the released outcome counts, the earlier fixed-reference comparison, fitted curves, reconstructed track comparisons and event-clock results with the stored reports. It skips only the machine-specific CPU reading in the subset comparison. The later waveform selector has its own replay under Sound match above.

Disconnect before processing. The modules block Python socket creation and name resolution as an additional precaution. This is not an operating-system security boundary.

```sh
.venv/bin/python -m sky.study.witness
.venv/bin/python -m sky.study.pathak
.venv/bin/python -m sky.study.figure_tracks
.venv/bin/python -m sky.study.event
.venv/bin/python -m sky.study.waveforms
.venv/bin/python -m sky.study.anonymous
.venv/bin/python -m sky.study.simulate reproduction-1
.venv/bin/python -m sky.study.profiles reproduction-1 --pin DIGEST
.venv/bin/python -m sky.study.report
.venv/bin/python -m sky.portable
```

The simulation seals its plan, predictions and surfaces before evaluating. The run name must be unused. Substitute the exact 64-character value printed by the previous command for `DIGEST` and keep it outside the results directory. Rerun scoring with `python -m sky.study.simulate reproduction-1 --verify DIGEST`. Execution times depend on machine load. The 12 development and 20 check simulations exercise workload and budget accounting. Anyone with the seed can recreate the virtual sites, so these are not blinded field data.

The profiles command discards all spatial information. For each synthetic probability surface it keeps the rank of the truth cell and counts of grid cells included just below and above each candidate boundary. This allows `tools/verify.py` to recalculate every empirical matched-coverage area, forced abstention count, wait and median CPU value directly from the distributed files.

Compare [the ledger](../results/ledger.csv) against [all 1,083 policy and control outcomes](../results/trials.json). The 25 occupied UTC windows, 12 virtual development sessions and 20 virtual checks each have 19 variants. The other 263 bins of the nine-day reference interval have no archived clip. An empty bin is not a quiet recording. If processing the background stream, prepare the full index from [the main instructions](../README.md), then run `python -m sky.study.background day-1 --index .local/data/2026-12-15.sqlite`. That control uses measured traffic and simulated sound. Both forecast horizons reuse the same 32 windows. The study prints a traffic lock before assigning virtual listeners. Keep the lock from your run. It includes local index metadata and can differ between builds.

Run `python -m sky.study.failure day-1 --pin TRAFFIC_LOCK` with the lock from the preceding command. This post-score diagnostic reruns the all-pass answer in window G20 and checks its entire probability surface against a reconstruction using only the accepted observations. It then removes injected errors, replaces motion with the forecast model and tests both changes together. It never feeds a correction back into the evaluation. See [the diagnostic](../results/failure.json).

The app’s report contains only redacted counts and simulations. A redacted interpretation preview is available through `python -m sky.interpret`. It has no network side effect. The optional `--approve` flag sends the exact previewed JSON to the OpenAI Responses API only when its digest matches. Use only with authorization, with the process environment configured. No keys are read from files. The request disables response storage. [Provider data controls](https://developers.openai.com/api/docs/guides/your-data) still apply. No generative model contributes to the measurements, answers or scores. The experimental statistical fits run locally.

For the prospective, separately custodied field workflow, see [the protocol](protocol/field.md). Do not place consent forms, GPS keys, voice recordings, raw flight logs or private analysis outputs in version control.

### Confirm archive coverage and actual seeks

After indexing the full day, these checks compare four regional windows, including one crossing the date line. They check aircraft searches, track reconstruction, inter-report midpoints, gaps, SQLite query plans, browser byte ranges and a deliberately invalid directory digest. No individual identifiers are printed.

```sh
node tests/disk.cjs .local/data/2026-12-15.sky > .local/disk.json
python3 tools/benchmark.py .local/data/2026-12-15.sqlite --require-day --disk-json .local/disk.json
```

For material you fetched locally, append one `--snapshot PATH` per saved reply. Age in this test uses file modification time and can include substantial human delay. Byte counts are deterministic for the same input file. Wall times are sensitive to caching and other system load.
