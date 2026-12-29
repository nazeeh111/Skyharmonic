# How to check an exclusion in two samples

This derivation concerns the [twelve simulated searches](projection-design.md). The data are recovered pitches and positions represented as binary numbers. The nominal line is a device for enclosing **every segment**. The verifier checks the proposed line against the actual input track. The following argument uses the reals. The executable checks of its bounds use integer operations.

## Reduction

Let a path have horizontal velocity **v**, horizontal position **A** at emission time zero, height h, speed squared M and sound speed c. For a listener at **p** with start shift b, the vector **r** points from the listener to the aircraft extended to reception time t + b. Write

    X = v · (A − p) + M (b + t)
    q = det(v, A − p)
    k = 1 − M/c²

The scalar product of **r** with the extended velocity is X. Multiplying the squared length of **r** by M gives X² + q² + M h². The arrival equation, with positive delay d, is |**r** − **v**d| = cd. Solving the quadratic or differentiating emission time with respect to arrival time gives

    D = (1 − X / √(X² + (c² − M) |r|²)) / k
      = (1 − X √M / √(c² X² + (c² − M)(q² + M h²))) / k.

This is the factor taking emitted to received frequency. For fixed |q| it decreases as X increases. For fixed X it increases with |q| if X is positive and decreases if X is negative. These monotonicities apply only after the expression for |**r**| has been substituted. Use the corresponding endpoints of the enclosing rectangle for each frame.

A shift d in clock accompanied by a horizontal shift **v**d leaves both q and the sample-independent part of X invariant. The projection can ignore this direction when proving impossibility. For a common position and clock box, the two projections are affine before taking the absolute value. Bound each by its value at the centre plus and minus the sum of absolute coefficients times the corresponding half-widths. An absolute-value interval straddling zero has lower bound zero. No independence of the two projections is assumed.

## Error of the nominal line

The checker requires each actual segment to have constant height at least 800 m and speed below 220 m/s. It checks the same height floor and a positive speed less than 220 m/s for the nominal line. For each segment extended to time zero, require a sum of absolute position errors at most 10⁻⁷ m and a sum of absolute velocity errors at most 10⁻⁸ m/s. The measured sample times are (2i+3)/8 seconds for integers 0 through 479. All possible absolute arrival times in these coordinates lie between −30 and +151 seconds, with magnitude at most 151 seconds. Position errors there are below 2 × 10⁻⁶ m.

Set w = (**r** / |**r**|) · **v**. For nonzero vectors the distance between unit vectors is bounded by twice the distance between the originals divided by the smaller norm. Hence the absolute change in w is bounded by

    10⁻⁸ + 2 × 220 × 2 × 10⁻⁶ / 800 = 1.11 × 10⁻⁶ m/s.

The difference in k is at most 440 × 10⁻⁸ / 330² < 5 × 10⁻¹¹. On the rectangle |w| ≤ 220, k ≥ 1/2 and c ≥ 330, write

    D(w,k) = (1 − (w/c) / √(k + (w/c)²)) / k.

The absolute partial derivative in w is 1 / (c (k + (w/c)²)^(3/2)), less than 0.009. In k it is bounded above by 2/k² + |w/c| / (2k (k + (w/c)²)^(3/2)), less than 11. The resulting factor error is less than 10⁻⁷. Add this allowance on both sides independently for each frame. A change of segment within a box is covered because the same checks hold on every extended segment. Ignoring support can only enlarge the possibilities for a rejection test.

## Integer evaluation

Write G = 2³⁰ and L = 2²⁴. Represent nominal line coordinates and velocities in units 1/G, and spatial and temporal box coordinates in units 1/L. The two plane axes are scaled down by 128, with the same grid denominator L. The integer X and q in the factor test represent the physical quantities multiplied by G²L. Let m = G²M, H = Gh and C = G²c². The signed normalized term subtracted from one has squared value

    m X² / ( C X² + (C − m) (q² + m H² L²) ).

Bound its magnitude in units of 10⁻¹². Multiply the numerator by 10²⁴, divide by the denominator rounding down, and take the integer square root. This gives the floor in those units. The next integer gives an upper limit. Reverse endpoints for a negative sign. Subtract from one, multiply by C/(C − m), round out and finally apply the line allowance. This calculation never requires a floating square root or a logarithm.

## Reasons for excluding one hypothesis

Let f be the observed frequency. The strict lower Doppler limit in the original predictor is 1/1.93 = 100/193. The upper limit after the pitch screen is 1.55 = 31/20. An entire frame outside this interval excludes a hypothesis. Otherwise suppose that the factor is between l and u. All corrected frequencies lie between f/u and f/l. For relative allowance b, a single centre for the emitted pitch exists exactly when the largest corrected frequency times (1 − b) does not exceed the smallest times (1 + b). Consequently a strict failure can be established with indices i and j whenever

    f_i l_j (1 − b) > f_j u_i (1 + b).

The checker multiplies by positive denominators throughout. A single-frame rejection must cite the same index twice. Every candidate path and speed for at least one pass must be excluded before rejecting a box. A separate two-dimensional tree can eliminate a candidate globally. The proof for a shared recorder uses a three-dimensional tree for any remaining combinations.

## Existence and coverage

At a proposed witness reverse the conservatism. Check that *every* enclosed factor is within the screen. The largest f/l times (1 − b) must be at most the smallest f/u times (1 + b). Check both endpoint arrival times against the measured time range using squared distances and the sign of the time difference. The continuous track has no gaps. Its speed stays below c, so arrival time is strictly increasing and every intermediate arrival is supported.

The three-dimensional checker begins at the entire declared domain. Every binary split covers both closed children and retains their shared boundary. A terminal box can be covered only if the farthest corner is within 250 m of the proposed spatial centre and the farthest clock endpoint is within two seconds of the proposed clock. A verified fit must exist before accepting such a proof. For exclusion no covered terminal boxes are allowed. Requiring exact input identity and consuming the entire tree are separate from the arithmetic checks.

These statements concern the specified represented inputs and the conditional physical model. They do not imply a verified audio extractor, a verified program or a field accuracy guarantee.
