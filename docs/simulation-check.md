# Two flights, one recorder

Choose **New simulation** in [Sound match](https://nazeeh111.github.io/Skyharmonic/). Enter case 101 or use **Randomize**. Choose a condition, select **Run simulation**, compare **Pass 1** with **Combined**, then use **Check example**. Repeat the same number with the source missing or a drifting engine pitch. All sites, sounds and flight paths here are synthetic. The two paths offered per pass in the ordinary condition are one source and one distractor.

The test uses [12 numbered cases](simulation-design.md), with the same background and source geometry across each case’s conditions. The first and second flyovers cross at angles from 65 to 115 degrees. The generator does not call the solver’s pitch prediction. The worker receives the generated samples, nominal times and trajectory arrays. The browser keeps the answer key separate for reveal.

| Input | Answers | Site and time covered | Median area | Median clock span |
| --- | ---: | ---: | ---: | ---: |
| First pass | 12 / 12 | 12 / 12 | 7.91 km² | 55 s |
| Two crossing passes | 12 / 12 | 12 / 12 | 0.20 km² | 2 s |
| Both, pitch drift | 0 / 12 | 0 / 12 | — | — |
| Second source removed | 0 / 12 | Inapplicable | — | — |

Coverage requires the correct trajectory to survive in each pass, the simulated position and time to be inside both displayed summaries, and positive joint support at the true cell and second. The area and time span are conditional on an answer. A small area can miss the true position. A narrow time interval can omit the true second.

All 12 cases with source pitch variation up to 1.2% lost the combined fit. These are failures on plausible sounds under a deliberately simple perturbation. The stable-tone model is restrictive. The example cannot establish outdoor accuracy or a field answer rate. The unrelated trajectory sometimes present in an archive could still produce a false answer in another case.

[Inspect all 48 outcomes](../results/simulated.json) or run `python3 -S tools/check_scenes.py` in the source or scorer distribution. Run `node tools/scenes.cjs` to repeat the full numerical rehearsal. For slower machines, `node tools/scenes.cjs --candidate` creates one local checkpoint per case and a final report under `.local/simulated-v3`. After an interruption, `--resume` verifies each existing input digest before continuing. Compare the final report with the released ledger. The helper refuses to replace completed files.

The source flight always had lower altitude than its alternative. These removal tests cannot establish performance with overlapping altitudes. In a separate [equal-height example](pair-check.md#equal-height-alternatives), removing the true flight produced a narrower false match.
