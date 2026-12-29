# Check the exact algebra

[Mathematical argument](../docs/geometry.md) · [Lean module](FlightGeometry.lean) · [Independent application of the result](Check.lean)

The algebraic proof uses the Lean 4.36.0 standard library. There is no network or package dependency in the proof. With that toolchain already installed, run the following from the repository root.

```sh
mkdir -p .local/proof
cd proof
export LEAN_PATH="$PWD/../.local/proof"
lean -j1 -o "$LEAN_PATH/FlightGeometry.olean" FlightGeometry.lean
lean -j1 Check.lean
```

A toolchain managed by a version switcher may need the local version selected explicitly. The release checks used Lean 4.36.0, commit 611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9. No mathlib checkout is required.

The first module proves the translated squared-range identity, sufficiency and necessity of the two dot products, and the scaled circle equivalence. The algebraic step after Rolle's theorem takes cancellation as a hypothesis. The two example theorems use eighths of a metre so all velocities, coordinates and clock differences are integers. They prove exact translated range equality at the first three velocities and uniqueness after turning the third velocity by a right angle.

The acceptance file imports the compiled result and applies it to three explicit range comparisons, including all emission times. All seven axiom reports listed only `propext`, `Classical.choice` and `Quot.sound`. A local negative check that attempted to apply the 36 s equality at 35 s failed with a type mismatch. To repeat that negative check without altering the original files from the directory above, run

```sh
sed 's/(t+36)/(t+35)/g' Check.lean > "$LEAN_PATH/Changed.lean"
lean -j1 "$LEAN_PATH/Changed.lean"
```

Expect a failed application in the first example. Check the cause of the error. An unrelated build error is not evidence for the negative check.

The real-analysis step invoking Rolle's theorem, the acoustics, the continuous-position numerical bounds, the synthesized samples and the empirical results remain outside this formalization. Run `node tests/geometry.cjs --measured` and `node tests/turn.cjs` from the repository root for independent numerical checks.

## Radius identities

[Radius.lean](Radius.lean) derives two further algebraic facts used in the [finite radius audit](../docs/radius-check.md). Updating a weighted variance needs only the old mean, old variance, new point and mixing weight. For up to three points on a circle, the weighted sum of squared errors at any proposed centre equals the boundary radius squared times total weight plus a nonnegative displacement term when the coordinates are real and the weights are nonnegative.

The identity is valid in a commutative ring. Nonnegativity and the application to disc inequalities are additional real-number reasoning. Lean checks the polynomial identities, including the 52-unit radius example. Numerical propagation, sample completeness and program execution are outside the proof.

From the proof directory and with the same `LEAN_PATH` as above, run

```sh
lean -j1 -o "$LEAN_PATH/Radius.olean" Radius.lean
lean -j1 CheckRadius.lean
```

The [second application](CheckRadius.lean) uses explicit coordinates. The four axiom reports use only the same three standard axioms. Replacing 2704 with 2703 in a scratch copy of that check gave a type mismatch at the concrete obstruction. The original files were preserved.
