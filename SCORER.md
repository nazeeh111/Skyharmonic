# Skyharmonic offline scorer

Start with `python3 -S tools/verify.py --require-day` for a full public recount. Use `python3 -S tools/repeat.py --status` with Node 24 to check progress on the optional numerical replays. No recordings, coordinates, third-party packages or API keys are required.

| Question | Results | Recount |
| --- | --- | --- |
| How much weight can one answer cover? | [Three-pass decisions](docs/reach-check.md) | `python3 -S tools/check_reach.py` |
| Can a shared clock fault escape detection? | [Altered audio](docs/reference-check.md) | `python3 -S tools/check_reference.py` |
| Can a forced association be wrong? | [Missing flight](docs/roster-check.md) | `python3 -S tools/check_roster.py` |
| What happens when the full set competes? | [Alternative links](docs/lineup-check.md) | `node tests/lineup.cjs` |
| Does a different clock draw change the result? | [All clock shifts](docs/tournament-check.md) | `python3 -S tools/check_tournament.py` |
| What does the local fit change? | [All 48 straight pairs](docs/refinement-check.md) | `python3 -S tools/check_refinement.py` |
| Do the adjustments survive turns and altitude changes? | [24 new pairs](docs/turning-check.md) | `python3 -S tools/check_turning.py` |
| How fast is the indexed search? | [Two timed runs](docs/runtime-check.md) | `python3 -S tools/check_performance.py` |
| Does a withheld pass favour the correct sound? | [Pitch change and clock disagreement](docs/unheard-check.md) | `python3 -S tools/check_unheard.py` |
| Can two forecasts be paired with their sounds? | [All assignments](docs/specificity-check.md) | `python3 -S tools/check_specificity.py` |
| How much variation permits a second start? | [40 supplied references](docs/allowance-check.md) | `python3 -S tools/check_allowance.py` |
| Do the learned rules recognize missing paths? | [Held-out days](docs/learning-check.md) | `python3 -S tools/check_evidence.py` |
| Does the spectrum beyond one tone help? | [Paired gains and losses](docs/spectrum-check.md) | `python3 -S tools/check_spectrum.py` |
| How many possibilities did the grid miss? | [Nine positions per cell](docs/limits-check.md) | `python3 -S tools/check_enclosure.py` |
| Can one answer cover all remaining fits? | [Continuous position and time](docs/continuous-check.md) | `python3 -S tools/check_continuous.py` |
| What happened in the 12 open cases? | [All projection proofs](docs/projection-check.md) | `python3 -S tools/check_projection.py` |
| Did the proposed covers contain the virtual recorder? | [Compare after locking](docs/cover-truth-design.md) | `python3 -S tools/check_covers.py` |
| Do the finite covers agree with exact geometry? | [Disc checks](docs/radius-check.md) | `python3 -S tools/check_radius.py` |
| Which inspections were possible? | [Chronological replay and ceilings](docs/choice-check.md) | `python3 -S tools/check_choice.py` |
| How much depends on assigning windows to sites? | [Four virtual sites](docs/allocation-check.md) | `python3 -S tools/check_allocation.py` |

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
.venv/bin/python -m unittest -v tests.test_field tests.test_figures tests.test_study tests.test_waveforms tests.test_match_reports tests.test_prediction tests.test_scenes tests.test_pairs tests.test_new_reports tests.test_allowance tests.test_learning tests.test_choice tests.test_spectrum tests.test_allocation
.venv/bin/python -m sky.study.field --help
```

The workflow has three stages. Register a consented, stationary-site plan in advance. Lock every decision before releasing GPS. Score only after the custodian verifies the external commitments. See the [protocol](docs/protocol/field.md) and [custodian’s file guide](docs/protocol/intake.md). A local checksum alone cannot establish consent or prove independent custody.

No eligible field recordings are included. Do not supply unknown-origin media, share the private study vault or investigate another person’s location. The study code does not need an API key. The [complete repository](https://github.com/nazeeh111/Skyharmonic) contains the explorer and manuscript.

## One answer under two errors

Run `python3 -S tools/check_tolerance.py` for the 320 decisions and `node tests/tolerance.cjs` for the independent clock and geometry checks. Run `python3 -S tools/repeat.py tolerance` for new synthesis using the sealed inputs. A replay can be resumed by repeating the command. The [results](docs/tolerance-check.md) explain why maximizing retained weight cannot by itself replace a supported point. `node tools/check_nominal.cjs` compares the new solver at zero bias with all 408 earlier decisions. These tests use generated audio. They need no recording or enrollment data.

Use `python3 -S tools/check_clock_loss.py` with Node installed for the [integer tie check](docs/time-options-check.md). It checks the best possible outcome under any choice among equally scoring starts, without resynthesizing the audio. The follow-up is exploratory.
