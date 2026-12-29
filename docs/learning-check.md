# Does a learned rule know when the flight is missing?

[Try a held-out day](https://nazeeh111.github.io/Skyharmonic/explorer.html#learning) · [Design before scoring](learning-design.md) · [Predictions and coefficients](../results/learning.json) · [Recount](https://github.com/nazeeh111/Skyharmonic/blob/main/tools/check_evidence.py)

A model using six candidate features produced 24 extra joint hits in 20,480 repeated comparisons against a one-feature fit. The largest recording day lost 456 hits. The learned rule that trained with removals declined every voluntary decision. Its probability of a missing flight was less accurate under squared loss than an intercept-only model with identical track support. The map continues to use its original estimator.

## How to read the result

Each clock is an artificial perturbation of the supplied reading. Each flight is one of five candidates at fixed published references. Six fits hold out one recording day at a time. All paths and observations on that day are removed from fitting. Some of the competing paths in the test may have appeared in training. The selection of these recordings and the earlier results were familiar.

Training uses one positive and one omitted-flight example per training signal with nominal support. There are 33, 33, 32, 32, 27 and 18 such training signals respectively when holding out B1 through B6. The voluntary decision requires a screened signal and more than half the total weight on one path within two seconds of its highest-weight second. The [design](learning-design.md) gives the objective, masks, scales, publication controls and two extra comparisons requested in review.

| Method | First flight | Also within two seconds | Answers | Wrong | After removal | No-match squared loss |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Support only | 4,171 | 121 | 0 | 0 | 0 | 0.2476 |
| Original pitch RMS | 13,986 | 11,322 | 0 | 0 | 0 | 0.2840 |
| Phase refinement alone | 13,918 | 9,338 | 0 | 0 | 0 | 0.2885 |
| Four pitch features | 13,939 | 11,346 | 0 | 0 | 0 | 0.2824 |
| Four pitch and two amplitude features | 13,939 | 11,346 | 0 | 0 | 0 | 0.2824 |
| Six features, no removal training | 13,939 | 11,346 | 3,914 | 326 | 1,576 | 0.4122 |

The first two columns force a choice. The next three describe selective decisions. There are 20,480 opportunities in each condition, reusing 40 signals. The squared loss, also called a Brier score, uses the balanced nominal and omitted pairs with equal weight per signal. A constant 50% probability gives 0.25. All 35 signals with nominal support also retained a supported rival in every grouping, so conditioning on that requirement made no difference. These probabilities describe the constructed balance of examples only.

The fitted coefficients in every full fold gave positive weight to the original RMS and mean absolute log-pitch errors only. Power and amplitude can vary for many reasons other than range. A zero weight here says that the constrained fitting procedure did not use a feature on these training folds. There is no population-level conclusion.

## What the training change cost

Dropping the omitted-flight term led to voluntary answers from 17 distinct recordings. Six recordings contributed at least one wrong answer. Removing the paired flight gave 1,576 false answers, including one above 90% model weight. Swaps gave 1,196 false answers. The two-hour shift produced 36 answers in 13,185 contests with any temporal support, or 36 in 20,480 supplied contests. The reverse-order control yielded 110 answers. All other controls had at least one temporally supported candidate in every draw. All five models trained with omissions abstained in every control.

| Held-out day | Signals | Joint hits with RMS | Full model | No-removal answers | Correct | No-removal answers after path deletion |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| B1 | 3 | 321 | 798 | 647 | 590 | 247 |
| B2 | 2 | 686 | 660 | 553 | 514 | 104 |
| B3 | 3 | 1,279 | 1,279 | 559 | 559 | 265 |
| B4 | 3 | 700 | 681 | 567 | 506 | 173 |
| B5 | 11 | 3,484 | 3,532 | 1,213 | 1,142 | 404 |
| B6 | 18 | 4,852 | 4,396 | 375 | 277 | 383 |

## Phase measurement

The standard tracker identifies a line on a contrast-enhanced spectrogram. [Frequency reassignment](https://www.acousticslab.org/learnmoresra/files/augerflandrin1995ieee43.pdf) uses the local rate of phase change instead. The implementation keeps the original frame mask and uses the derivative of a Gaussian window. It accepted 2,939 local numerical refinements in 2,961 frames. Only 25 estimates met the additional requirement for an isolated tone, contributing at least 90% of local power. No whole archive recording met the conservative display gate, which requires such dominance on at least 90% of the retained frames. The unscreened refinement scores above include every accepted local numerical change, with the original frequency retained on a failed step.

The [generated twin example](geometry.md) was used to choose the correction window. It is useful for testing the implementation. Its improved measurement has no demonstrated benefit on these field-like clips. The public app keeps phase refinement optional inside the pitch sensitivity test for a qualified pass. The learned weights never enter the release estimator.
