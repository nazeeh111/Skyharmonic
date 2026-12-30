# What if the flight is missing?

This is a secondary analysis of the 40 recordings already studied. The [ranking results](tournament-check.md) are known. The following experiment was specified before computing its results. Reuse the checked recordings, publisher-supplied fixed references, relative trajectory clocks, 24-second cuts and masks. Do not search for any location. Do not store real sounds, paths, score matrices, names or coordinates in public output.

## One artificial assignment exercise

Consider a labelled archive in which a list of recorded flyovers and a list of flight trajectories should correspond one to one. Each flight may be used at most once. This is meaningful as a catalogue quality check when duplicate matches are impossible. The recordings took place at different times. The exercise cannot describe simultaneous traffic or establish that the one-to-one assumption applies to an arbitrary recording.

Rotate 40 distinct starting clock errors through all 61 integer shifts. Draw the starting permutation from NumPy default_rng with seed 20261230. Each recording sees every error once. Each round sees 40 different errors. The matching routine gets only the bounded 61-second correction window for each sound. Give it independently permuted rows and columns, with no label or true time. Preserve the same order across methods within a round. Unsupported pairings are forbidden, including when all candidates fail. Resolve equal optima with SciPy's deterministic solver in the permuted order and separately count pairs present in **every** optimum.

Use three rules from the earlier all-clock comparison. Time support counts admissible corrections and returns the one nearest the nominal time. Pitch uses the best negative log of one plus relative pitch error in units of 0.005. The spectrum direction score rewards forward alignment relative to backward alignment. Use the same peak and clock selection as the original comparison. Round each resulting score to the nearest millionth before matching. Keep ties. Check eligibility and output clocks against the old table. The primary endpoint is joint flight and clock recovery within two seconds. Report the flight alone as well.

## A decision and its alternatives

First find the maximum number K of distinct legal pairs. Compare a maximum-score assignment of K pairs with the best independent candidate on exactly those same recording rows. Repeat with a smaller fixed number of answers, k = min(20, max(0, K − 1)). This ensures a feasible solution after removing any one flight. Report the number of unmatched recordings. A fixed budget forces choices and is not a fitted refusal threshold. Treat the three scoring rules as separate comparisons. Never compare their raw scores or select a rule on these data.

For a selected edge, check whether excluding it reduces the optimum or makes the requested assignment impossible. If so, it is necessary to that optimum. This is an exact property of the rounded table. Positive margins cannot establish the method is correct. A one-to-one solution may spread one error across many sounds. Also test mirrored frame order and paths two hours late as in the [earlier design](tournament-design.md).

## Delete each candidate in turn

In each ordinary round delete one of the 40 flights and solve the k-answer problem again. Do this for all 40 possible deletions. Grade only after solving. If the recording whose own flight has disappeared still receives a flight, count a false link. Also count the cases where that recording must receive some flight in every optimum and the cases where its specific wrong link is necessary. Report the full matched row totals, including failures, separately. No change in the number of answers is allowed after deletion.

For each initial k-answer link inspect all 39 deletions that retain that candidate. A stable link is required in the original optimum and every one of those revised optima. Report the total stable links and the number with the wrong flight or joint error. An empty stable set supplies no accuracy estimate. This deletion test differs from the synthetic exercise in which both a forecast and a sound are removed. These 61 rounds and their deletion tests reuse the same 40 recordings. No independent field trial or population confidence interval follows.
