# The right pair can lose in a larger set

[Match the full set](https://nazeeh111.github.io/Skyharmonic/explorer.html#lineup) · [Two sounds](specificity-check.md) · [Missing flights in published data](roster-check.md)

Select **Whole curves** in the new simulations. Look at forecast 9207. It is matched to sound 9221. The right answer is 9207. Every one of the 289 ways of removing another forecast and another sound leaves that wrong link in every best assignment. Choose **Forbid this link**. Follow the chain of other links that must move to make a better alternative possible.

The same score selected the correct assignment in 135 of 153 separate **two-sound** challenges. A complete assignment recovers just **one of 18** correct links. All four links that survive every permitted deletion are wrong. Stability describes dependence on the supplied alternatives. It cannot establish that a model describes the sound.

## Three different questions

1. If only two forecasts and their two true sounds are in play, which pairing scores higher?
2. Which sound does one forecast prefer when all sounds compete and any number of forecasts can use the same sound?
3. If every sound must go to exactly one forecast, which complete assignment has the largest total?

A three-way example explains the difference. The numbers below are scores. Higher is better.

| Forecast | Sound A | Sound B | Sound C |
| --- | ---: | ---: | ---: |
| A | 0 | 2 | −3 |
| B | −3 | 0 | 2 |
| C | 2 | −3 | 0 |

The original assignment scores zero. Every swap drops its score to −1. But giving B to A, C to B and A to C scores six. Every link is now wrong. Even perfect results on the first question cannot guarantee success on the third.

## Every test, including disagreements

This is an exploratory analysis of the same two [frozen simulation matrices](specificity-design.md). Both groups have 24 scheduled cases. The earlier group has 23 usable forecasts and the newer group has 18. No simulation has been added or removed to run this analysis. The two whole-curve rows use different scores. The gain subtracts the traffic-only score and the direct score does not. All the complete optima in these tables are unique.

| Group | Score | Correct complete links | Stable links | Wrong stable links |
| --- | --- | ---: | ---: | ---: |
| Earlier | Interval gain | 4 / 23 | 5 | 5 |
| Earlier | Whole-curve gain | 10 / 23 | 6 | 4 |
| Earlier | Direct interval | 2 / 23 | 6 | 5 |
| Earlier | Direct curve | 12 / 23 | 3 | 0 |
| Newer | Interval gain | 4 / 18 | 3 | 0 |
| Newer | Whole-curve gain | 1 / 18 | 4 | 4 |
| Newer | Direct interval | 7 / 18 | 5 | 2 |
| Newer | Direct curve | 7 / 18 | 2 | 1 |

A uniformly random complete assignment has one correct link in expectation. The 289 or 484 deletions per link reuse the same scores. An intact full set is an artificial condition. When two removals are from different cases, the remaining set includes a forecast whose sound is absent. Some error then becomes inevitable under forced matching. Leave an unmatched recording open in a real workflow.

## Finding alternatives without resolving every table

Use integer scores in millionths. The browser finds one optimal permutation using a shortest augmenting path solver. Number each sound by the forecast that currently owns it. The cost of moving forecast i to the sound owned by j is its old score minus its score with that sound. An entire directed cycle now represents a legal reassignment. Every permutation decomposes into cycles. Optimality makes every cycle cost nonnegative, though an individual move can be negative.

Compute the smallest path costs between all forecasts. Forbid one link at i. The lowest possible loss equals the cost of the cheapest cycle through i. Try each possible first step i to j and add the shortest return from j to i. A zero minimum means the full optimum was already tied at that link. The interface traces a minimizing cycle and shows the changed rows.

Now remove forecast r and the sound owned by s, keeping the link being tested. Every remaining assignment is an open path from s to r together with disjoint cycles. Dropping all cycles never increases cost. Conversely, any simple path from s to r gives a feasible reassignment. Thus the best revised assignment costs a shortest path from s to r, apart from a constant due to the dropped row. When r equals s the path may be empty.

Suppose the original link at i was required. Then i is on no zero-cost cycle. A shortest path can pass through i exactly when the shortest cost from s to r equals the sum of the shortest costs from s to i and i to r. In the equality case concatenate the two paths. Any repeated vertices can be removed at zero cost, and no such removal can take i out of the path. If equality fails, every best reassignment retains the link. This tests all permitted deletions using one distance table.

## Reproduce

Run `node tests/lineup.cjs` for all 512 binary tables of size three, 60 signed test matrices, explicit ties, omitted rows and columns, and the numerical counterexample. Run `python3 tools/check_lineup.py` with NumPy, SciPy and Node for the independent check. It solves the full problems, all row and column deletions, and each applicable edge exclusion directly. All 58,838 optimization calls agreed with the browser results. The [assignment ledger](../results/lineup.json) gives the chosen zero-based sound index, the cost of forbidding the link in millionths, and the number of deletions retaining it in every optimum. Each group follows the four score rows in the table above. The [original matrices](../results/specificity-new.json) contain only generated cases. The [earlier matrix](../results/specificity-discovery.json) supplies the second group. No timing or geographic investigation is part of this check.
