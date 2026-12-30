# Nine footprints suffice for a 250 m disk

[Try the instrument](https://nazeeh111.github.io/Skyharmonic/#reach) · [Trials and limitations](reach-check.md) · [Protocol](reach-design.md)

A clock reading can fit a different part of the map at each second. A small area on one chart and a tight clock on another cannot establish how much weight lies within both limits at once. We can instead ask for the greatest model weight a single answer could cover.

## What is maximized

The original comparison supplies weights on a 192 by 192 lattice and 61 clock corrections. The map displays groups of nine lattice positions. We retain them individually here. For a proposed place and start, add the weights of samples within 250 metres of that place **and** within two seconds of that start. Divide by the sum of all weights in the same comparison. This gives one fraction per comparison.

With all passes, find the largest fraction over all candidate answers. For the second calculation form every leave-one-pass-out grid, keeping the clock origin. At each answer take the smallest fraction across these grids **and the original**. Maximize that minimum. The answer stays fixed across comparisons. If a required grid has no fit, the second calculation is unavailable. An initially declined fit stays declined.

Both objectives are monotone when the covered sample set grows. Thus it suffices to find one actual disk containing every sample of any proposed disk, and one time window covering every discrete second of any proposed window. The replacement can include extra samples.

## Reducing the clock

Any closed interval of length four contains at most five consecutive integers. Slide it until both endpoints are integers, extending to five covered seconds where needed. At either end of the declared interval use the nearest full window. This leaves 57 windows. A user can still inspect the two clipped seconds at either end of the chart.

## Reducing the map

The lattice spacing is 20,000 / 192 metres. The radius in lattice units is exactly 12/5.

1. Begin with any set of covered samples. All centres that retain them form the intersection of radius-12/5 disks around the sample positions.
2. If only one position is covered, centring a disk on it suffices. Otherwise equal-radius disks around distinct sites cannot contain one another. A nonempty intersection must have a boundary point at which two of their circles meet. To see this, follow the boundary. If only one circle contributes, the entire disk it bounds would lie inside another disk of the same radius. An intersection consisting of a single point also requires more than one active boundary.
3. Translate one such boundary sample to the origin. Write the other sample as (i, j) and put d = i² + j². Their distance cannot exceed twice the radius. Hence 0 < 25d ≤ 576. The 68 possible oriented vectors include both choices of intersection up to translation and reversing the vector.
4. One possible centre is (i/2, j/2) + (j, −i) times the square root of (576 − 25d)/(100d). Every other covered lattice point is within 24/5 units of the origin. Checking the integer square from −4 to 4 in each direction is sufficient.
5. For point (x, y) the inclusion test reduces to the sign of a + b times that same square root, where a = x² + y² − xi − yj and b = 2(yi − xj). Check signs before squaring. All operations in the independent verifier use integers. No tolerance determines whether a boundary point counts.

Up to translation, 41 different footprints remain. If one is included in a translated copy of another, only the larger one is needed. Nine maximal footprints remain. One contains 21 points and can be centred at a lattice site. Eight contain 19 points each. Their centres can be chosen at the signed permutations of (9/25, 7/25) from a lattice site. Squaring distances in units of 1/25 gives a radius of exactly 60. The browser uses these integer tests.

The reduction still holds at the edge of the finite square. First extend the lattice with zero weights. If the integer anchor of a replacement disk lies outside the sample lattice, move that coordinate to the nearest outer anchor while keeping the fractional offset. Distances to every retained sample can only decrease, since each offset is strictly smaller than half a lattice step. Centres at the outer anchors plus those offsets are inside the declared square.

## What the calculation certifies

The nine spatial shapes and 57 clock windows suffice for the exact geometric search on the sampled weights. The solver skips placements with no positive weight in the original grid. Such placements cannot improve either nonnegative objective. The original grid has at least one positive sample, so a zero worst-case optimum also has a representative among the tested placements.

Weights and sums use floating point. The geometric reduction is exact. The reported fractions are numerical model summaries. A winning centre can lie between supported samples, and its time can fall between modes. It does not replace the supported point, establish truth or enclose all physically possible continuous trajectories. The [continuous pitch check](projection-check.md) tests a different question.

Run `python3 -S tools/check_reach.py` and `node tests/reach.cjs` to check all geometric cases and compare the app with a separate direct search over disk intersections and clock windows. The tests include ties, edge clipping, empty grids, separated alternatives and an example in which the best fixed answer changes after a pass is removed.
