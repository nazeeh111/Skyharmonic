# Virtual receiver check for Sound match

This test uses generated sound only. It does not use a recording of an unknown location. The signal experiment on real recordings is [reported separately](recording-check.md). The field protocol, assessment of scheduling and matched response rate comparisons are unchanged.

We fixed the following choices before reading the first stress results. The two follow-ups are exploratory. Use the complete December 15, 2026 Skyharmonic archive. Use the public SFO, JFK, LHR and HND airport centres from the local airport list, in that order. At each airport use the four one-hour marks 01, 07, 13 and 19 UTC. The 16 examples use deterministic virtual receivers and 20 km squares, a nominal zero ground elevation, fixed sound speeds between 337 and 343 m/s, clock errors of −13, +9, +18 and −6 seconds in that order, and 36 seconds of audio. Retain every window.

Pick the nearest qualifying archived position from the complete candidate set within eight seconds of the middle arrival, under 8 km slant distance, with height at least 150 m and travel support over the full waveform. The corresponding trajectory generates one sound. In a window without such a report, supply noise and a steady tone only. The source phase follows the actual emission time from an independent bisection calculation, with a slight sinusoidal perturbation, plus a harmonic. The microphone is virtual, fixed and stationary. This deliberately favourable source model is not a physical validation of an engine.

Compare the signal-only pitch trace against all available tracks. Record whether a region is shown, whether the generating track survived or led, the area, time width and containment of the known place and time in their respective marginal summaries. Remove the source path and rerun on the remaining paths. Also retain a two-hour time shift and a cyclic audio swap against the next window's tracks. Where there was no source, omission is inapplicable. A control returning a region is a false match. Do not present these stress counts as a field false-positive rate.

## Follow-up on window timing

The initial run gave ten tones in sixteen fixed windows. Only one pitch trace qualified and there were no answers. For nine, the direction or size of the pitch change failed the signal gate. For the tenth, the root mean square log-frequency error at the true virtual position, offset and propagation speed was 1.50%. Its pitch noise allowance was 0.69%. This motivated a targeted timing experiment. Retain the original cases. Do not relax the pitch threshold.

Re-evaluate the fixed windows with the revised full-curve solver. Separately centre each tone on the nearest observed approach of that same source to that same virtual receiver. Choose the report of minimum slant range, at least 150 m high, whose arrival is closest to the centre of a complete 36-second window. Constrain that window to the same source fragment and round its start to a whole-second shift. Clip to the fragment's supported arrival interval. Query the complete candidate set and its two-hour control again at the new times. Repeat the same missing and cyclic controls. Keep noise-only cases in both tables. This oracle-assisted choice is a sensitivity analysis. It uses source information unavailable in a blind test. It cannot count as an independent trial, a practicable timing rule or an improvement in field performance.

For each answer check coverage both marginally and at the **same** cell and second. A displayed area and a clock interval can both cover truth even though their combination has zero support. A true generating position and time do not guarantee the centre of its grid cell has supporting weight. Log failed directions, frequencies, incomplete support and all incorrect answers.

## Automatic selection from longer files

After seeing the fixed-window failures and some early centred results, freeze a third comparison for the same 16 virtual receivers. The production signal extractor and solver remain unchanged. Extend each example by 72 seconds at each end. Retain the 36-second original exactly and check equality sample by sample. The generated source is audible only over the portion covered by its original archived fragment. Outside it the signal is the same steady tone and noise control as in an empty case. The noise sequence restarts at the start of the embedded original. There is no assumed traffic beyond the available trajectory.

Give the complete three minutes to the production scanner. Take its first-ranked suggestion, even if later suggestions look better. With no suggestion return no answer. Query the candidate set at the chosen time. Account for the full elapsed time from sample zero without changing the clock error. Rerun at a two-hour shift, with the source path removed, and with the next window's traffic at the same elapsed offset. Count an unavailable source as already missing. The longer signals contain at most one simulated aircraft each. They cannot establish reliability on real, continuous, overlapping flyovers. This follow-up uses familiar examples and is exploratory.

The centred comparison above regenerates the signal at the new time origin, including the phase perturbation and noise. The automatic comparison retains the actual middle samples byte for byte. Both use the same receiver and source trajectory as their fixed-window counterpart.

## Revised fit and new examples

