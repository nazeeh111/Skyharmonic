# One answer under two simultaneous errors

## Question fixed before grading

Could we keep **one place and one start** when an entire flyover is removed and every traffic timestamp may share a common bias? How much model weight can that answer retain for **every** allowed bias and omission? The clock tolerance is two seconds. The position radius is 250 m. The common bias is an extra uncertainty after fitting the original 61 candidate seconds. It translates the physical time of every sample. Keep the boundary samples and do not renormalize them away.

This is a finite-grid diagnostic and a new simulation exercise. It leaves the original acceptance rule unchanged. There are no observations of field accuracy, no investigation of another person's location and no prospective field registration.

## Cases

Use all 64 seeds 31201 through 31264 in numerical order. Use the crossing-turn generator from the [previous precision study](reach-design.md), including its companion seeds 3000 higher. Shift the third path to the same generated reference. Rotate donors one row forward with wraparound. Apply the same new simulated channel to every pass, including controls. Use a drifting gain, a smoothed signal, early and late reflections, a fixed band of interference, periodic short dropouts and quantization. The [channel implementation](../tools/tolerance-inputs.cjs) is the exact definition. No tuning on these cases. These stressors are constructed and need not represent any particular device.

For each case keep five comparisons in this order.

1. The first two passes.
2. All three passes. This is the primary comparison.
3. All three with the generating path absent from pass two.
4. All three with the second waveform replaced by the next case's second waveform.
5. All three with the second path clock displaced by four seconds, alternating sign.

There are 320 scheduled comparisons including declines. The three controls are deliberately invalid. Keep any answers to them as warnings, including any that retain half of the model weight. These windows come from a simulator. Their times, sounds and flight paths do not provide independent recordings or extra trials.

## Procedure

The generator may see its own seed and simulated keys to align the flights. The matcher receives only the fixed samples, anonymous tracks and relative session times. It cannot read the generating state. Fit each unchanged pass once. When a pass fails, keep the first failure. With no shared fit, keep the conflict. Never turn a declined fit into a prediction. If the full fit exists but a deletion fails, the deletion test is unavailable. Do not silently drop that comparison.

For each surviving fit use all of its model weight. Calculate the maximum share covered at a single fixed answer for the full grid and again for the weakest of all grids including all single deletions. At each of 13 clock bounds from 0 to 6 seconds by half seconds, minimize over the entire continuous bias interval. Choose a place and a start **before** the adverse comparison and bias are known. Keep both optimizations separate. With equal minima prefer the larger complete-grid share for the nominal comparison, then a position and time near the largest joint sample. For positive bounds prefer a centre near that sample among tied minima. A zero optimum supplies no useful robust answer.

Keep the reference grid point, both nominal centres, all optimized shares and limiting witnesses in local write-once decisions. Hash all decisions and numerical sources before loading the scoring keys. Publish only the counts, error magnitudes, shares, anonymous witness indices, relative clock shifts and synthetic case labels. Check every row by a fresh replay. No real user material enters any calculation. This is a local separation of steps, not an external blind evaluation.

## Outcomes

For the three-pass comparison, count how many of all 64 scheduled cases have a fit, remain testable after each deletion, and retain **at least half** of the model weight under both errors at ±1.5 seconds. Also report the full curve, declines by reason, both negative and positive results and every control. The half-weight line is an illustrative engineering question. It does not screen or authorize an answer.

For the same qualifying three-pass fits compare the grid point, the full-weight centre at zero bias, the omission centre at zero bias and the jointly optimized centre at ±1.5 seconds. Report the common denominator explicitly. A hit against the simulated key across the entire ±1.5 s range requires spatial error at most 250 m and absolute start error plus 1.5 s at most two seconds. Keep the same check with zero extra bias. Report both, even when each method moves in a different direction. Use unrounded comparisons. Never treat competing methods, deletions, shifts or the same session's two- and three-pass results as independent evidence.

Verify the optimization separately with direct distance tests, exhaustive windows on small weighted examples, edge cases at ±30 seconds, an independent exact-arithmetic check on the teaching examples, and the pre-existing two- and three-pass numerical references. Preserve earlier release results and report discrepancies. The model treats a timestamp shift as an additive translation. An error changing the trajectories themselves would require a new fit.
