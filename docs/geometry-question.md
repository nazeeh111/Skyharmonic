# Can several crossing flights leave exactly the same pitch?

This is a geometry question about a synthetic stationary receiver, with a common additive clock error. It refines the [pitch allowance design](allowance-design.md). No recorder search, catalogue or empirical fit enters the claim. Written 28 December 2026 before testing the construction in the app.

## Question and boundaries

Fix a nonempty finite list of known straight, level, constant-velocity paths in a Euclidean horizontal plane. Each has positive height h, horizontal origin o and nonzero velocity vector v. Write V for its speed. For each assigned pass assume a single positive constant emitted tone F and one homogeneous constant sound speed c greater than V. These two unknowns may differ by pass and initially by proposed explanation. Propagation uses the finite travel time from emission. All times have the same unit and rate. Each trace contains at least four distinct exact positive frequency measurements at common receiver times in both explanations. Compare the same path and same harmonic between explanations. There is no phase, bearing, level or identity information.

Let p and q be two proposed receiver positions. Their proposed starts are b and b + T. A positive T means the same sample is assigned a later time in the second explanation. Let z = q − p. For each pass define e = T v − z. Is equality of the measured frequencies equivalent to equality of the tone and the sound speed between the two explanations, together with the two conditions

    v · e = 0                 (2o − p − q) · e = 0

for every path? In particular, do any two nonparallel paths always suffice to exclude distinct solutions? Can a third path fail to separate them? Does the four-sample condition for a single pass still work with three?

A counterexample to the proposed equivalence would comprise all the stated observations with unequal parameters or a failed condition, or equal parameters and both conditions with a frequency difference. A finite construction refutes a universal uniqueness claim. Exact equality differs from near equality in noise. No claim of precision for a surviving solution follows. This does not address sparse track gaps, clock drift, variable emission, unknown associations, terrain, echoes, wind or moving receivers.

## Investigation limit

Derive the continuous retarded-time model and its finite-sample implications. Audit the algebraic geometry, using an isolated proof checker where available. Test the analytic curve against a separate travel-time root solver, include at least one exact pair of crossing tracks and one additional separating track, rotate that third track over 181 integer angles, and check the finite numerical grid on the three supplied teaching passes and the 24 existing synthetic scenes. Keep any measurements after this question exploratory. Disclose invalid examples and every untested limit. Stop the proof portion after those checks or six hours of active proof development. Do not make claims of historical priority.
