# Can an independent check finish the twelve open searches?

Exploratory follow-up, 29 December 2026. We already know all [480 original decisions](continuous-check.md) and the [exact disc results](radius-check.md). They stay fixed. This document states the new calculation before solving the remaining cases. The objective is a small checkable argument for each decision, independent of the stopping rule in the existing app.

## Scope

Use exactly the twelve **open** rows in the original continuous ledger. Generate their measured pitch samples and sampled straight paths from the existing simulations. Reuse the two candidate paths per pass and all three sound speeds, independently per pass. Keep the 20 km square, ±30 seconds, 250 m and two seconds, sample times, pitch limits and no outliers. No access to the planted answer while solving. No recordings, filings, aircraft identifiers or study site positions enter this calculation.

Use the represented binary input samples and coordinates as exact numbers. Work in the real-arithmetic version of the original model. The path between samples is a straight subsonic segment. Propagation must reach each observation within a supported segment and the Doppler factor must pass the pitch screen. One source level per pass may vary by the specified relative allowance. A common location and recording start must work for all passes. This is a conditional feasibility question. It does not address the accuracy of the signal tracker, how likely a solution is, or the validity of a physical assumption.

## Decisions and safeguards

Start from the whole domain. A previous search may only suggest the centre of a proposed cover or a trial point. Never assume a box was excluded correctly. A separate program must accept the numerical proof using integer arithmetic and rational comparisons before a decision counts.

- **Empty** requires a complete partition eliminating all explanations. If one pass fails for every path and speed, the joint fit is impossible.
- **Apart** requires actual fits with a separation over 500 m or four seconds, or a finite set of actual fits proving that no 250 m disc suffices. Equality is allowed. A check of three or fewer spatial witnesses suffices by the earlier geometric argument.
- **Bounded** requires one actual fit plus an exhaustive exclusion of all points outside one proposed disc and clock interval. The covering centre itself need not fit.
- Otherwise record **open**, including exhaustion, a rejected proof or an unsupported assumption. Do not silently drop rows.

Use no more than one million split or terminal nodes per final proof and no more than 90 binary splits down any branch. Working searches can try different centres, orders, partitions, and witness proposals. Keep a digest and verification counts for every case. Record unsuccessful attempts or changes to this design. Report the exact denominator, every outcome, supporting constraints and cost in nodes. Do not equate a two-dimensional branch or a sample-pair test to a three-dimensional box in the previous calculation. Numerical commands may take time.

## Remove an unobservable direction

For an ideal horizontal path, let **A** be its position in the horizontal plane at time zero, **v** its velocity and h its height. Put M = **v** · **v**. Let **p** be the recording position and b its clock shift. Write

    z = v · (A − p) + M b
    q = det(v, A − p)

Here det is the signed area of the parallelogram. Its sign disappears from the pitch. At sample time t, set X = z + M t and k = 1 − M/c². The Doppler factor is

    D = (1 − X √M / √(c² X² + (c² − M)(q² + M h²))) / k.

The same position translated along the path by **v** times a time shift and the clock shifted by that amount leave z and q unchanged. A single straight path needs only two quantities for a pitch test. Projecting onto a containing rectangle in z and |q| can prove exclusion without any subdivision along this unobservable direction. We can even ignore the path endpoints for exclusion. A witness must go back to the original domain and check support.

D decreases with X. Its extremum in |q| is at a boundary chosen according to the sign of X. For a rectangle get outer bounds on D at each sample. In a common position and time box, enclose the two projections for each path. If the smallest possible corrected frequency at one sample exceeds the largest at another multiplied by (1 + allowance)/(1 − allowance), no carrier level can fit. A rejecting leaf can cite **just those two samples** for each rejected hypothesis. The two samples need not themselves identify a trajectory. One sample can also prove a strict screen failure.

## What the proof needs to check

Allow a nominal straight path to simplify the rational arithmetic. The input trajectory consists of many segments with small rounding differences. Verify an explicit bound between each segment extended to all observation times and the nominal line, including velocity and height. Widen every factor range for that error and for square-root evaluation. Reject paths outside this bound. Verify exact measured frequencies from their represented input values, cover endpoints, clock and position units, every path and candidate sound speed, and a shared position and clock for positive witnesses. For each actual fit verify the whole sampled sequence including positive arrival support and the strict factor screen. Check that children cover their parent, all leaves have reasons and no extra instructions remain.

Test the checker with damaged proofs. Include a changed input sample, missing leaf, wrong sample pair, insufficient disc, unsupported witness and wrong speed or path coverage. Compare to the original predictor at witnesses and to independent arrival calculations. A proof checker is still software. Separate exact arithmetic, human derivations, test coverage and machine-checked theorems in the report. This procedure cannot turn a simulated result into a field trial.
