# How much clock error can one answer tolerate?

[Try the clock check](https://nazeeh111.github.io/Skyharmonic/#clock-test) · [Simulation plan](tolerance-design.md) · [Disk geometry](reach-math.md) · [Shared clock model](reference-design.md)

An analyst can keep every hypothesis on a map and still have to give one place and one time. A useful question is how much model weight a single answer could retain after **both** a missing flyover and a shared clock error. Fitting a new answer after the mistake becomes known would make this question much easier.

## The order of operations

1. Keep the original fit. If it declined, stop. Make one more grid per deletion, using the original time origin. Each grid gets its own normalizing total. When a deletion fails, its test is unavailable.
2. Pick a proposed centre and start. In each grid count the mass of samples within 250 m of that centre **and** within two seconds of that start after shifting all candidate times by a common amount.
3. Keep the smallest fraction across all shifts in the declared interval and all applicable grids, including the original.
4. Choose the place and time that maximize this smallest fraction. The complete-only comparison uses the same procedure with just the original grid. The choices are fixed across errors within one row. Different rows may pick different answers.

This allows the limiting grid and the limiting error to change together. The bias acts on the clock reference after fitting. Traffic errors that change the predicted pitch curve and elapsed-time errors within a clip are different problems. The result describes concentration on the weighted grid. It does not certify the location, authenticate a sound or supply a confidence level.

## Reducing a continuous error interval

Call the proposed time **t** and the unknown error **b**, both in seconds. An integer sample **s** qualifies when the distance from **s + b** to **t** is at most two. Equivalently compare **s** with the moving centre **u = t − b**. The 61 samples use seconds −30 through +30. Give all other integer seconds zero weight.

When there is no extra error, an integer centre includes five consecutive seconds. Some edge windows are shorter, and are contained in a full window. The original [nine disk footprints](reach-math.md) and 57 full windows suffice.

With a positive error bound, the centre moves through a closed interval. Between integers **j** and **j + 1** the four included samples are **j − 1, j, j + 1, j + 2**. At an integer the sample set contains both adjacent sets. Since weights are nonnegative, no integer breakpoint can make the result smaller than both adjacent interiors. At an endpoint it suffices to consider the adjacent interior actually reached.

For bound **d** the interval has length **2d**. Let **L** be that length rounded up to a whole number. Every possible interval crosses at least **L** consecutive open cells. Conversely, take a run of **L** such cells. A time at their midpoint reaches exactly that run for every bound greater than **(L − 1) / 2** and at most **L / 2**. This introduces half-second proposed times even though the fitted samples use whole seconds.

Constrain the answer to the original ±30 s. If a run starts at integer **j**, its midpoint is **j + L / 2**. Test only starts where that midpoint is in range. This loses no optimum. An allowed interval around **t** touches cells starting at the floor of **t − d** through the ceiling of **t + d** minus one. The first possible run starts no later than the floor of **30 − L / 2**. The last starts no earlier than the ceiling of **−30 − L / 2**. The two ranges therefore intersect. Cells below −32 or above 31 have no included samples. A zero optimum always stays zero.

Thus all positive bounds through six seconds have only twelve distinct tests. The first point, an exact clock, is separate. A jump at a half second is a mathematical consequence of sampling at whole seconds. It is not a measured physical discontinuity. Merely testing the two extremes can miss an empty interval in the middle.

## One sweep over all bounds

For a fixed disk and each open cell compute the included fraction in every grid. Keep the lowest fraction in that cell. The minimum over the run now handles both errors, because the two minima can be taken in either order. The best run of each length maximizes its minimum.

Read the 64 possible cell values from left to right. Keep indices of increasing height on a stack. When a lower height arrives, remove higher indices and record the contiguous span on which each removed height was a lower bound. Equal heights merge. The next smaller index to the left and the current index to the right bound the span. For each length from one to twelve that fits, offer the height if the allowed start range intersects the span. Every interval has a lowest value and is contained in the span for that value. Every offered height is achieved or exceeded by a valid interval. These facts give both sides of the optimum. Each index enters and leaves the stack once.

The spatial search can skip placements without an original sample. They score zero for every test. The same nine spatial footprints still suffice because adding a sample never lowers a fraction at any shift or deletion. We check each selected placement by returning to the original arrays. The displayed witness identifies one limiting grid and one actual shift at the midpoint of a limiting open cell. If several errors tie, there is no claim of a unique cause.

## Checks and an additional comparison

The browser uses floating-point weights, just as the original fit does. The [independent teaching check](../tools/tolerance_exact.py) reconstructs the stored single-precision products, translates all 41 distinct boundary patterns and compares exact integer sums. It tries every half-second proposed time, every bias discontinuity and an interior point on both sides. At half-second bounds a maximum can be attained at a half-second proposed time because all changes occur there and the closed tolerance contains its endpoints. [Small-cloud tests](../tests/tolerance.cjs) use circle intersections and explicit distances, including the four edges of the search domain. The [original study replay](../tools/check_nominal.cjs) compares the zero-error optima at the published precision, independently of which centre wins a tie.

As a secondary model check fixed before grading, compare four answers at ±1.5 s. Use the original supported grid point, the nominal complete-only centre, the nominal deletion centre and the centre chosen under both errors. Independently count the retained fractions from the fitted arrays at quarter-second shifts and every deletion. All four answers have whole or half-second starts. Their discontinuities are half seconds apart or farther, so this separate check includes all endpoints and all distinct intervening sample sets. Compare these modeled shares separately from errors against the synthetic key. A gain in worst-case model weight follows from the optimization itself. Any gain in actual hits requires evidence.
