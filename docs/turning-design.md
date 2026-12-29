# A harder test on turning and climbing aircraft

Exploratory protocol, 29 December 2026. The straight-flight development examples are known. The 48 straight-flight comparisons are still being computed when this second design is written. The scoring program, inference, inputs and protocol must be hashed before evaluating the new cases. These are synthetic engineering tests with a known generator. They add no real recordings or field trials.

## Question and decision

Can the same local fit improve an existing two-pass grid answer when aircraft turn, climb or descend, speed of sound varies between passes and the source frequency changes? What changes if the flight positions are joined more smoothly? The listener is stationary inside a 20 × 20 km search square with a shared clock uncertainty of ±30 seconds.

Use the exact shipping search and its first supported combined region. The methods must answer on exactly the same pairs. A refusal always remains a refusal. No true source index, source frequency, receiver location, sound speed or clock reaches the estimator. Score these four proposals.

1. The displayed grid probe and whole-second clock.
2. The [continuous fit](refinement-design.md) using the original pitch estimates.
3. The same fit with screened phase measurement.
4. A separate experiment with smoother trajectories, starting at the same probe, using the same measured sound, paths and permitted speed values. Refuse the extra move when the modified trajectory lacks support or the result fails the original pitch screens. In that case keep proposal 3. The probability map never changes.

The primary check is median horizontal error for proposal 3 versus 1. Require a lower median, lower 90th percentile and more individual improvements than regressions for a positive location result. Report the same comparison for clock error and count joint hits within 250 m and two seconds. Test the trajectory change against proposal 3 separately, with the same criteria. Do not replace the default method based on these constructed data. Show every error, refusal, assignment, fallback, control and observed loss. Where there is no answer, errors are undefined. A low pitch residual alone is insufficient.

## Independent signal model

Generate 24 cases numbered 8201 to 8224. Use only 301 and 302 for development. Use a separate random stream and waveform implementation from the straight-flight test. Each case has two 36-second passes ten minutes apart at 4,096 samples per second. Draw a common receiver within ±7.5 km on each axis and a common clock within ±27 s. The second heading is between 42° and 138° from the first. Draw horizontal speed from 94 to 160 m/s, altitude 1,100–2,200 m, signed miss distance 600–2,000 m, signed turn rate 0.10–0.48 degrees per second and signed climb rate 1–5 m/s. Both flight paths have constant horizontal speed and angular velocity and nonzero vertical speed. These ranges are test settings, without any claim about typical operations.

Evaluate the circular arc and climb at emission time. Solve emission plus range divided by sound speed equals reception by Newton iteration, starting from a stationary-range estimate. Require a small arrival residual and independently check samples by bisection. Draw sound speed in 336–344 m/s separately on each pass. Add a slow sinusoidal change of up to 0.3% in emitted frequency and a signed linear pitch drift of 0.4% over 36 s. Include a second harmonic, attenuation, background tone and noise. No sample of the emitted sound is generated from the solver's trajectory interpolation.

Report positions every 3–7 s, with clock bias up to 0.15 s per pass, horizontal bias up to 20 m per axis, altitude bias up to 25 m, and independent errors up to 1 m per axis at each report. Vary the time of the first report. Include a second flight with identical report times and altitude history, a different heading, speed, turn and horizontal route. Shuffle the order. Reported velocity is inferred from positions.

## Smoother alternative

Estimate the tangent at an observation from its two adjacent slopes, weighting each by the opposite interval duration. Use a one-sided slope at either end of a contiguous run. Join consecutive reports with a cubic Hermite curve through the reported positions and sample at intervals no longer than 0.5 s. Leave any gap over 40 s open. Never extrapolate. Reject the alternative on a reversal relative to the chord, a sampled speed of 320 m/s or more, nonpositive altitude, insufficient coverage, or a missing arrival bracket. The original observations and their times must remain intact.

Choose paths and initial sound speeds only once, with the ordinary straight-segment display predictor at the original grid point. Require the alternative to pass the same raw thresholds at the initial and proposed points. Check its proposed time and position against the original reports as well. Do not compare residuals evaluated on different subsets of frames. The two models have distinct objectives. Report the movement between them and count cases where the original fit remains the fallback.

## Controls and locking

Remove the true path on pass 2. Separately swap the second sound to the next case in the cohort, wrapping at the end. Also shift every second-pass time by four seconds, with alternating sign. This last control keeps temporal support but violates the common clock. Count every returned common-clock answer under these corruptions as false, even if its position happens to be close.

Store every proposal before revealing any key to the scoring function. Commit the ordered file digests to a single local seal. Recompute that seal before scoring. Preserve all results as relative errors, statuses, and diagnostics only. Repeat from the independent signal generator and compare every public result. This is a local lock with deterministic keys. Independent custody and actual tests on enrolled recorders remain open.

## Development check before locking

Both development cases returned a common region. Their phase estimates were closer in position than the displayed grid points. Smoothing moved both farther from truth than the phase estimates on the original segments. Both clock slips and one swap still produced an answer. Keep all four proposals, all controls and the fixed criteria above. No result from these two cases contributes to a test denominator.
