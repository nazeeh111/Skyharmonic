# Would the same day look different at another virtual site?

Exploratory follow-up on 29 December 2026. We have seen the original [pass selection results](choice-check.md). All four six-second windows with any possible acceptance occurred at S4, which had eight assigned windows. Site and time were intertwined. Before computing other assignments, fix the question, data reuse and checks here. No new recording or real listener is involved.

## Cross the factors

Use exactly the earlier day of archived civil traffic near SFO, 15 December 2026 UTC, 20 km square, 32 nonoverlapping 45-minute windows, six-second feed delay, short forecasts and original forecast geometry. Keep forecasts, receipt times, traffic, virtual clock error, measurement error draw and reading rule fixed within a window. Change only the simulated position. Use the four previously drawn virtual positions, in all 32 windows. No position is fitted to any recording. The artificial clock error is assigned to the window and is the same at all four virtual sites. It is not a persistent station offset.

With the same estimator, signal filter and acceptance gates, consider every nonempty subset of up to three usable inspections in completion order. Reuse the [established hindsight calculation](choice-design.md). Check the number of subsets and make no assumption that maximizing the number of usable passes maximizes answers. Separately evaluate the actual Next rule, the Separation rule and the unrestricted All passes rule. Count every charged inspection and discard in the actual schedules. Only the first two of these three rules have a three-inspection limit. Neither the simulated truth nor measurements from unreserved flights can guide a choice. No new policy will be fitted here.

Regenerate the original diagonal as a positive control. Seal all 128 sets of predictions before scoring any additional distances. Check every overlapping original count, outcome, error, mass and time budget against the released diagonal. Verify the data and design again when reading the private results. Keep every window and site, including no opportunity and no usable signal. Publish only artificial codes, counts, coverage, abstention reasons and error summaries. Keep coordinates, source identifiers, exact paths and posterior surfaces local.

## Exact schedule sensitivity

The main quantity is how many windows could produce **any accepted answer** under the hindsight rule for a given assignment. Repeat for at least one usable inspection, at least one accepted answer within 1 km, and at least one within 250 m. These are separate maxima. We do not combine the best outcome of each column into a real policy.

Consider every way to put one virtual site in each of the 32 distinct windows and use each site exactly eight times. A schedule here means an assignment of windows to the four sites, distinct from selecting flights during a window. The original assignment was deterministic. Equal weight on the balanced schedules is an explicit sensitivity analysis. The weights do not describe how often these assignments will occur in the field. No randomization test, confidence interval, independent-trial denominator or extrapolation to another day.

For each binary quantity b(t,s) at window t and site s, start a table with count one at all-zero occupancies and score zero. For the next window, try every site with remaining capacity. Add one to that site's occupancy and add b(t,s) to the total score. Carry the full integer multiplicity of the old state into the new state. Combine states with the same occupancies and score. The last layer counts assignments at each score. Report minima, medians, maxima, exact mean and the original assignment. Keep integer multiplicities as decimal strings for browser safety.

Check total count against 32!/(8!)⁴. The mean equals the sum of all 128 binary entries divided by four. Check the second factorial moment independently by summing over distinct ordered pairs of windows. The probability of a specific ordered pair of sites is (8/32)(7/31) for the same site and (8/32)(8/31) for different sites. Exhaust small test tables by direct enumeration. Check permutation of site and time labels. Publish the ledger, histograms and a standard-library recount. Repeat the numerical input run from scratch. Keep any discrepancy visible.

The primary conclusion must concern simulated exposure. A common emitter, its errors, nearby roads, weather or time-dependent detection failure can change all sites together. Hindsight is a bound on these algorithms. Neither it nor a balanced reassignment is a live deployment.

## Checks added before the crossed replay

Explicitly replace the earlier generator’s window-derived site label. Verify all four distinct positions use the original time perturbation for that window. Verify identical eligible forecasts and fixed reservation orders for Next and All across the sites. Changing position can change which observed chord supplies the speed and range. It need not preserve the observation. Use an empty track-update map in the ceiling calculation. Every accepted capped point must appear among the accepted subsets. The unlimited estimate has no such restriction. Apply distance thresholds before rounding for hindsight.

For each quantity report the four totals over 32 windows and the number of windows where at least one site differs from another. A schedule histogram can be flat even if only one site works. Take the average of both central ranks when the number of schedules is even. Reorder the rows or columns only for tests of the histogram, leaving the interpretation of the original diagonal fixed. Include site-only and time-only tables, complement symmetry and an explicit off-diagonal label test.
