# When crossing flights share a sound

## Proposition

Under the [stated hypotheses](geometry-question.md), the two dot products and equality of the two nuisance parameters per path are necessary and sufficient. Two crossing tracks can leave a whole family of indistinguishable pairs across the region. Even arbitrarily many distinct directions can share one such pair. Within this model one suitable additional path can remove the ambiguity.

## Why four samples are enough in the ideal model

For a path let s₀ = v · (p − o) / V² be the time of closest approach. Let r be the slant range there, with r² = h² + |o + v s₀ − p|². Write t for elapsed receiver time and u for emission time measured from closest approach. With x = t + b − s₀ and β = V/c between zero and one, the propagation equation is

    x = u + √(r² + V²u²) / c.

The right side is strictly increasing from negative to positive infinity. The causal solution is u = (x − √(β²x² + (1 − β²)r²/c²)) / (1 − β²). A constant emitted frequency produces received pitch F times du/dt. Put τ = s₀ − b, A = F/(1 − β²), B = r√(1 − β²)/V and Q(t) = (t − τ)² + B². Thus

    y(t) = A [1 − β (t − τ) / √Q(t)]
    y′(t) = −A β B² / Q(t)^(3/2).

Everything in A, β and B is strictly positive. If two curves agree at four distinct times, Rolle's theorem gives at least three distinct zeros of the difference of their derivatives. Write K = A β B². At these zeros Q₁ − (K₁/K₂)^(2/3) Q₂ vanishes. It is a polynomial of degree at most two, so vanishes identically. Both quadratics are monic, hence the ratio is one. Their remaining coefficients give identical τ and B. Equality of K gives equality of Aβ. Equality at one of the original samples now fixes A, hence β, c, F and r. This is a uniqueness argument. Recovering these parameters stably from noisy data is a separate problem.

Three samples can fail for one path when both c and F are unknown. Take equal A, τ = 0 and sample at −1, 0 and 1 seconds. Use (β₁, B₁²) = (1/3, 1) and (β₂, B₂²) = (1/2, 7/2). Both β/√(1+B²) values agree. At two seconds they differ. These parameters are realizable on one line with the same V and height V times one second, and with different cross-track distances chosen to give r = VB/√(1 − β²). The two carriers are A(1 − β²). This example makes no assertion about the size of realistic weather changes.

## The geometry

For emission time s the squared slant range in the second explanation at s + T minus the first at s is

    |o + v(s + T) − q|² − |o + vs − p|²
      = (2o − p − q) · e + (2s + T) v · e.

The heights cancel. This identity is zero for all s exactly when both coefficients are zero. From the pitch calculation, equal τ and r imply that the two closest approaches differ by T and their squared ranges are the same parabola after translation. This proves necessity. Conversely the two conditions give the same slant range at corresponding emission instants. With equal c the arrival times also differ by T. Differentiating gives identical pitch for equal F. Apply this to each assigned pass.

For T = 0 the first condition requires z perpendicular to every velocity. Two nonparallel velocities force z = 0. For T ≠ 0 write w = z/T and m = (p + q)/2. Now every velocity lies on the velocity-space circle

    |v − w/2|² = |w|²/4.

For each v either v = w or its line must contain m, since the nonzero vector e is perpendicular both to v and to o − m. The exception v = w permits a parallel displaced line. Conversely these circle and line conditions suffice. For two nonparallel velocities the two linear equations v · w = |v|² uniquely determine a nonzero w. Taking m at the intersection of their extended lines works. Then p = m − T w/2 and q = m + T w/2 give a pair for every nonzero T allowed by the region, clock and trajectory supports. Only positions that meet these conditions have a twin. This construction gives no frequency estimate for such cases in real traffic.

Additional velocities on that same circle and through the same midpoint preserve the ambiguity. A velocity off the circle breaks it. With two nonparallel velocities already fixed, such a third velocity excludes every distinct receiver and clock pair in the ideal model for those assigned flights. A new heading need not break a tie. For a unit heading n, a tie requires the positive speed V = n · w. A perpendicular or opposing heading always breaks it. Other headings still require the line condition.

