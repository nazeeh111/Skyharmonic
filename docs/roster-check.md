# When a catalogue forces a wrong match

[Assignment exercise](https://nazeeh111.github.io/Skyharmonic/explorer.html#lineup) · [Fixed design](roster-design.md) · [Original ranking](tournament-check.md) · [All 61 rounds](../results/roster.json)

**On the same rows, independent ranking recovered more joint answers than a one-to-one assignment.** For spectrum direction the counts were 771 versus 698 out of 2,196 selected recordings across repeated clocks. Removing a flight did not reliably make the optimizer leave its recording unassigned.

All measurements come from the same 40 published flyovers at their fixed references. These events occurred at different times. The catalogue exercise overlays their relative times. It assumes each flight can be used at most once. It does not estimate any recorder location or describe real simultaneous traffic. A recording used in 61 rounds is still one recording.

## Why compare two answer budgets?

Each round permutes both lists and gives every recording a different clock perturbation. Every recording receives each of the 61 perturbations once. Unsupported pairs are forbidden. Of 2,440 scheduled recording slots, 2,196 can be assigned at maximum cardinality. At the limited budget only 20 links are requested per ordinary round. The empty slots allow missing answers. The smaller budget still forces the optimizer to fill 20 slots even when scores are poor.

**Joint** requires the correct path and a start within two seconds. **Independent** picks the best path per recording on precisely the rows that the assignment selected. **Required** counts assigned links present in every optimal solution at that budget. **Required hits** counts the joint successes among them.

### Maximum number of legal links

| Score | Links | Path | Joint | Independent path | Independent joint | Required | Required hits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Time support | 2196 | 55 | 4 | 54 | 6 | 51 | 0 |
| Pitch | 2196 | 756 | 623 | 913 | 796 | 2196 | 623 |
| Spectrum direction | 2196 | 824 | 698 | 1000 | 771 | 2196 | 698 |

### Limited answers

| Score | Links | Path | Joint | Independent path | Independent joint | Required | Required hits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Time support | 1220 | 30 | 2 | 28 | 1 | 0 | 0 |
| Pitch | 1220 | 535 | 535 | 555 | 555 | 1220 | 535 |
| Spectrum direction | 1220 | 549 | 540 | 611 | 555 | 1220 | 540 |

The solver uses one optimal allocation when alternatives tie. The mandatory-link columns remove dependence on which tied allocation was displayed. The recording rows selected by the three methods may differ. Both acoustic scores use the same frame coverage masks. The scores are rounded to integer millionths. Their raw scales are different.

## Remove every flight in turn

Each ordinary round has 40 deletion experiments, giving 2,440 affected recordings across repeated tests. The algorithm cannot see which recording lost its path. A **false link** assigns that recording another flight. A **forced row** means the affected recording must be assigned some flight in every optimum. A **forced link** means even its wrong choice of flight is unavoidable under this objective.

| Score | False links | Forced rows | Forced links | Stable links | Stable path hits | Stable joint hits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Time support | 1217 | 0 | 0 | 0 | 0 | 0 |
| Pitch | 982 | 982 | 982 | 849 | 395 | 395 |
| Spectrum direction | 1187 | 1187 | 1187 | 885 | 492 | 492 |

The pitch objective forced a wrong link in 982 tests and spectrum direction did so in 1,187. Compare with 1,220 expected appearances for an unrelated random selection of 20 of the 40 recordings in each test. Time support often assigned the affected recording. Every such link was optional among equally good assignments.

The final three columns return to the 1,220 original limited-budget choices for each rule. **Stable** means required in every optimum before deletion and after deleting any of the 39 other flights. Of 885 stable spectrum-direction links, **393 had the wrong flight**. Stability alone does not justify telling a user which plane made a sound.

## Negative controls

| Condition | Max links | Path | Joint | Limited links | Path | Joint |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Reversed · Time support | 2196 | 58 | 4 | 1220 | 31 | 2 |
| Reversed · Pitch | 2196 | 47 | 0 | 1220 | 32 | 0 |
| Reversed · Spectrum direction | 2196 | 57 | 0 | 1220 | 32 | 0 |
| Two hours late · Time support | 427 | 12 | 0 | 366 | 11 | 0 |
| Two hours late · Pitch | 427 | 0 | 0 | 366 | 0 | 0 |
| Two hours late · Spectrum direction | 427 | 0 | 0 | 366 | 0 | 0 |

All negative-control results compare to the original labels. A chance alignment in reversed time does not validate direction. Aggregate counts are repeated comparisons, with no claim of independent trials.

## Reproduce

Run `python3 -S tools/check_roster.py` to check the 61 round summaries. With the original [verified inputs](reproduction.md), use `python3 tools/check_roster_raw.py`. It reruns the signals and clock perturbations and checks each link by solving again with that link forbidden. This verified 169,275 link exclusions in 233,946 separate optimization calls, including tests that forbid an entire recording row.

The [aggregate ledger](../results/roster.json) has three conditions and three methods per round. The maximum and limited arrays give links, path hits, joint hits, mandatory links, mandatory path hits, mandatory joint hits and independent path and joint hits. Removed uses the first six totals across 40 deletions, followed by false links, forced rows and forced links for the affected recording. Stable gives links, path hits and joint hits. Only counts and hashes leave the offline analysis. Raw scores, recordings, coordinates and flight identifiers stay local.
