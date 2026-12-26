# Which places and times fit together?

[Inspect a pair](https://nazeeh111.github.io/Skyharmonic/#pair-check) · [Compare the charts](https://nazeeh111.github.io/Skyharmonic/explorer.html#pairs) · [Replay a false match](https://nazeeh111.github.io/Skyharmonic/#swap) · [All 24 cases](../results/pairing.json) · [Design](pair-design.md)

A plane moves while its sound travels. A change in the assumed start second can move the plausible recording position along its path. A cell can fit one start time and have no support at another plausible second.

In the opening demonstration, the map shows **86 cells** and the clock interval contains **57 whole seconds**. Multiplying those counts gives 4,902 combinations. Only **238** have any retained weight. Together, those 238 account for **86.1% of the total model weight**. The map and time summaries each target 90% separately. Neither their intersection nor a specific pairing is guaranteed 90%.

Choose **Try a mismatch** to select a time supported elsewhere in the grid. Compare the shares for the cell, the time and the pair. **Best time here** selects the strongest second for this cell. The check uses the original grid and leaves the answer alone. A zero means no retained sample under these assumptions. It cannot rule out a real place or time.

## What the comparison measures

Every input here is generated. The first group repeats the twelve [earlier simulations](simulation-check.md). The second uses twelve additional case numbers fixed before this run. Both groups share the same sound generator, straight trajectories, clock model and grid. Neither group is a field trial.

For each case, fit the first pass alone. Next fit both passes using the same position sample and clock offset. Sum the nine samples within each 312.5 m cell only after combining the passes. For each fit, count the combinations of a shaded cell and a whole second within the reported interval. Also measure how much of the original fit falls inside both summaries.

| Cases | Passes | Answers | Median fraction of combinations with support | Median share of model weight inside both | Below 90% | Generated pair inside both and supported |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 101–112 | First | 12/12 | 5.00% | 83.02% | 12/12 | 12/12 |
| 101–112 | Both | 12/12 | 47.22% | 100.00% | 0/12 | 12/12 |
| 701–712 | First | 12/12 | 4.75% | 83.07% | 12/12 | 12/12 |
| 701–712 | Both | 12/12 | 52.78% | 100.00% | 1/12 | 12/12 |

Case 706 illustrates why the median needs a denominator. Its two summaries contained just 88.52% of the weight even though the group median was 100%.

## Two ways to make a shorter list

Start again with the entire fitted grid. Order all pairs by their joint model weight, or by the product of the two separate model weights. In either order, stop after a whole tie group takes the original joint weight to at least 90%. The counts below are medians across answered cases. Hits require the generated cell and second to appear together with positive support.

| Cases | Passes | Joint list length | Product list length | Weight retained, joint / product | Hits, joint / product | Empty entries in product list |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 101–112 | First | 240.5 | 4,918 | 90.06% / 90.09% | 11 / 12 | 94.96% |
| 101–112 | Both | 3.5 | 6.5 | 100.00% / 100.00% | 12 / 12 | 50.00% |
| 701–712 | First | 239 | 5,771 | 90.08% / 90.10% | 12 / 12 | 95.20% |
| 701–712 | Both | 3 | 5 | 98.00% / 100.00% | 12 / 12 | 38.75% |

The median within-case ratio of product to joint list length was 21.48 for a single pass in the earlier group and 22.07 in the additional group. With two passes the ratios were 2.00 and 1.67. These are ratios of list sizes at a fitted weight target. The joint ranking optimizes the quantity used to assess it. Ties can overshoot the target. **The shorter list lost the generated pair in case 103.** Neither empirical coverage nor field accuracy was held constant. The app retains alternatives in the original grid instead of replacing them with these lists.

## When a small area is wrong

Each control keeps the first pass fixed. The swapped second sound comes from the next case, wrapping within each group. In the omission test we remove its generating path. In the time test we shift all second-pass tracks by two hours. Those tracks have no temporal overlap, so this last comparison tests the coverage gate.

| Cases | Condition | Second pass qualified | Combined false answer |
| --- | --- | --- | --- |
| 101–112 | Swapped sound | 106, 109, 111 | 106, 109 |
| 701–712 | Swapped sound | 702, 704, 707 | 702 |
| Both groups | Source removed | 0/24 | 0/24 |
| Both groups | Wrong time | 0/24 | 0/24 |

**The original distractors were easier to distinguish than intended.** All 48 generating paths were lower than their alternatives. A rule that picked the lower path could identify every source without listening. The generating altitudes were 920–1,660 m and the alternatives were 1,800–5,300 m. The zero answers after removal are specific to this design.

The interface replays **case 106 with sound from 107**. It was selected after examining the failures. The ordinary solver gives an area of **0.20 km²** and an interval spanning **one second**. The two sounds have no common recorder. The warning comes from the known simulation setup. No detector of real-world swaps was trained or validated. Use the case selector to repeat the other failures.

### Can a wrong flight predict the hidden sound?

In a follow-up, we took all six swapped cases that qualified on the second pass. For each, we hid the middle third of the second clip and fit its two ends using the unchanged candidate tracks. We repeated the test with the original sound. These cases were selected after observing the results. This diagnostic cannot estimate a general error rate.

Entries show the number of frames supported by the flight and the smooth curve, respectively, out of 54 hidden frames. A flight is ahead when it meets the [support and margin criteria](prediction-check.md). No fit means the outer sections could not supply a prediction. The last column shows the area and time span from the full two-pass comparison with swapped audio.

| Original | Donor | Genuine second pass | Swapped second pass | Combined after swap |
| --- | --- | --- | --- | --- |
| 106 | 107 | 54 / 32 (ahead) | 54 / 26 (ahead) | 0.20 km², 1 s |
| 109 | 110 | 54 / 19 (ahead) | 54 / 22 (ahead) | 0.29 km², 4 s |
| 111 | 112 | 54 / 54 (ambiguous) | No fit | Decline |
| 702 | 703 | 54 / 54 (ambiguous) | 54 / 29 (ahead) | 0.20 km², 2 s |
| 704 | 705 | 54 / 34 (ahead) | 54 / 17 (ahead) | Decline |
| 707 | 708 | 54 / 12 (ahead) | 54 / 25 (ahead) | Decline |

The wrong flight won the hidden prediction test on **all three false joint answers**. It also won on two swaps that the full two-pass comparison declined. A hit means the predicted band met the 6 dB support threshold. The 0.75-second windows overlap, with a 0.25-second step. They are dependent observations. A win cannot authenticate a flight. Run `node tools/swap-audit.cjs` to repeat these six follow-ups. In the [replay](https://nazeeh111.github.io/Skyharmonic/#swap), choose **Test prediction** and **Reveal the sound** to inspect the second pass.

## Equal-height alternatives

[Try Mirrored flights](https://nazeeh111.github.io/Skyharmonic/#mirror). This separate counterexample uses the second and third built-in short clips. Give each original path a counterpart rotated half a turn around the centre of the square. Report times, speed and height stay identical. Rotate the virtual recorder the same way. Every source-to-recorder vector undergoes the same rotation as the velocity. Rotation preserves both distance and their dot product, so the emission time, travel delay and Doppler ratio agree. No algorithm observing only those quantities can distinguish the two explanations.

In 338 comparisons across the two generated clips, the paired delays and frequency ratios agreed exactly. The joint grid also agreed with its rotated copy at all 2,248,704 sampled positions and seconds. Multiple source assignments left four regions covering 0.9765625 km². The two opposite cells both had support at the true start second.

Choose **Remove true flight**. This drops only the original second path and keeps both waveforms unchanged. The model still answered. Its displayed area halved to 0.48828125 km² across two regions and the clock span stayed at 12 seconds. The generated cell disappeared while the opposite one remained. **Restore true flight** brings back all four alternatives. Run `node tools/mirror.cjs` to reproduce the construction and check all sampled pairs. This deliberately symmetric example shows non-uniqueness. It cannot estimate how often such traffic occurs.

## Reproduce offline

From a source, reproduction or scorer checkout, run `python3 -S tools/check_pairs.py` to check the saved decisions against the pinned row digest and source hashes. This detects edits but cannot establish the measurements independently. Run `node tools/pairing.cjs` to reconstruct the signals and repeat all 24 cases and 72 control decisions. The program accepts no audio, coordinates or location references. It checks all decisions against [the ledger](../results/pairing.json). The [reproduction guide](reproduction.md) explains how to save new checkpoints without overwriting the distributed results.
