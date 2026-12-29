# Work on Skyharmonic

The two HTML files run offline. No web server, map token, user account or build step is required to try them. Use the repository or the **reproduction ZIP** for development. The live app and scorer ZIPs contain different subsets.

## First check

From the project root with Python 3.12 and Node 24 installed, run

```sh
python3 tools/workbench.py doctor
python3 -S tools/workbench.py quick
```

The quick path uses the Python standard library and Node built-ins. It checks the shipped files against their sources, cross-checks the outcomes, tests the prediction split, recovers the synthetic clock relationships and validates sound generation. It needs neither original recordings nor private credentials. The doctor checks optional imports. It never installs packages.

| Goal | Command |
| --- | --- |
| Edit the recording UI, then rebuild it | `python3 -S -m sky.matcher` |
| Rebuild both self-contained apps | `python3 -S tools/workbench.py build` |
| Recompute the synthetic starter grids | `node tools/examples.cjs --write` |
| Check all synthetic starter values against fresh fits | `node tools/examples.cjs` |
| Test core signal processing only | `npm run test:quick` |
| Exercise the keyboard, model views and prediction dialog | `npm run test:ui` |
| Exercise two new simulations, including a missing source | `npm run test:scenes` |
| Rehearse the full file-picker and explorer interfaces | `python3 tools/workbench.py ui` |
| Run the standard Python, numerical and UI suites | `python3 tools/workbench.py check` |
| Run the slower exhaustive, 45-minute and simulation tests | `python3 tools/workbench.py extended` |
| Check the published prediction ledgers | `python3 -S tools/check_prediction.py` |
| Check both sets of place and time simulations | `python3 -S tools/check_pairs.py` |
| Rebuild all 24 cases and 72 controls in memory | `node tools/pairing.cjs` |
| Compare hidden pitch for the six qualifying swaps and their genuine counterparts | `node tools/swap-audit.cjs` |
| Recreate the equal-height counterexample and remove one flight | `node tools/mirror.cjs` |
| Check the two generated sound experiments and permission reset | `npm run test:studio` |
| Recalculate physics, synthetic grids and every continuous bound | `python3 -S tools/workbench.py limits` |
| Verify every projection argument from the simulated bundle | `python3 -S tools/check_projection.py` |
| Repeat the numerical proposals and verify all 480 arguments | `python3 -S tools/check_projection.py --solve` |
| Recheck simulated truth against the 17 locked covers | `node tools/cover-truth.cjs` |
| Check the extreme samples, edits and audio playback | `node tests/moments.cjs` |
| Verify the one-click swap example and sample witnesses by bisection | `node tools/precision.cjs` |
| Recount the crossed schedule distribution | `python3 -S tools/check_allocation.py` |
| Check errors against the new public ledgers | `python3 -S -m unittest tests.test_new_reports` |
| Rebuild the manuscript | `python3 manuscript/paper.py` |

Use `python` or `py -3.12` in place of `python3` on Windows as appropriate. Run all commands from the distribution root. A local Python server can also serve the explorer with `python3 -m sky --open`. It binds to loopback. Avoid serving your project root with a general-purpose file server. The `.local` folder may contain private data.

## Optional test dependencies

