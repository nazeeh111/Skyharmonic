# What could fit between tested positions?

On 29 December 2026 the [24-scene check](limits-design.md) showed a concrete failure. At ±0.5% pitch allowance, six true positions with the planted second were compatible in the clean two-pass test. No corresponding centre and second survived. This follow-up is motivated by those outcomes. The same scenes are development evidence. Freeze this question, calculation and comparison before computing the new grid results.

## Inner and outer sets

Use the exact same trajectories, screens, samples, propagation support, clock seconds and sound speeds as the centre check. Preserve every tested centre and include the other eight points used in each cell by the ordinary likelihood. Keep the position and second coupled. A sampled fit demonstrates existence at that actual sample. Call a coarse cell and second witnessed when at least one of its nine points fits every pass at that second. The same point must work across passes. Choosing a different point per pass within the cell is invalid.

Use a separate conservative outer calculation for the entire continuous 312.5 m square at each whole second. A cell survives this relaxation if at least one path and sound speed per pass permits a common corrected pitch band over time. Different samples may use different locations inside the same cell in this relaxation, so some surviving cells may have no solution. Label surviving pairs without a sampled witness unresolved. Never add their weight to any likelihood. Never interpret the difference between counts as a probability.

## Derivation

For a straight segment at velocity vector v with speed V and sound speed c, use the vector R from the receiver to the aircraft if the segment continued to the observation time. Let a be the signed component along v and h the perpendicular distance to the line. Write β = V/c and k = 1 − β². By the [retarded arrival equation](geometry.md) the motion factor is

    d = (1 − β a / √(a² + k h²)) / k.

A stationary segment has d = 1. For each segment, first bound its possible arrival times by extending the two endpoint arrivals computed at the cell centre by the circumradius ρ divided by c. This follows from the triangle inequality. Take the union over potentially applicable segments. Allow extra time at segment boundaries to include the browser's endpoint tolerance. Never join a gap wider than 40 seconds.

Let b be the half-width in metres and n the unit velocity vector. Across this square, a varies from its centre value by at most b(|nₓ| + |nᵧ|). Perpendicular distance changes by at most ρ = √2 b. Clip the latter lower bound to zero. The quotient a / √(a² + k h²) increases with a. It decreases with h for positive a and increases for negative a. Take its extreme over this enclosing rectangle, allowing the full [−1,1] at indeterminate points. Include the constant segment case and expand the result for numerical guard bands. Intersect the enclosure with the allowed factor interval. At a sample time use the smallest lower and largest upper bound over available segments of that path. This deliberately allows more than the actual piecewise model does.

If d lies in [lᵢ,uᵢ] at measured frequency yᵢ, its corrected value lies between yᵢ/uᵢ and yᵢ/lᵢ. Set A = maxᵢ(yᵢ/uᵢ), B = minᵢ(yᵢ/lᵢ). The minimum required pitch allowance is at least max(0,(A − B)/(A + B)). Minimize this lower bound over path and speed per pass before taking the maximum over passes. This relaxed minimum can exclude a whole cell at a tested second. It cannot supply a positive match. Round bounds downward and sampled requirements upward on the 0.01 percentage point grid. Truncate above 5%. No statement about continuous time or locations outside the square. The real-arithmetic argument is separate from tests of floating-point code. Do not claim machine-certified rounding.

## Tests and stopping rule

Recount the original 24 clean scenes, first passage and combined, and the same drift, omission, substitution and two-hour controls at 0.25%, 0.5%, 1%, 2% and 5%. Compare the number of witnessed cell and second pairs, unresolved pairs and truth inclusion. Record the true cell with the true second for the clean and drift cases, compare with the exact injected-position diagnostic and retain substitutions with spurious support. The original centre counts must agree. At every setting enforce centre ⊆ nine samples ⊆ outer. Test corners, off-grid points, vertical motion, crossing a segment boundary, clipped support, zero speed, time gaps, zero fits and adverse trajectories. Audit each generating location after the searches. A sampled or planted fit outside the outer set invalidates the implementation. Freeze code and run once with each fixed input, then reproduce from a fresh run and record any corrections. No deployment threshold or prospective accuracy claim follows.

## Implementation clarifications after review

The browser predictor requires a speed strictly below the sound speed and a factor above 1/1.93 before the 0.50–1.55 check. The outer calculation may retain additional values down to 0.50. The browser uses the earlier available segment at shared endpoints with a 10 nanosecond arrival allowance. Use that predictor to verify witnesses. Enclose both adjacent segments within a 10 microsecond allowance. Allow an extra micrometre in projection bounds and 10⁻⁷ in the motion factor. Widen near-sonic enclosures to the full allowed factor range. Call retained pairs unresolved even when downward rounding alone retains them.

An exact 5% test in the initial centre implementation was one tick too high because of floating-point logarithms. Near tick boundaries, the revision compares the represented corrected frequencies by integer mantissas and powers of two. Recheck exact thresholds and adjacent binary values and rerun the full centre comparison before interpreting any differences. Retain the original comparison digest. Track planted-path inclusion as well as inclusion by any path.
