# Remove the draw of the clock and competing flights

Exploratory follow-up, 29 December 2026. The 40 research flyovers and prior results are known. Write this plan before computing the full set of clock perturbations. The original [five-way comparison](clock-check.md) drew one artificial clock error per recording and 512 assignments of competitors. Can one lucky clock or a few rival choices change the conclusion? Do two independent ways of describing the sound help in a forced ranking? Agreement between two scores derived from the same sound is not independent evidence.

## Fixed cohort and endpoints

Reuse precisely the same 24 s cuts, quarter-second time base, ridge and frame gaps, fixed published receiver references, manually supplied time conventions, path interpolator and nominal sound speed as the [spectrum comparison](spectrum-design.md). At least 24 ridge points and valid predicted ratios at **every retained frame** are required for a supported state. No location search. All computation stays on the machine and uses only the checked prior inputs.

Apply every whole-second timestamp error from −30 through +30 seconds once per signal. The estimator sees a window of 61 possible corrections relative to the perturbed time, never the key or the absolute shifts used in scoring. The union spans 121 shifts. Each signal competes against every subset of four rival paths from the other 39. There are 82,251 such subsets, 5,017,311 tests per signal and 200,692,440 comparisons altogether. The primary endpoint requires the paired path and a supported correction within two seconds of the injected clock error. Also count first-place paths, support on the true path, and the best possible joint performance if the flight were supplied. Report other group sizes 2, 10, 20 and 40 as secondary. The same 40 recordings remain the sampling units. These tests are a finite population, not independent trials.

## Scores

Use these fixed methods in the order shown. Do not tune coefficients or select a model after seeing the answers. For each sample let D denote the predicted Doppler ratio. Let r be the RMS spread of log(measured pitch / D) about its mean. For the earlier log-frequency correlation table let C be the mean correlation in the predicted direction and B its value in the opposite direction at the same displacements. Keep all bands and the earlier support, whitening and lag rules. Define P = −log(1 + r/0.005), F = C/0.02 and Q = (C − B)/0.02. The two scales were used in the earlier study.

1. Support alone. Prefer the path with the most supported seconds. Use its supported clock nearest to the centre of the available 61 shifts, earlier in a tie.
2. Pitch. Maximize P.
3. Spectral alignment. Maximize F.
4. Directional alignment. Maximize Q.
5. Combined peak. Maximize S = P + (F + Q)/2. This gives a partial penalty for backwards alignment. A positive correlation alone can count persistent noise. Pure directional comparison can discard a symmetric component of real spectral structure.
6. **Combined interval, primary challenger**. Instead of committing to the best second, sum exp(S) over the supported seconds within two seconds of each supported centre. Keep the centre with the greatest sum. Unsupported corrections and outside-window states contribute zero. The estimate itself must remain supported. An edge can have fewer summands. This score has the target tolerance built in. It is an uncalibrated heuristic.

Methods 2–6 prefer the earliest shift in an exact tie. Use a separate fixed random order of candidate paths per signal for ties, derived by permutation with seed 20261229. Keep the order fixed across clock errors, methods and controls. Unsupported paths rank behind every supported one. In the forced flight column an unsupported tie can choose a flight. Mark unsupported wins explicitly. It cannot win the joint column.

Compare the combined interval against pitch alone on the same rival sets. Count paired gains, losses and unchanged hits. An interval gain qualifies as consistent across days only if positive overall and still positive after excluding any one of the six recording days. Report each recording and day and the all-days-equal mean. Preserve the earlier primary results even if a secondary score wins. Do not present reuse of known inputs as a holdout or a tenfold improvement.

## Count without Monte Carlo

For a fixed signal, perturbation and method, let w be the number of other paths that the paired path beats in the specified total order. The paired path wins exactly C(w, k−1) of the C(39, k−1) size-k contests containing it. For a paired joint hit under two rules, both must place the clock within tolerance. Count rivals beaten by both before taking the binomial coefficient. The resulting intersections also give gains and losses. Check the combinatorics by brute force on small populations and on a fixed real five-way slice.

## Abstention and failure controls

The secondary agreement rule requires the signal to pass the original ridge screen, the pitch, directional and combined interval rules to choose the same top path, and the first two corrections to be within two seconds of the interval rule. It reports the latter shift. This is only an experiment. Give the number of answers and wrong answers at the same denominator. Require a supported top path in every rule. As a stricter companion require all three to choose exactly the same second. Report both policies regardless of performance.

For any jointly eligible path j, form the set of rivals that j beats under all three orders. In a contest containing the true path i a false path j can win only if i is in this set. It then wins every subset formed by including i, j and any k−2 remaining dominated rivals. If the true path is absent, the denominator for removal is C(39, 4), using four rivals. Also test a swapped recording against five unrelated paths, all C(39, 5) choices per signal and clock. For either negative control exclude the paired path before counting. Record all returned answers as false. Keep path support and no-answer counts. Repeat nominal comparisons with the order of predicted factors reversed around the 94-frame clip, preserving the observed pitch and spectral gaps. Check two-hour-displaced paths separately.

## Checks and limits

Verify ordered identities, hashes, nominal support, detector eligibility, raw RMS values, shared support masks and the earlier seeded 512-draw counts for pitch and directional scores. Test boundary clocks and empty masks, the sign of spectral displacement and all denominator formulas. Allow no information about the nominal time into the scoring order. Report a family of results rather than selecting favourable offsets. The apparent number of comparisons is a design property. Keep nominal time uncertainty, artificial offsets and unknown field clocks distinct. No scoring result changes the shipping location estimator or authorizes unreviewed audio.

## Clarifications from review before scoring

Use the original per-draw tie order only to check the old results. For the exhaustive experiment draw one permutation of 40 ranks for each signal in source order from NumPy's default generator with seed 20261229, preferring smaller values. Also report the supported flight count and the expected count when all-unsupported sets receive 1/k credit. Use the same exponential scale for every candidate within one perturbed query. Truncate interval sums at both ends and keep gaps masked. Reverse motion at frame 93 minus the original frame index, including irregular masks.

A uniform path and clock guess would meet the numerical labels in 299 of 18,605 cases in expectation at k=5, before checking support. Report support-adjusted chance separately. Positive after any single-day exclusion refers to dropping only the signals from a day, retaining the full pool of candidate paths for every other signal. Also show the number of days with gains. A day exclusion is a sensitivity check. No inference about a population of days follows. Time bands and the planted values stay hidden from the estimators.
