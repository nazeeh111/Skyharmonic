# Does the rest of the spectrum help?

[Inspect a day](https://nazeeh111.github.io/Skyharmonic/explorer.html#spectrum) · [Design and signal checks](spectrum-design.md) · [Every recording and fit](../results/spectrum.json) · [Recount](https://github.com/nazeeh111/Skyharmonic/blob/main/tools/check_spectrum.py)

The primary test added a directional spectrum score to the single-line pitch model. **Both models recovered the flight and clock in exactly the same 11,322 contests.** In a secondary test, ranking with the directional score alone recovered the correct flight and clock on 403 additional comparisons overall. The first recording day alone contributed a net 425. Excluding that day would reverse the conclusion. These results do not justify changing the main matcher.

## What was compared

The same 40 published recordings and assigned reference points as in the [waveform study](waveform-design.md) give 512 partitions into groups of five. Each trial asks for a flight and an artificial correction to an approximate start within ±30 s. A joint hit needs the paired flight and a correction within two seconds of the injected one. Recordings are reused. The six recording days are held out in turn during training. A competing path can have been seen in training. A clock correction for a published path is a different task from locating an unknown recorder.

Doppler scales frequencies. On a base-two logarithmic axis, a common scale factor shifts the spectrum by a constant number of bins. Each pair of frames gives a predicted shift s. Compare the early spectrum with the later one shifted into alignment, taking their dot product C(s). The direct score averages C(s). The directional version averages **C(s) − C(−s)**. This second comparison asks whether the specified direction of motion fits better than its opposite. It cancels identical spectral patterns because their autocorrelation is even. A sound with a different source scale but the same predicted ratios has the same shifts. A very small shift is difficult to recognize this way.

The new score requires no estimate of the carrier frequency. It still uses the pitch tracker's retained frame times, support mask and signal screen. We held those fixed in all models. Candidate support was checked against the RMS reference at each frame sequence, path and clock correction, including reversed and two-hour tests. The ranking uses the same model family and normalization as in [the held-day experiment](learning-check.md). Nonnegative feature weights are learned separately on each set of five training days.

## Forced choices

Each row uses 20,480 contests from the same 40 recordings. Gained and Lost count joint decisions that differ from the pitch-only baseline on **the same trials**. Reversal evaluates the motion at reversed times. Loss is the squared probability error for a missing flight, balanced between paired and removed cases with supported alternatives. It averages over 35 recordings. Lower values are better.

| Ranking inputs | Flight | Joint | Gained | Lost | Reversed flight | Reversed joint | Loss |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Pitch RMS | 13,986 | 11,322 | 0 | 0 | 4,521 | 0 | 0.2840 |
| Direct alignment | 14,402 | 11,253 | 1,233 | 1,302 | 4,561 | 0 | 0.2651 |
| Directional alignment | 14,104 | 11,725 | 1,299 | 896 | 4,167 | 0 | 0.2539 |
| Pitch and direction | 13,986 | 11,322 | 0 | 0 | 4,500 | 0 | 0.2841 |
| Upper octave | 9,294 | 6,049 | 1,460 | 6,733 | 3,265 | 109 | 0.2747 |
| Pitch and upper octave | 13,986 | 11,322 | 0 | 0 | 4,531 | 0 | 0.2842 |
| Pitch and direction, no omissions | 13,986 | 11,322 | 0 | 0 | 4,497 | 0 | 0.4183 |

The combined model learned positive directional weights in all six fits. They were too small to change a joint hit. On its own, directional alignment increased joint recovery on nine recordings and reduced it on six. Its loss of 0.2539 exceeded the earlier fitted support-only baseline of 0.2476. The direct alignment obtained more first-place flights and fewer joint hits than the directional comparison. The clock criterion changes which model looks best.

| Held-out day | Recordings | Pitch | Direction | Gained | Lost | Upper octave | Combined |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| B1 | 3 | 321 | 746 | 512 | 87 | 641 | 321 |
| B2 | 2 | 686 | 694 | 52 | 44 | 591 | 686 |
| B3 | 3 | 1,279 | 1,425 | 146 | 0 | 375 | 1,279 |
| B4 | 3 | 700 | 677 | 0 | 23 | 213 | 700 |
| B5 | 11 | 3,484 | 3,395 | 48 | 137 | 2,395 | 3,484 |
| B6 | 18 | 4,852 | 4,788 | 541 | 605 | 1,834 | 4,852 |

The upper octave spans 650–1,300 Hz, while the full band starts at 81.25 Hz. In 36 recordings the tracked line always stayed below 550 Hz. In these 18,432 repeated contests, the upper octave alone gave 4,384 joint hits against 9,977 for pitch and 10,004 for full-band direction. The combined pitch and upper-band model gave 9,977. This band shares the original frame mask and a numerical floor with the whole spectrum. Engine harmonics can also lie in it. Calling the bands independent would overstate the evidence.

## Voluntary answers and failure controls

All six models trained on omitted flights declined every offered contest, including all controls. Removing that training term from the primary combined model gave 3,403 answers from 16 recordings, with 752 mistakes. It gave 1,307 answers when the paired flight was absent, including one over 90% model weight. It also answered on 975 swaps and 31 two-hour shifts. There were 110 answers in the directional reversal check. Reversal is a sensitivity check because it can preserve source identity. The late control had a supported path in 13,185 comparisons, and the other controls had one in all 20,480. Declining a contest with no eligible path provides little information about discrimination.

## Numerical checks and related work

An early generated low-frequency sweep produced apparent high-frequency structure through window leakage. The final method floors magnitudes below 100 dB relative to the strongest frequency in the frame, subject to a fixed minimum, before normalizing. A silent frame contributes zero. The test suite checks leakage, missing support, frequency scaling, signs, fractional shifts, silence and noncircular correlation against direct sums. Run `python3 -m unittest tests.test_spectrum` and `python3 -S tools/check_spectrum.py`. With the permitted inputs staged, run `python3 -m sky.study.spectrum` for the full replay.

The use of spectral stretch for aircraft tracking has established precedent, including [Martín et al., 2013](https://doi.org/10.1016/j.ast.2012.11.011). [Ovarlez](https://www.jeanphilippeovarlez.com/publications/ewExternalFiles/Optimum%20Signal%20Synthesis%20For%20Time-Scale%20Estimation.pdf) treats scale estimation with a known waveform. The [log-frequency spectrogram notebook](https://www.audiolabs-erlangen.de/resources/MIR/FMP/C3/C3S1_SpecLogFreq-Chromagram.html) illustrates the change of axis. Our test compares motion predicted at fixed research references, using pairs of unknown spectra. It does not establish historical priority or prospective usefulness.
