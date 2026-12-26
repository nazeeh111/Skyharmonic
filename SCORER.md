# Skyharmonic offline scorer

For the flight and clock experiment, read the [ordered comparison](docs/clock-check.md), [missing sound check](docs/prediction-check.md) and [simulation outcomes](docs/simulation-check.md). The [place and time check](docs/pair-check.md) also runs entirely on generated signals. Use `python3 -S tools/check_pairs.py` to recount the decisions or `node tools/pairing.cjs` for a full replay. Run `node tools/mirror.cjs` to check the equal-height alternatives and `node tools/swap-audit.cjs` for the six qualifying swaps. The short checks need only Python. The raw replays also use Node 24.


Start in the folder containing this distribution’s `sky`, `results`, `tests` and `tools` directories. You can check the shipped, already-scored results with Python 3.12 alone.

```sh
python3 tools/verify.py --show virtual
```

This reconstructs answer counts, inspection budgets, precision, matched areas, waits and computation from the anonymous records. The error table covers simulated listeners only. [Run from original data](docs/reproduction.md) to check published numerical inputs separately.

The [recording check](docs/recording-check.md) and [virtual timing controls](docs/traffic-check.md) cover Sound match separately. The scripts for those experiments require Node 24 to replay. Neither reads a private enrollment vault.

For the prospective study, install the pinned packages in a local virtual environment, disconnect, then run the synthetic rehearsal.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m unittest -v tests.test_field tests.test_figures tests.test_study tests.test_waveforms tests.test_match_reports tests.test_prediction tests.test_scenes tests.test_pairs
.venv/bin/python -m sky.study.field --help
```

The workflow has three stages. Register a consented, stationary-site plan in advance. Lock every decision before releasing GPS. Score only after the custodian verifies the external commitments. See the [protocol](docs/protocol/field.md) and [custodian’s file guide](docs/protocol/intake.md). A local checksum alone cannot establish consent or prove independent custody.

No eligible field recordings are included. Do not supply unknown-origin media, share the private study vault or investigate another person’s location. The study code does not need an API key. The [complete repository](https://github.com/nazeeh111/Skyharmonic) contains the explorer and manuscript.