Install dependencies before handling private research material. The application does not use npm packages at runtime. The UI test suite uses the exact versions of happy-dom and the canvas module in `package.json`.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
npm install --ignore-scripts
.venv/bin/python tools/workbench.py doctor
.venv/bin/python tools/workbench.py check
```

An existing installation can supply the absolute module directories through `SKY_TEST_DOM` and `SKY_TEST_CANVAS`. Set both. For direct Node invocations, `PYTHON` selects the Python executable used to build temporary synthetic flight archives. The workbench sets it automatically. The file-picker check uses a four-minute timeout per operation. On an unusually busy computer, set `SKY_UI_WAIT` in milliseconds. A real replay through both UIs can use `SKY_DISK` set to the absolute local path of the complete 15 December 2026 index from [the reproduction guide](reproduction.md). The default tests use only generated locations.

## Change the right source

| Component | Entry points and invariants |
| --- | --- |
| Sound match | `web/match.html`, `web/match.css`, `web/match.js`. Use `sky/matcher.py` to assemble the single file. It denies network connections. |
| Audio and motion | `web/inference.js`, `web/scan.js`, `web/compute.js`. Units are seconds, metres, hertz and metres per second. Never feed filenames, timestamps from tags, receipt text or an answer key into the worker. |
| Prediction | `web/forecast.js`, `web/transport.js`, `web/lab.js`. Keep weather, site and clock assumptions explicit. The worker fits guard-separated sections with no middle samples or whole-pass solution. |
| Charts | `web/results.js`, `web/evidence.js`, `web/readout.js`. Tables and graphics read the same weight grid. Keep a keyboard and text route whenever a pointer action changes the interpretation. |
| Demonstrations | `web/examples.js` expands only precomputed synthetic cases. `web/simulation.js` creates the independent pair. Keep all answers on the presentation side. |
| Paired evidence | `web/evidence.js` sums samples by cell and second. `web/pairs.js` handles the map, selections and comparison. `tools/check_pairs.py` independently rebuilds the chart from the simulated weights. |
| Pitch and clock sensitivity | `web/limits.js` tests centres and `web/envelope.js` adds eight samples and an outer check. A sampled fit always needs one shared place and start. |
| Continuous search | `web/continuous.js` splits the square and time interval, and `web/cover.js` encodes the last complete set of boxes. `web/space-time.js` inspects individual witnesses. Never promote a surviving box to a fit. |
| Example controls | `web/twins.js`, `web/turn.js`, `web/phase.js`, `web/studio.js`, `web/studio-draw.js`. Only simulation seeds can read precomputed examples. The ordinary scorer is unchanged. |
| Study panels | `web/research.js` and `web/choice.js` read verified aggregates from `results/study.json`. Add the recount to `sky/study/report.py` and `tools/verify.py` before publishing a new comparison. |
| Flight map | `web/index.html`, `web/app.js`, `web/sound.js`, `web/arrival.js`, `web/style.css`. Use `python3 -S -m sky.portable` for the offline viewer. |
| Research | `sky/study`, `tools/verify.py`, `results`. The original field custody workflow remains separate. Recalculate the study report before rebuilding the flight viewer if numerical results change. |

The simulator stores sparse model weights to avoid solving millions of empty states on first load. `sky.matcher` refuses stale source hashes. Review any method change before regenerating fixtures. A failing numerical check requires a new verified replay or a documented new protocol. Editing expected results to silence a discrepancy would invalidate the comparison.

### Rebuilding a study

Use the [reproduction guide](reproduction.md) for input checks and run labels. Build the report with `python -m sky.study.report`, then use `python -S tools/workbench.py build` followed by `python manuscript/paper.py`. Test the application with real flight data by setting `SKY_DISK` to an existing local day index for the interface suite. The test generates its own virtual sound. No private recording is needed. To check time navigation across saved snapshots, `SKY_SNAPSHOTS` must refer to a two-frame index made from the separately staged public provider replies.

`web/assets/precision.json` and the other numerical examples are generated, hash-bound assets. If an input changes, build revised assets in a fresh scratch copy with the same source layout and no previous output file. Use `node tools/precision.cjs --write` for the swap case, after the new solver agrees with the study ledger. Inspect any changed measurements before replacing an earlier result.

## Before publishing

Keep all working media and databases under `.local`. Review `git diff --cached --stat`, run `python3 -S tools/check_public.py` and follow the [release checklist](release.md). Public outputs include anonymous outcomes, source hashes, simulated cases and aggregated scores. Do not send recordings or coordinates to an external debugging service. The app needs no model calls.
