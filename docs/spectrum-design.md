# Can a moving spectrum add information beyond one pitch line?

Design dated 29 December 2026 before computing the spectrum scores. The [single-line fit](clock-check.md), [spectrogram search](waveform-design.md) and [held-day model](learning-design.md) are familiar. All 40 recordings have already been analyzed. This is a new exploratory test on those same recordings. It is neither a blind replication nor a field trial.

## Question and boundary

A steady source spectrum moving past a receiver changes scale. On a logarithmic frequency axis a scale change translates the spectral pattern. Even if the engine has several tones, different tones may move together. This suggests measuring whether the predicted motion aligns energy across pairs of frames without identifying a particular tone or knowing an emitted frequency. Changes in engine operation, interfering aircraft, reflections and Doppler errors can destroy the pattern.

Compare the existing single-line RMS predictor to a model combining that error with a spectrum comparison. Primary outcome is the count of joint hits on a forced choice of flight and clock to within two seconds. Require a comparison across recording days and report both directions of change. A gain on one repeated partition is insufficient evidence for adoption. Also check missing-flight loss, voluntary decisions, negative controls, and the robustness of the result to using only a higher frequency band.

Use the **same 40 fixed references, declared region, dates and verified inputs** as in the [waveform study](waveform-design.md). Do not look for the location of any recording. Use no external service. Start with only the 24 s waveform centred on each recording, at 4,096 samples/s. Use the 94 reference frame centres, first at 0.375 s and spaced by 0.25 s. Derive the candidate Doppler factors from the same 340 m/s retarded reference calculation with no extrapolation. Use the same support rule, observed frame masks, ±30 s perturbations, 61 whole-second hypotheses and 512 five-way groupings as the held-day model. Never export the spectra, correspondence tables, coordinates, original identifiers or clocks.

## An orientation check

At each retained frame, measure an amplitude spectrum using a Hann window of 3,072 samples and a 4,096 point Fourier transform. Work on 1,024 logarithmically spaced frequencies from 81.25 Hz up to but excluding 1,300 Hz, with 256 samples per octave. Interpolate log magnitudes from adjacent hertz bins. Separately process the whole band and its upper octave from 650 Hz. Use all 94 frames when subtracting each bin's median over time. Subtract the median over frequency for each frame within that band. Set negative residuals to zero, scale by 6 dB and clip at four. Remove a smooth spectral envelope by subtracting a Gaussian average of width 12 logarithmic bins. Divide by each frame's Euclidean norm. Keep a zero vector for a silent frame.

Pair the retained frames whose **indices in the measured sequence** differ by 4, 8, 16, 32 or 64. Average over all pairs with equal weight. For normalized spectra a and b define C(s) = sum over k of a(k)b(k+s). Use zero extension and linear interpolation between integer lags. For a candidate predicting frequency multipliers d and e at those frames, take s = 256 log₂(e/d). Compute both C(s) and C(−s). The directional feature averages C(s) − C(−s) over pairs. The unsigned comparison uses C(s) alone. The directional feature cancels identical spectral shapes because the autocorrelation is even. It can lose useful evidence when s is small. Reversing the predicted change reverses its sign. Track-wide scale factors cancel from s.

Compute a loss log(1 + exp(−u/0.02)) for each mean correlation feature u. This fixes the scale and keeps costs nonnegative. The specification is heuristic. It is not a calibrated signal-to-noise ratio. Use the original feature log(1 + RMS/0.005) for the tracked line. Unsupported states get zero weight in all methods.

## Comparisons

Use the same constrained log loss, fixed penalty, omitted-flight training, six day holds, tie order and no-match rule as in [the prediction model](learning-design.md). Keep all training signals and paths disjoint from the withheld recording day, even in negative examples. Evaluate on the same groupings, including previously seen alternative paths. The following models are specified before calculation.

1. Tracked pitch RMS only. This must reproduce the earlier ranks, joint hits and loss.
2. Whole-band C(s) alone, to test the benefit of the directional subtraction.
3. Whole-band directional feature alone.
4. RMS and the whole-band directional feature together, the primary comparison against 1.
5. Upper-octave directional feature alone.
6. RMS and the upper-octave directional feature together.
7. RMS and the whole-band directional feature without removal training. This is a stress test.

Count first-choice flight hits and joint hits, reversals, unsupported comparisons and both gained and lost joint hits on identical contests relative to RMS. Report anonymous rows, day groups and the subset with the tracked line always below 550 Hz. That subset has 100 Hz clearance from the higher band. Time masks still come from the original pitch tracker and harmonics of the tracked line can remain. Upper-band agreement is a check of a separate part of the spectrum. Independence is not assumed.

As before, a voluntary decision requires the original screen and over half the total weight on one path within two seconds of its winning correction. Report voluntary answers, errors, decisions with more than 90% weight, and the no-match Brier score on balanced nominal and removal contests with paired support. Report separately the same omissions, swapped sounds, two-hour errors and reversal controls. Reverse the measurement times at which the Doppler factors are compared without changing the spectra or frame mask within each comparison. Use all 40 recordings in the forced denominator and retain the five without nominal support. The 20,480 attempted queries overlap. Use no test assuming 20,480 independent observations.

## Checks before interpretation

Test direct and FFT cross-correlations at positive, negative and fractional lags, large displacements with no wraparound, even autocorrelation, silence, a moving multitone spectrum, gain changes, reversed ordering and invalid motion support. Require each main and control support count to agree with the previous study. Compare withheld-day counts with the published single-line baseline. Lock the anonymous candidate and reproduce it from the recordings. No coefficient will be loaded into the main app on these results alone.

## Pre-score amendments after adversarial review

On a clean low-frequency sweep a reviewer measured an apparent upper-octave score from very weak Hann sidelobes. Prevent normalization from giving these sidelobes the weight of a full signal. Floor the amplitude before its logarithm at the greater of 10⁻¹² and 10⁻⁵ of that frame's peak transform amplitude across **all frequencies**. This is a 100 dB relative floor. If the entire chosen band is below that floor, assign that frame zero weight in its dot products but keep the original denominator. Zero residual norms through 10⁻¹² are also mapped to zero. Use reflection at Gaussian filter boundaries. The high band depends on the full spectrum through that floor and on the time mask from the ordinary detector. Neither the mask nor the band comparison is evidence of an independent source.

Use retained-row lags, giving 346 pairs for 94 rows and 44 for 24. A lag beyond spectral overlap contributes zero and leaves the motion comparison eligible. For reversal substitute 93 − i for each measured sample index i when looking up the motion. Preserve the unaltered measured spectrum. Recheck the support masks state by state with the earlier pitch-only reference in addition to the total control counts. With no motion signal all supported scores can tie. Report zero fitted coefficients and keep the existing tie order. Apply all these changes before reading archive outcomes.
