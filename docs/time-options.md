# Could another equally good start have worked?

This is a follow-up to the [clock check](tolerance-check.md). It was designed after the comparison of 11 and 6 time-and-place hits at ±1.5 seconds. It cannot turn that exploratory result into independent confirmation. The original [experiment](tolerance-design.md), the choices and the hits stay fixed.

## A different question

The clock check picks one answer. Ask instead for **every start** that can reach a specified model share at some place. The place must stay fixed across all shifts and deletions at that proposed start. A different start can choose a different place. Include disconnected windows and isolated instants. A whole interval of good clock answers need not work at one common location.

For the 64 existing synthetic cases, focus on the original three-pass answers. Check the two-pass cases separately. For each retained case, evaluate the best possible share subject to each possible start. Compare all maxima with the original sealed shares. Recompute the largest attainable share at the original grid time, allowing the place to change. Ask whether a tied optimum could have hit the time target, even if its chosen answer missed. Include the missing-flight, swapped-sound and wrong-time controls in the numerical cross-check. Never interpret a control as a valid location.

## Finite representation of all start times

Use bounds d of zero through six seconds, spaced by half seconds. At positive d let L = 2d. For an effective centre in the open cell from j to j + 1, sum four samples, j − 1 through j + 2. At each disk take the smallest share over the original grid and the deletion grids. Store that number for every open cell.

When the proposed start is j + L/2, the error range reaches exactly L such cells, starting at j. Any proposal strictly between j + L/2 and j + L/2 + 1 reaches **L + 1** cells starting at j. Its score uses their minimum. All proposals in that open interval have identical included samples. With an exact clock, integer proposals use five samples and the open intervals between them use four. Set any score requiring a wholly empty cell to zero.

For every length from one to thirteen, compute minima over consecutive cells **at a fixed disk** and then maximize separately at every starting index. This order keeps the placement fixed through the error interval. A minimum of the best placements at separate times would give a misleading upper bound. The [nine spatial masks](reach-math.md) remain sufficient at each proposed time. A separate, sparse implementation scatters each observation to all disks that could contain it. Only disks touching the full grid can have positive weight.

One score per half second from −30 through +30 suffices. Alternate between the exact breakpoints and the midpoints of open intervals, according to whether L is even or odd. A qualifying open interval includes its endpoints because they can only admit more weight. Join contiguous qualifying intervals at their common endpoints. Retain isolated qualifying points. Clip the first and last intervals at ±30 seconds. An exact integer clock shift can meet a boundary that a neighbouring shift misses. Including nearby times by rounding would give an incorrect interval.

## Checking ties

Use a conservative numerical definition of a tie. Include starts within one billionth of the optimum, in absolute model share. The rounding and floating-point tolerance are much smaller than the displayed resolution. If the optimum is zero, report that there is no positive solution. For an operator-selected minimum such as one half use the unrounded share and apply no near-tie tolerance.

For the exploratory comparison at ±1.5 s, the time target must hold throughout that same range. A proposed start therefore needs to be within half a second of the simulated key. Intersect this interval with the set of optimizing starts. If they do not intersect, changing only the tie rule cannot rescue a hit on this model. A nonempty intersection establishes time compatibility only. It says nothing about whether any such disk contains the true position. As a second measure, report how much model share would have to be sacrificed to keep the original supported time, even with unlimited freedom to move the summary disk within the declared square.

The new calculation uses only anonymous joint grids. The simulation replay reads the keys only for grading. The report contains no raw audio, coordinates, flight labels or absolute times. Earlier conclusions and acceptance decisions remain unchanged.