## An exact example

Take an eastbound and a northbound flight with equal speeds 78.125 m/s. Both cross the origin at their respective reference instants. Use m = 0, w = (78.125, 78.125) m/s and T = 36 s. The two positions are (−1406.25, −1406.25) m and (1406.25, 1406.25) m. The two start corrections are −18 and +18 s. Both positions are inside the 20 km square. They are 2812.5√2 m apart. Any point estimate must miss one by at least half that distance, and any single clock estimate misses one by at least 18 s. A third velocity equal to w still fits. Turning it a right angle makes its dot product with w zero, so it fails the circle test.

This example concerns the specified pitch measurements. In the special case of isotropic direct-path pressure proportional to sin(2πFs + phase) divided by range, the two predicted pressure sequences also coincide if F T is integral for each source. The example can use integer hertz. This does not assert that two outdoor recordings are identical or that a real engine behaves as a stationary tone.

## Synthetic sensitivity and measurement

[Open the interactive experiment](https://nazeeh111.github.io/Skyharmonic/#twins). The initial velocities are east, north and their vector sum. Each plane crosses the origin 24 s into its own reference interval. Heights are 1,040, 1,220 and 1,450 m. The underlying tones are 237, 184 and 219 Hz. The three 56 s recordings are eight minutes apart. Nothing is retrieved from an aircraft or a microphone.

Compare the third path under all 181 counterclockwise turns in one-degree steps. Sample at 222 quarter-second centres, starting at 0.375 s. The peak gap keeps the same 219 Hz source in both explanations. The [shared allowance](allowance-check.md) permits independent source frequencies. A larger shared requirement means the shapes are harder to confuse.

| Assumption | Turn with largest shared requirement | Required at that turn |
| --- | ---: | ---: |
| 333 m/s in both | 97° | 6.9835% |
| 340 m/s in both | 97° | 6.8361% |
| 347 m/s in both | 97° | 6.6955% |
| Smallest requirement among all nine pairs of speeds | 97° | 6.6448% |

The largest instantaneous difference occurs at 180°, about 150.4 Hz, where the shared requirement is only 3.7120% at 340 m/s. At 97° the peak difference is 110.4 Hz. At ±5% variation, the integer turns excluding a common curve are 55° through 146° inclusive at 340 m/s. They narrow to 57° through 144° when each explanation can pick one of the three sound speeds. This is an example-specific comparison. It gives no optimal angle for arbitrary traffic.

Independent Cartesian travel-time bisection and the closed form agreed to within a billionth of a hertz at 10,860 numerical test points. In the zero-turn example the maximum absolute pressure discrepancy on 688,128 independently generated pairs of samples was below 1.5 × 10⁻⁸ on the development run. The integer number of source cycles matters to this last comparison.

The unmodified pitch ridge required 3.37% variation at each of the two exact positions for the original three flights. With a 90° turn it needed 4.63% at A and 13.08% at B. An initial frequency reassignment with a 5% local capture limit still needed 3.13% at A on the turned example. After widening that capture limit on these same examples, the [isolated-tone reassignment](learning-check.md) recovered both zero-turn positions within the smallest positive 0.01% step. With the turn it needed 0.01% at A and 13.31% at B. Values above the interactive 5% limit were checked directly at the two positions. No field calibration follows.

The [Lean files](../proof/README.md) check the polynomial step, translated range criterion, velocity circle, exact counterexample and separating turn. See [Alejos and Muñoz](https://arxiv.org/abs/2308.08566) for classical Doppler phase analysis and the earlier [Pathak et al.](https://arxiv.org/abs/2611.12033) and [AircraftWitness](https://arxiv.org/abs/2611.08791) studies for related acoustic problems. The exact criterion assumes the assigned paths and repeated harmonic are known. Prior work on Doppler estimation and ambiguity is substantial. We make no priority claim.