An initial comparison accepted unrelated tracks after the generating flight was removed. It also returned matches for shifted times and swaps. A bend can arise from a smooth frequency change without any geographic information. In addition to the original controls, fit a cubic in log frequency against normalized elapsed time by least squares on the measured frames. Keep the earlier relative cutoff of 0.75. The full trajectory error must be at most 75% of the cubic RMS as well. Apply it at every sampled position, time and sound speed before any aggregation. Keep the proposal detector unchanged. Preserve the [earlier code](https://github.com/nazeeh111/Skyharmonic/tree/3111bab0ad15021019513c91b2ce037fcde26f6b) and its outcomes. Reusing known signals to choose this comparison is development.

Before reading new results, freeze an additional set of eight single-pass checks. Use ORD, ATL, AMS and DXB in order, at 04:00 and 16:00 UTC on the same archive date. Use offsets −17, +14, −9, +7, +21, −8, +12, −23 seconds, cycling propagation speeds 336, 343, 339, 346 m/s. Among reports within 9 km east and north of the airport and 1–5 km above the nominal ground, place a virtual receiver 500 m horizontally from the report in a deterministic direction. Choose the report with the closest arrival to the midpoint, within six seconds, requiring a continuous source fragment over the waveform. Noise-only windows remain. Use new tones and seeds, regenerate only synthetic sound and run the same omission, two-hour and cyclic controls. These deliberately favourable geometries test software on a familiar day. They cannot count toward a new site, study day or blind trial.

## Results at a glance

Arrows show the earlier rule followed by the revised rule on the same inputs. **Compared** counts windows that reached a trajectory search. **First** counts windows in which the generating trajectory ranked first. The **Negative tests** column counts controls that reached a trajectory comparison. It excludes early exits, empty candidate sets and source-removal tests without a source. The last column counts false regions in those tests.

| Input | Windows | Sources | Compared | Answers | First | Negative tests | False regions |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Fixed 36 seconds | 16 | 10 | 1 | 0 → 0 | 0 → 0 | 3 | 0 → 0 |
| Assisted 36 seconds | 16 | 10 | 4 | 2 → 1 | 0 → 1 | 12 | 6 → 0 |
| Scanned 180 seconds | 16 | 10 | 5 | 3 → 2 | 1 → 2 | 15 | 5 → 0 |
| Additional airports | 8 | 5 | 5 | 4 | 4 | 14 | 0 |

At fixed times both rules declined every window. It returned one area with assisted timing and two after automatic selection. All three included the true cell and clock second together. These groups reuse the same cases, so they cannot be pooled as independent observations. The additional windows use the revised rule only. The test chose favourable geometries for those examples. Different answer rates and opportunities prevent a matched-coverage comparison among these exploratory groups.

## How to interpret the checks

The fixed times are 01, 07, 13 and 19 UTC in that order. V01–V04 use SFO, V05–V08 use JFK, V09–V12 use LHR and V13–V16 use HND. All trials use December 15, 2026. The different cuts of a V trial share the same source eligibility and receiver. The T examples use ORD, ATL, AMS and DXB in pairs, with 04 UTC first and 16 UTC second. They use the same archive day. There is no field day here.

The earlier assisted cuts V01 and V04 illustrate the central difficulty. The true path survived in both. A different path ranked first each time. Both retained the known cell and time, but the intervals spanned 50 and 52 seconds. Wrong times, removed sources and swaps all returned regions in both windows. Area alone concealed those failures.

**Scanning the three-minute signals.** Five of the 16 windows produced a suggestion. Eleven stopped before any trajectory comparison. Of the five, the earlier rule returned three areas. Only one of those ranked the generating flight first. Removing the source caused two false matches. There were two more at wrong times and one on swapped data. The revised rule returned two areas (V01 and V12), with the correct path ranked first and joint support for the known cell and second in both. V04, V05 and V11 failed the fit. None of the 15 attempted negative comparisons returned a region under the revised rule. This reduction, from five to zero, is on the same examples that exposed the weakness. It cannot estimate a general false-positive rate.

On the eight additional windows, the revised rule produced four answers. Five windows contained generated flyovers, and the other three lacked a qualifying source. The generating path ranked first in all four answers. Each included the true display cell and clock second together and in the separate summaries. The areas were 4.49, 0.29, 0.20 and 0.68 km². The clock quantile spans were 20, 0, 0 and 1 seconds. A zero span means both quantiles fell on the same grid point. One generated flyover failed the fit and the three noise-only windows yielded no answers. Of 14 controls reaching trajectory comparison (five omissions, five shifts and four swaps), none returned a region. One additional swap had no paths to test. All four answers occurred at 16 UTC. At 04 UTC there were three windows without a source and one failed fit. This single day cannot disentangle traffic availability, geometry and site differences. These observations are conditional on the synthetic source, nearby virtual receiver and trajectory chosen by the test. No estimate of field precision follows.

## Audit the denominators

The [control audit](../results/traffic-audit.json) records the stage reached for every primary, missing, wrong-time and swapped comparison. A `false` answer in a ledger can reflect several situations.

- `signal` means the pitch screen or automatic selector supplied no contour.
- `empty` means the comparison had no eligible paths.
- `sweep` means a simple pitch drift already explained the sound.
- `compared` means the ranker reached its first grid evaluation. The audit stops at this point. The separate score run evaluates the comparison to completion.
- `inapplicable` means there was no source to remove.

An end-to-end count includes all windows and all applicable controls. A trajectory-specific rejection rate must instead use only `compared` windows. The audit replays the shared inputs through the production entry point. The extra cubic criterion takes effect after entering the comparison. Both versions share the same stage counts.

A true cell and second in the joint grid can receive weight from an alternative flight. Report source retention, first place in the ranking, marginal inclusion and joint support separately. A picked suggestion is never a matched flight. The `timeWidth` column reports the difference in seconds between the central clock quantiles. No area or time span is assigned to abstentions.

## Reproduce the rows

Use Node 24 in the source checkout or scorer package. Prepare [the checked local traffic day](reproduction.md) first. Run offline from the package root. Each command writes its anonymous decisions to standard output and progress to standard error. The input is the full local day, about 936 MB. The comparison can be slow in busy windows.

```sh
day=.local/data/2026-12-15.sky
node tools/traffic_check.cjs "$day"
node tools/traffic_check.cjs "$day" --scan
node tools/traffic_check.cjs "$day" --transfer
node tools/traffic_check.cjs "$day" --audit
python3 -S tools/verify.py --require-day
```

Compare the four outputs with [fixed and assisted](../results/traffic-check.json), [automatic](../results/scan-check.json), [additional windows](../results/transfer-check.json) and [audit stages](../results/traffic-audit.json). The separate [preview ledger](../results/traffic-preview.json) joins the first two commands run with the [original comparison](https://github.com/nazeeh111/Skyharmonic/tree/3111bab0ad15021019513c91b2ce037fcde26f6b). Use a separate checkout for that replay. The Python check verifies the trial and control denominators and that an added cutoff never introduces a new qualifying fit.
