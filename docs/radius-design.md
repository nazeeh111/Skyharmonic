# Can we check a coverage decision with just three points?

Exploratory numerical audit, 29 December 2026. The [continuous results](continuous-check.md) and its false precision examples are already known. Freeze the following question before calculating exact finite radii. The acoustic search, stopping rules, disjoint alternatives and output labels must stay fixed.

## Question and comparison

For the last complete level of each of the existing 480 searches, calculate two **exact squared spatial radii** on the finite search lattice. First use all tested compatible positions accumulated so far. Second use every corner of every surviving spatial square. Retain the observed time span and enclosing time interval separately. Empty searches have no radii. Without a tested fit there is no positive evidence for a bounded answer, even if all remaining boxes are narrow. Work entirely with simulated data. No readings, archive traffic or recorder locations are required.

The first minimum radius is a lower bound on the radius needed to cover every compatible acoustic explanation. The second is an upper bound since a disc containing a square's four corners contains the square. These are finite geometric facts conditional on correct classification of witnesses and exclusion of boxes. They do not validate a floating-point propagation calculation. The proposed spatial centre and start correction may be independent and need not themselves fit the sound.

Can these finite tests resolve any previously open outcomes? Among spatial conflicts, how many would be missed by a pairwise 500 m diameter test? Also record cases with a time span over four seconds and the number of witnesses needed to prove each finite radius. Report unchanged outcomes, uninformative sets, failures and numerical differences. Keep the original decisions as the main study.

## Proof obligation and implementation

All sampled coordinates lie on a lattice with 4,096 equal intervals over 20 km per axis. Use integers on [0,4096] including both endpoints. A candidate disc must come with a point, pair or triple from the input on its boundary. Require all points inside or on the circle. The centre must be a convex combination of the supporting points. To see why this suffices, take a weighted mean of squared distances to any proposed centre. This equals the candidate radius squared plus the squared separation of the centres. If all supporting points were in a smaller disc that identity would be impossible.

The support points have to be genuine witnesses for a lower bound and corners for an upper bound. Duplicates, exact ties, coincident and collinear points are permitted. Check with integer arithmetic after clearing all denominators. For a three-point solution with a zero coefficient keep the shorter support if possible. Retain the exact squared numerator and denominator in lattice units and the number of support points. Do not export witness positions or spatial indices in the outcome ledger.

Require the three-point weighted mean identity and the variance update to typecheck independently over the specified commutative ring in Lean. The geometric inference uses nonnegative weights and the order on the real numbers. These inequalities and the end-to-end numerical search are separate proof obligations. An independent exact check of finite instances must reject a shorter radius, a missing point, a wrong centre or a support outside the input. Recheck random small clouds by enumerating all possible support sets. Compare against the published scalar lower and upper bounds and raw decisions. Repeat from the generated signals. Publish no first-discovery claim about the enclosing disc problem.

## Corrections after review and before scoring

A missing interior point may leave the same radius and support. Test set identity before projection, using a digest of all three indexed coordinates for both sets. Recreate from the same generated inputs and independently reconstruct the final arrays before comparing those digests. Deleting an interior sample must change the digest, with no requirement that it change the geometry. Exact arithmetic can check a certificate for a given input. It has no way to establish completeness on its own.

Find the minimum support size by looking for antipodal points anywhere on the final circle. An acute triple on the boundary can coexist with a diametral pair. Test the diameter separately on all witnesses, including when the certificate used a triple. Compare squared quantities as integers. Use weak inequalities for the two target radii. A clock span of exactly four seconds is allowed. For empty and unsupported cases do not invent a radius of the physical explanation set. Report original and exact categories separately. Any contradiction of an earlier definite classification or any escaped witness invalidates the new audit.
