# A cell and a second are one hypothesis

## Question

A map and a clock can each look convincing while a particular combination has no weight. How often does this happen in the teaching simulator? Can a list ordered by the actual joint fit convey the same amount of fitted evidence in fewer entries than one ordered by separate summaries? This is a diagnostic of a fixed model and its display. The model itself supplies the weights used to judge compression, so it favours the joint ordering by construction. Whether the simulated truth survives is a different question.

## Inputs fixed before the second group

Use the [simulator](simulation-design.md) and unchanged version 3.0 solver. Repeat seeds 101–112, then use 701–712, another sequence chosen before running this comparison. Keep the groups separate. The first group and the public introductory example have already been examined. Both groups are artificial and share assumptions about sound generation and propagation. There is no new field sample or preregistration.

For each seed, generate two 42-second passes eight minutes apart. Fit the first pass, then combine both at a common subcell sample and whole-second clock error. Do not send the simulator key or the seed to the solver. Report every seed and every refusal. With the first fit unchanged, repeat the second fit with its source removed, its sound replaced by that of the next seed in the group (wrapping within twelve), and all its tracks shifted two hours out of support. Count any combined answer to a control as a false match. Count second-pass qualifications separately. An unsupported time is a coverage control.

## Counting and ordering

Sum the nine position samples of each 312.5 m cell at each of the 61 clock offsets *after* fitting or combining. Count all shaded cells times all whole seconds from the displayed lower through upper endpoint inclusive. Count how many such pairs have strictly positive weight, and divide the sum of their weights by the weight across the entire grid. Retain ties, alternative regions and empty seconds. A zero means no retained sample under this model and grid. It cannot rule out a physical location.

Next use the full grid. Compare two ways to order pairs, by their joint weight or by the product of their cell and clock marginal weights. For each order, add entire equal-score groups until the list includes at least 90% of the original joint weight. Count every listed pair, including crossed combinations of zero joint weight in the product ordering. Keep actual mass, list length and inclusion of the generated cell and second. Count a truth hit only when the true pair has positive joint support. Ties can overshoot the mass target. Do not tune thresholds to match truth coverage. Summarize with medians over answered sessions and counts out of all twelve. Never interpret a weight or a pair count as a calibrated field probability, a position error or a gain in field accuracy.

The interface uses the first calculation. The ranking comparison is a separate illustration in the reproduction package. Neither calculation changes admission, maps, weights, clock bounds or the blind protocol.
