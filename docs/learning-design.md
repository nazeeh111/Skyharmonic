# Can a model trained to reject a wrong flight help?

Dated 28 December 2026, after the [allowance comparison](allowance-design.md) and tests on the [exact twins](geometry.md). This comparison is exploratory. The 40 public signals and their previous scores are familiar. The following choices precede measuring phase or fitting the learned rule on these recordings. No new private data and no search for recording locations. These are fixed-reference flight and artificial-clock tests. Do not use them to train, recalibrate or authorize a field answer.

## A specific failure to address

The unaltered tracker on a clean generated waveform required 3.37% variation for a pair that is mathematically identical at zero variation. A derivative-of-window reassignment recovered the equal pitches there. A first 5% local frequency guard still rejected some valid bins on the turned track, leaving 3.13% required in that example. The revised capture limit is two Fourier standard deviations of the initial Gaussian, capped at 16% of the anchor. Both the strategy and the examples were used during development. They cannot test generalization.

Keep every original tracked observation and its original signal screen. Work at its exact quarter-second frame centre. For an anchor f and sample displacement k, form the complex sum of the signal times exp(−2πifk/rate) with a Gaussian window and the corresponding sum with a factor k. Add the imaginary part of the second sum divided by the first, scaled by rate/(2πσ²) for σ in samples. Use 14, 32 and 32 milliseconds in succession, truncating each window at five standard deviations. If any step is invalid or outside the capture limit, hold the initial frequency. Compute the local tone amplitude and RMS energy in the final 32 ms window. Report how often the separate conservative display option would apply. It requires 90% of the samples to have an accepted refinement whose estimated sinusoid accounts for at least 90% of local power, then changes only accepted samples with at least 80% share. Study the unconstrained-by-purity refinement as a separate method on every signal. Do not pass track information into extraction.

## Model and evaluation

Use the same 40 signals, 61 integer clocks with planted ±30 s uncertainty, motion factors, strict support, day blocks, groups of five, tie order and 512 repetitions as the allowance study. Use no absolute flight times, locations, identifiers or day indicators as predictive features. For each supported flight and second compute six nonnegative losses, each transformed by log(1 + loss/scale).

1. Standard deviation of the original log pitch after Doppler correction, scale 0.005.
2. The same for the refined pitch, scale 0.005.
3. Mean absolute deviation of original corrected log pitch from its median, scale 0.005.
4. The original maximum fractional pitch requirement, scale 0.01.
5. Standard deviation of log broadband RMS amplitude times predicted slant range, scale 0.2 in log units.
6. The same with local tone amplitude, scale 0.2.

The last two use direct-path amplitude spreading as a hypothesis. Use linear trajectory segments and the same 340 m/s propagation to evaluate range at emission. Absolute gain is profiled out. Real sources, atmospheric losses and reflections can violate this hypothesis.

Use four fixed models, one each with features 1, 2, 1–4 or 1–6. Use nonnegative weights and a free bias. Weight every supported state by exp(bias − weighted loss) divided by the number of offered paths times 61. Unsupported states get zero. A single no-match state has weight one. Normalize together. This assigns equal prior mass per offered clock and path before support. Fewer covered clocks cannot inflate prior mass by shrinking the denominator.

Hold out one recording day at a time. All fitting signals and candidate paths must belong to other days. Each training signal with support at its nominal assignment contributes two equal terms. First predict the exact supplied path and nominal second among all training paths. Then omit its own path and predict no match among all remaining training paths. Average the two log losses across training signals and add 0.005 times the sum of squared coefficients including the intercept. Optimize the convex objective directly with a deterministic bounded solver. If training is impossible, make no learned predictions. At test time the archived five-way competitions mix days as before, so a rival path may have appeared during fitting. The held-out signal and its paired trajectory never participate in its fit. A swap is always evaluated by the donor's fold.

## What to report

Primary comparison is the full model against the first feature alone. Report the other two as diagnostics. Force a winner using the highest-weight flight and second, with earlier seconds on a tie and the existing random tie order between flights. Count forced flight accuracy, supported flight and artificial clock within two seconds, including unavailable cases in the denominator, and show the difference by day. Verify the first-feature ranking against the unrounded RMS baseline. No-match probabilities describe this constructed equal-frequency training problem only.

Make a selective answer only after the signal screen and if the selected path has more than half the total model mass within two seconds of its highest-weight clock. Evaluate wrong answers separately from abstentions. Report removals, donor swaps, a two-hour shift and reversal of the extracted trace with amplitudes and gaps. Report the number of controls with usable support. Give the mean squared error of no-match probability on a balanced set of supported nominal signal assignments paired with their omitted-source comparisons. Count each signal equally. Report any misleading high probability above 90%. Compare by recording, day and total. Scores from repeated draws are dependent, so avoid independent-query confidence intervals. An improvement in a forced ranking alone never justifies field adoption.

## Additional controls after review, before scoring

Keep the four prespecified comparisons and add two controls. First use only a fitted intercept with the same support masks, group sizes and normalization. Then refit all six features using just the positive term, averaging it over training signals with the same penalty. Compare this against the full paired objective to isolate the omission training term. Comparisons with feature 1 test the extra features. All training sets exclude the test day's signals and paths before checking nominal support. Apply the same signal screen only for selective answers. All methods include even unsupported trials in their forced-rank denominators.

Also report paired squared probability loss restricted to comparisons with a supported nominal assignment and a supported rival, averaged first within signal and then across signals. A missing rival makes rejection automatic. Record supported control counts both as denominators and relative to all controls. Reversal preserves the path identity in principle and is a direction test. It changes each frame index i to 93 − i with the same associated measurements. It does not guarantee a missing source.

Use amplitude floors of 10⁻¹² on the normalized signal values. Fail the run if a required slant range is unavailable or feature support differs. Use log weights for ranking and the original random order only on exact ties, including all-unsupported ties. Bound the intercept to [−100,100] and loss coefficients to [0,100], require an interior fit at the outer bounds and inspect zeros. Check that the fitted first-feature coefficient is positive before asserting identical RMS ranks. Report the trained coefficients. No training weights or class decisions enter the release matcher.
