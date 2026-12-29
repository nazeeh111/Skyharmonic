# Does the prediction identify the right sound?

The first held-out study showed an unexpected failure. A better marginal forecast can occur just as often for unrelated sounds. This exploratory follow-up is written after seeing that finding. Use the same 24 turning scenarios for discovery. Reserve 24 more generated scenes, numbered 9201–9224, for a fixed comparison before computing their results. No real audio or site data enter. Do not select or tune cases, trajectories, tolerances, seeds or exclusions on the new results.

## Make the rival explicit

For a given forecast, a rival sound can be intrinsically easier to predict. A particular forecast can also be broadly useful on most sounds. Compare two forecasts with two sounds. Add the scores under both assignments. A score gain is informative about the correct pairing only if the correct total beats the crossed total. Any additive term that depends only on the sound or only on the forecast cancels. A tie earns half credit. A fair coin wins half the time. Each pair appears once, and each case appears many times. The pairs cannot be treated as independent trials.

For each cohort give the number of cases, failures, all usable unordered pairs, disjoint consecutive pairs in the original roster and the range after dropping each case. Retain the original order for the disjoint pairs even when a case fails. Also rank the correct sound among all eligible sounds for each forecast and rank the correct forecast among all eligible forecasts for each sound. Do not assume either list is a calibrated classifier.

## Keep each path intact

Use the sampling rule, 17 pitch changes, raw trajectory coverage, shape screen, grid, clock search, prior and sound speeds in the [whole-pass design](unheard-design.md). For each case provide only the first pass result, all available paths of pass 2 and the fixed duration to the prediction function. No second pitch or true assignment reaches it. Freeze the sorted marginal predictions and the new complete motion curves for both traffic and the joint model before grading. Verify identical marginal columns. Compare the original per-scenario digest on all available discovery cases. Automatically check each new case.

The marginal reference is the reduction in mean CRPS over the 17 pitch changes, in percentage points. The new comparison keeps the 17 changes from one position, clock, path and sound speed together. For each curve take the mean squared error in **log frequency ratios** over all measured pairs. Use the existing eight effective observations and 0.022 log-pitch scale. A difference of two measurements gives a reference scale of sqrt(2) × 0.022. Calculate

    log support = log mean over complete curves of exp(−2 × mean squared error / 0.022²).

Use the log of the mean, computed with subtraction of the largest exponent. Zero complete curves means no prediction. The comparison score is the log support with both place and clock information minus the log support with traffic alone. Larger is better. The scale is a modelling convention because the measurements overlap. Do not report it as a probability or a calibrated Bayes factor. Keep both component scores. Do not choose one after the results.

The primary endpoint is the paired assignment success of the whole-curve improvement versus that of the marginal improvement on the new cohort. A consistent gain requires a higher rate overall and after dropping each individual case. The number of usable disjoint pairs and absolute scores must also be reported. Do not call a result a field validation. Require a usable first grid and all 17 measured pairs for this comparison. Every scheduled case stays in the ledger. Report exclusions before calculating outcomes.

## Challenge one recording without a second candidate

Cycle the measured changes through all 16 nonzero rotations. This keeps the same collection of changes but disrupts their timing. Count how many of the other 16 obtain an equal or larger whole-curve improvement with the same frozen forecasts. Show the original and the strongest rotated alternative. The rotation need not be physically possible. It is a stress test and supplies no false-positive rate or probability. It cannot justify changing a recorded clock. Require all 17 measured pairs for this check.

The full set of 24 withheld sounds for the new cohort is scored only after its 24 forecast commitments are complete. The motion model, all thresholds and this protocol are hashed before the new run. The synthetic generator determines its own key. This is a local numerical holdout, with no independent custody or preregistration. Negative or inconclusive results will be reported without changing the scoring rule.
