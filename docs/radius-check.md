# A circle can cover an empty set

[Interactive comparisons](https://nazeeh111.github.io/Skyharmonic/explorer.html#finite) · [Original 480 outcomes](continuous-check.md) · [Frozen question](radius-design.md) · [Exact squared radii](../results/radius.json)

The last boxes in scene 705 at ±0.25% fit inside **39.4 metres** of one position and within 0.279 seconds of one start. No tested point inside them passed the sound check. The finite geometry alone left this open. The [independent projection check](projection-check.md) subsequently ruled out all compatible points. Scene 104 at ±0.50% had the same problem, with an 88.1 m outer radius. An envelope around the remaining search can be tiny even when the sound has no admissible explanation.

## What improved

We recomputed the smallest covering circles on the **same finite sets** from each last completed level. The exact calculation tightened the lower spatial bound by up to 19.37 m and the upper one by up to 72.21 m compared with the rounded iterative bounds. Both largest gains occurred on first-pass tests at ±5% in cases already separated by kilometres. The largest upper change in a still-open case was under 24 m. The continuous search and its stopping criteria stayed fixed.

**No decision changed.** Of 480 comparisons, 340 ended empty, 115 had incompatible alternatives, 13 had a fit and a sufficiently small cover, and 12 remained open. The three misleading swaps stayed inside the targets. Counts pool repeated simulations at different pitch limits, with five settings on the two-pass arm and three elsewhere. They do not estimate population frequencies.

| Input | Cases | Empty | Apart | Bounded | Open | Clock span over 4 s | Three fits needed for exact inner radius | Three corners for outer radius |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| First pass | 72 | 16 | 50 | 0 | 6 | 49 | 5 | 33 |
| Both passes | 120 | 74 | 33 | 9 | 4 | 22 | 0 | 5 |
| Pitch drift | 72 | 51 | 18 | 1 | 2 | 11 | 1 | 5 |
| Track removed | 72 | 70 | 2 | 0 | 0 | 0 | 0 | 1 |
| Sound swapped | 72 | 57 | 12 | 3 | 0 | 9 | 1 | 5 |
| Two hours late | 72 | 72 | 0 | 0 | 0 | 0 | 0 | 0 |
| **Total** | **480** | **340** | **115** | **13** | **12** | **91** | **7** | **49** |

All 115 conflicts had a pair of compatible positions more than 500 m apart. In 91 the clocks also spanned more than four seconds. Of the 140 searches with remaining squares, two boundary points fixed 91 outer circles and three fixed 49. Of the 132 searches with tested fits, two fixed 125 inner circles and three fixed seven. The need for three points to determine the exact radius never changed the decision at 250 m here.

## All unresolved cases

Distances below use separate outward rounding to the nearest tenth of a metre. A dash means no verified fit. The upper limit would cover any possible fit inside the remaining boxes. In each of the four cases with a fit, the clock bound was already inside the two-second target. The spatial interval still straddled 250 m.

| Scene | Input | Allowance | Fits | Lower (m) | Upper (m) |
| --- | --- | ---: | ---: | ---: | ---: |
| 103 | First pass | ±2.00% | 0 | — | 4618.2 |
| 104 | Both passes | ±0.50% | 0 | — | 88.1 |
| 104 | First pass | ±0.50% | 0 | — | 4150.6 |
| 104 | Pitch drift | ±2.00% | 4,667 | 232.7 | 280.5 |
| 107 | First pass | ±0.50% | 0 | — | 4557.7 |
| 108 | Both passes | ±1.00% | 6,089 | 162.3 | 264.4 |
| 108 | First pass | ±0.50% | 0 | — | 4002.0 |
| 701 | First pass | ±0.50% | 0 | — | 4448.7 |
| 701 | Pitch drift | ±2.00% | 1,931 | 166.6 | 260.6 |
| 705 | Both passes | ±0.25% | 0 | — | 39.4 |
| 706 | Both passes | ±0.25% | 22 | 19.5 | 260.4 |
| 712 | First pass | ±5.00% | 0 | — | 5204.6 |

## Why two or three points suffice

For any verified point set, take a disc containing the entire set. Suppose there are boundary points with nonnegative weights summing to one whose weighted mean is its centre. At any alternative centre the weighted average of squared distances to those points equals the squared radius **plus** the squared distance between the centres. The greatest squared distance must be at least that average. No alternative centre can improve the radius. This familiar [minimum enclosing disc](https://www.ibr.cs.tu-bs.de/courses/ws2122/ag/otherstuff/smallest-disk-welzl.pdf) has a [support of at most three points in the plane](https://doc.cgal.org/6.0/Bounding_volumes/classCGAL_1_1Min__circle__2.html).

For the lower bound, use positions where the full pitch test passed. For the upper bound, use every corner of each surviving square. A disc that contains all four corners contains the square by convexity. Treat time separately using half the span of the verified times and half the span of the surviving intervals. A covering centre need not itself match. This test permits separate spatial and temporal choices for the common estimate.

In [one test](https://github.com/nazeeh111/Skyharmonic/blob/main/tests/disc.cjs) take the three offsets (52, 0), (−20, 48) and (−20, −48) in grid units of 20,000/4,096 metres. Each point lies 52 units from the origin. Weights 10/36, 13/36 and 13/36 give the origin as mean. The largest pair is 96 units apart, or 468.75 m. Each pair fits inside some 250 m disc. All three require 253.90625 m. Adding (−52, 0) preserves the radius but now a diametral pair suffices. The solver checks for that shorter support.

## Reproduce the calculation

Run these commands in the scorer or reproduction folder.

```sh
python3 -S tools/check_radius.py
node tests/disc.cjs
node tools/radius.cjs
```

The [Python recount](https://github.com/nazeeh111/Skyharmonic/blob/main/tools/check_radius.py) checks source hashes, rational comparisons, support counts, time spans, consistency with the earlier bounds and decision changes. The [disc code](https://github.com/nazeeh111/Skyharmonic/blob/main/web/disc.js) uses integer arithmetic after scaling the grid. It checks support membership, boundary equality, nonnegative weights, all-point containment and minimum support size. Tests cover 900 small sets against enumeration, 18 larger clouds, stricter radii, modified centres, missing support and coincident or collinear inputs.

The full [replay](https://github.com/nazeeh111/Skyharmonic/blob/main/tools/radius.cjs) regenerates the signals and independently encodes the final time-labelled boxes and fits. It checks their ordered digests before comparing every result. A missing interior point can leave a disc unchanged. Matching the radius alone would miss that error. The public file retains digests, squared radius fractions, diameters, spans, support sizes and outcomes. It omits position arrays.

[Lean](../proof/README.md) checks the variance and weighted distance identities. Real-number ordering, the program, the consistency of the sensor model and the floating-point classification of each box remain separate questions. All 480 inputs are simulations.
