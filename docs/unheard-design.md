# Can the other passes predict an unheard flyover?

Exploratory study, 29 December 2026. The separate straight and turning protocols, familiar examples and two turning development cases motivated this question. This design is written before seeing the new forecast scores. It is a check on transfer between fixed windows of one session, not a prospective field study. It does not change the location estimate or repair clocks.

## Separate prediction from inspection

The other pass or passes supply an existing joint grid of places and start corrections. Give the forecasting routine only that grid, the withheld window's length and **all** of its available flight fragments. It must receive no held waveform, measured pitch, successful path list, location estimate based on the held clip, instrument labels, answer or absolute recording time. With two training passes require their existing combined result. A rejected training fit is unavailable. A held pass that fails the full trajectory fit can still have a measured pitch for this test.

Make predictions at 17 evenly spaced pairs of frame indices, rounding to the nearest frame. The first pair begins at the first spectral frame. The last ends at the last frame. Each pair spans one fifth of the clip duration rounded to a quarter second, limited to three through six seconds. Use the original 0.375 s frame centre and 0.25 s step. If D(t) is the predicted ratio of heard to emitted frequency, predict

    change = 100 × (D(later) / D(earlier) − 1).

A constant unknown source frequency cancels. Changes in the engine itself, wind, unresolved tones and trajectory errors can break this approximation. The estimator of measured pitch may fail. Evaluate only pairs with a pitch on both required frames. A pitch screen failure or fewer than nine measured pairs gives no score. Do not fill gaps, rescale the curves to the observations or select a trajectory after hearing the held pass.

## Four fixed predictive distributions

Use 256 equal-weight samples and all combinations of the supplied candidate flights with 333, 340 and 347 m/s sound speed. No flight gets extra weight for fitting the withheld audio. For each combination require motion support at every frame between the endpoints. Give the supported curves equal weight and report the fraction retained. Compare all four predictions on the same measured pairs. If any prediction has no complete curves, the comparison is unavailable.

- Traffic alone uses a fixed three-dimensional low-discrepancy sequence over the declared 20 × 20 km square and the 61 whole-second start offsets. Radically invert the integers 1 to 256 in bases 2, 3 and 5. Discretize to the 192 × 192 spatial probes and the 61 clock values.
- Place only uses samples from the training grid with clocks replaced by independent design values.
- Clock only uses samples from the training grid with positions replaced by independent design values.
- Both uses the other passes’ complete joint information, including correlations between place and time. Keep competing modes. Use systematic midpoint quantiles across the normalized joint samples, in grid order. Shuffle these quantiles by a fixed permutation before combining them with the low-discrepancy sequence.

Use a finite ensemble here. The results can depend on quadrature resolution. The uniform reference is a design assumption. Missing track support can truncate different parts of the four predictions. Also show a stationary pitch forecast of zero change.

## Score and interpretation

Use the mean continuous ranked probability score (CRPS), with change measured in percentage points. At one time, average the absolute difference between each prediction and the measured change, then subtract half the average absolute difference between all ordered pairs of predictions. A point prediction reduces to absolute error. Use the sorted prefix-sum identity and test against direct pair enumeration. Lower is better. This is the negative of the reward convention in [Gneiting and Raftery (2007), equation 21](https://sites.stat.washington.edu/raftery/Research/PDF/Gneiting2007jasa.pdf). Display the median and equal-tail 80% predictive band from the ensemble and count included measurements. The band concerns pitch change conditional on the chosen model. It is not a coverage guarantee for place, time or actual sounds.

In the fresh simulations withhold pass 2 and use pass 1 as training. Keep the forward direction fixed even if the other direction scores better. The primary comparison is the paired score difference between both and traffic alone in the turning simulations. Report median and mean difference, wins, ties, losses, and the number of attempts without a score. Give each case equal weight, regardless of its number of usable pitch pairs. Report the same for both straight conditions and each corruption separately. Keep abstentions. Do not interpret overlapping pairs as independent tests. Do not classify a match as true because the score improved.

## A separate check for clock conflict

After the forecast is fixed, compare the full single-pass grids. Let A be the training weights and B the held weights. For each integer separation s between −60 and +60, sum A(x,t) × B(x,t+s) over **identical spatial probes**, using every in-range pair of seconds and no wraparound. Normalize across all 121 separations. This is the discrete distribution of the additional clock correction for the held pass under a common position but independent starting corrections. The normalizer must equal the dot product of the two spatial marginals. A positive separation means the held pass prefers a later start correction. If there is no spatial overlap, there is no clock comparison.

Keep the highest-weight offsets covering at least 90% including boundary ties, even across disconnected ranges. Report the modal offset, whether zero belongs to that set, and the relative weight at zero. Equal maximal weights prefer the smallest absolute shift, then the earlier one for display. A triangular distribution arises from two independent uniform 61-second grids. The raw weight at zero is not a probability that the recorder is synchronized. A conflict may reflect an unrelated aircraft, a different site, a wrong time, or model error. No automatic correction, localization, acceptance or exclusion follows.

For the [turning test](turning-design.md), check whether the signed four-second fault is in the retained offsets and whether zero is excluded. Compare false warnings on the intact clocks. Check every [straight-flight](refinement-design.md) case and every removal, swap and two-hour displacement too. Report when the held grid is unavailable. The prior cases and their keys must not change. Regenerate the original sealed predictions as part of the replay. Save digests of the complete sorted predictive distributions for each scenario and all of its controls before calculating its grades. Require the predictions under audio swaps to agree bit for bit. Freeze the source and outcome digests. Use the fixed per-case development pairs only for implementation checks. Report every outcome with anonymous synthetic scene numbers only.
