# A 39.4 metre circle that contains no fit

[Inspect the decisions](https://nazeeh111.github.io/Skyharmonic/explorer.html#proofs) · [Derivation](projection-math.md) · [All 480 results](../results/projection.json) · [Reproduction](reproduction.md)

The simulation numbered 705 has two sounds from one stationary recorder. At ±0.25% pitch variation the earlier search left **103 tiny boxes** that could all fit within 39.4 m and 0.279 s. No tested point passed. The independent check below starts again with the whole square. **It rules out every location and start**, including every point inside those boxes. The measurement model can exclude the true input even when the aircraft and recorder exist.

In the same scene, ±0.50% admits a small enough cover. A different failure appears at ±2%. Swapping just the second sound for one from another virtual recorder still gives a small cover. The calculation can answer an exact mathematical question even when the two recordings have no common origin.

## Results

The [original search](continuous-check.md) classified 468 comparisons and left 12 unresolved. Replacing the enclosing circles with [exact finite geometry](radius-check.md) resolved none of those twelve. Changing how the pitch constraints are checked resolved all twelve. The verifier agreed with all 468 earlier decisions. For each comparison the domain is a 20 km square and a continuous clock shift of ±30 seconds. A bounded answer requires both a verified fit and a common point and time within 250 m and two seconds of every admissible explanation.

| Test | Comparisons | No compatible fit | Too far apart | One cover | Unresolved |
| --- | ---: | ---: | ---: | ---: | ---: |
| First only | 72 | 22 | 50 | 0 | 0 |
| Two passes | 120 | 76 | 33 | 11 | 0 |
| Pitch drift | 72 | 51 | 18 | 3 | 0 |
| Track removed | 72 | 70 | 2 | 0 | 0 |
| Swapped sound | 72 | 57 | 12 | 3 | 0 |
| Two hours late | 72 | 72 | 0 | 0 | 0 |
| **Total** | **480** | **348** | **115** | **17** | **0** |

These counts repeatedly use 24 generated scenes at several pitch allowances. In 263 comparisons an entire pass was incompatible with all supplied paths, even using a relaxed projection. In 13 the final rejection used the full position and time domain. The remaining 72 exclusions were easy time controls. In 115 comparisons two confirmed explanations were too far apart. The 17 covers include three swaps.

## How one pair of samples can rule out a region

Start with a candidate flight and speed of sound. Correct each measured frequency by the Doppler factor for a possible recorder and clock. Every corrected sample needs to lie within the chosen percentage of one common pitch level. This test depends on the **lowest and highest** corrected frequencies. [Hear two such moments](https://nazeeh111.github.io/Skyharmonic/#moments) in the app.

For a whole interval of possible locations and clocks we can bound the smallest and largest corrected frequencies that *each sample* could have. If even the most favourable values for two samples disagree too much, they disqualify the candidate throughout that interval. Discard the interval only after accounting for all candidate flights and all three speeds on at least one pass. Different candidates can fail on different samples.

Shifting the start by one second and moving the recorder by the distance and direction of a second of straight flight leaves the predicted pitch history unchanged away from the endpoints. A test that rules out all such possibilities together can replace many subdivisions of that direction. For one nominal horizontal path the checker uses an along-track projection incorporating the clock and the unsigned perpendicular projection. It encloses the difference between that line and **every** reported segment. A positive example always has to return to an actual supported trajectory at one common position and clock.

For the surviving combinations the proof starts at the full three-dimensional domain. Binary splits cover both sides including their common boundary. A leaf can end with an exclusion or, when a fit has been confirmed, by showing that a proposed spatial disc and time interval contain the whole box. Extra and missing instructions both fail verification. See the [integer bounds and physical assumptions](projection-math.md).

## Every previously open comparison

| Scene | Test | Limit | Final argument | Projection nodes | Space and time nodes | Two-frame tests | One-frame screens |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: |
| 103 | First only | ±2.00% | One pass excludes | 254 | 1 | 106 | 24 |
| 104 | Two passes | ±0.50% | One pass excludes | 168 | 1 | 72 | 15 |
| 104 | First only | ±0.50% | One pass excludes | 168 | 1 | 72 | 15 |
| 104 | Pitch drift | ±2.00% | One cover | 103 | 5417 | 3828 | 2860 |
| 107 | First only | ±0.50% | One pass excludes | 342 | 1 | 137 | 37 |
| 108 | Two passes | ±1.00% | One cover | 400 | 2481 | 2425 | 22 |
| 108 | First only | ±0.50% | One pass excludes | 174 | 1 | 80 | 10 |
| 701 | First only | ±0.50% | One pass excludes | 166 | 1 | 67 | 19 |
| 701 | Pitch drift | ±2.00% | One cover | 366 | 3205 | 2108 | 562 |
| 705 | Two passes | ±0.25% | Joint exclusion | 380 | 3079 | 1362 | 373 |
| 706 | Two passes | ±0.25% | One cover | 785 | 2483 | 1783 | 217 |
| 712 | First only | ±5.00% | One pass excludes | 372 | 1 | 138 | 51 |

The plane nodes include both internal splits and leaves, summed over the relevant path and speed combinations. A single space and time node means the root could be dismissed immediately using the preceding checks. For example, the first pass of scene 104 at ±0.50% originally stopped after 41,737 three-dimensional boxes. Its new rejection needs 168 plane nodes and one final root. This comparison describes argument size. Search time, proof time, node count and the earlier eight-way boxes have different units.

The largest complete proof used 7,229 nodes. No path through a tree exceeded 44 splits. The 480 arguments together used 88,206 projection nodes, 70,185 space and time nodes, 110,082 sample-pair tests and 17,647 single-frame screens. We verified 247 example points and checked the factors at 65,404 individual arrivals by an additional travel-time bisection.

## What the cover means against known truth

We fixed the [complete set of proof centres](cover-truth-design.md) before comparing these centres with the simulation keys. The same cases had informed prior experiments. This is an exploratory diagnostic. It does not meet a blinded protocol.

There were 14 covers from the 192 two-pass or pitch-drift comparisons with a common generated origin. All 14 met both targets, with distance at most 167 m and clock error at most 0.653 s. This subset involves only **ten distinct scenes**. In seven cases the exact planted position and clock failed the original pitch test on the generating paths. Being near the truth, being physically compatible with the simplified model and being able to cover that model's whole feasible set are different properties.

The three other covers involved swapped signals. None had a common origin. Assigning a location error to those pairs would misrepresent the experiment. No point is issued by this test in the other 463 comparisons.

| Scene | Test | Limit | Error at most (m) | Clock error at most (ms) | Planted pair fits | Within both targets |
| --- | --- | ---: | ---: | ---: | --- | --- |
| 102 | Two passes | ±0.25% | 19 | 65 | No | Yes |
| 102 | Two passes | ±0.50% | 19 | 65 | Yes | Yes |
| 104 | Pitch drift | ±2.00% | 53 | 106 | Yes | Yes |
| 104 | Swapped sound | ±2.00% | — | — | — | No common origin |
| 108 | Two passes | ±1.00% | 57 | 32 | Yes | Yes |
| 108 | Pitch drift | ±2.00% | 46 | 17 | No | Yes |
| 111 | Two passes | ±0.25% | 12 | 76 | No | Yes |
| 111 | Swapped sound | ±2.00% | — | — | — | No common origin |
| 112 | Two passes | ±0.25% | 34 | 50 | Yes | Yes |
| 701 | Two passes | ±1.00% | 167 | 610 | No | Yes |
| 701 | Pitch drift | ±2.00% | 133 | 375 | No | Yes |
| 702 | Two passes | ±0.25% | 11 | 3 | Yes | Yes |
| 705 | Two passes | ±0.50% | 122 | 653 | Yes | Yes |
| 705 | Swapped sound | ±2.00% | — | — | — | No common origin |
| 706 | Two passes | ±0.25% | 34 | 181 | No | Yes |
| 709 | Two passes | ±0.25% | 6 | 14 | No | Yes |
| 709 | Two passes | ±0.50% | 36 | 250 | Yes | Yes |

The error columns round up after exact threshold comparisons. The [key comparison](../results/cover-truth.json) includes every bounded result. JavaScript reproduces the original generation and checks squared distances as integers. Python independently reconstructs the three random draws and uses rational coordinates. No result here changes the probability map, answers from the field protocol, or judgments about real recording locations.

## Reproduce or challenge a proof

Run these commands from the scorer or source archive using Python 3.12 and Node 24.

```sh
python3 -S tools/check_projection.py
python3 -S -m unittest tests.test_projection
python3 -S tools/check_covers.py
node tools/cover-truth.cjs
```

The first command needs only Python. It consumes the [simulated proof bundle](https://github.com/nazeeh111/Skyharmonic/blob/main/results/projection-proofs.json). Each entry identifies generated inputs, a condition and a pitch allowance. The script compares the complete ordered case list, hashes each signal and verifies the inequalities without trusting the floating-point search. It rejects changes to allowance, path coverage, observations, nominal line, witness, centre, threshold or partition. Separate tests cover an acute triple, equal thresholds and odd subdivision widths.

Use `python3 -S tools/check_projection.py --inputs` to regenerate every sound, flight and measured pitch with Node. Use `--solve` for a slower replay of the full numerical search and every proof instruction. These options also run the arithmetic verifier. The [original twelve-case design](projection-design.md) preceded the first calculations. The [extension](projection-replay.md) followed the twelve results. Candidate centres and examples could use earlier numerical hints. They never use the simulation key. The proof trees are always checked from the full domain.

The initial review found that pinning pitch data alone left the case label and budget unconstrained. The release binds both, checks all ordered identities and tests changed labels. The proposer now counts both kinds of nodes together, stops before unsupported splits and omits redundant plane trees from separation proofs. The checker supports a three-point conflict, though a pair sufficed here.

**Scope.** These checks concern real arithmetic on the exact represented input values and the stated segment model. The original browser predictor has a small numerical endpoint tolerance. The proof uses exact support. Agreement on the earlier definite cases is an empirical observation. No end-to-end formal verification is claimed. This check uses generated, nearly straight horizontal flights. User recordings receive the more general exploratory checks in the browser and can remain unresolved. No field trial has been completed.
