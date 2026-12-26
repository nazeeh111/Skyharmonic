# How reliably does the app find the sound of a pass?

This is a signal extraction check. It never estimates a real listener’s position. A suggestion is a window for human review. It does not imply that an aircraft track matched, or that the receiver can be located.

## Inputs and split

The four [original research bundles](https://doi.org/10.5281/zenodo.23424278) contain Pathak’s 40 stationary flyover recordings. We checked their KML hashes against the pinned AircraftWitness references and all 14,349 supplied manual time and frequency observations against the plots and timing table of [Zenodo 24075029](https://doi.org/10.5281/zenodo.24075029). The [original waveform study](waveform-design.md) describes those checks. No site search, GPS data, file names, aircraft identifiers, absolute timestamps or flight trajectories enter the detector. The manual trace is used for evaluation only.

Use the original recording order and the same six UTC-day blocks as the direct waveform research. Develop on the first five (22 recordings) and reserve the sixth (18) for replay after the detector and selection rules are fixed. Earlier research already used the full corpus, so this is an engineering split on selected recordings. It is neither a population validation nor the prospective field study.

## Measures

- Decode mono and resample to 4,096 Hz. Compare the [1.3 extractor](../tools/ridge_v13.js) and current extractor on the same 36 seconds at the centre of each file. For the full-file comparison, run the new scanner over the original waveform, rank its suggestions without reference labels, and evaluate the first one. Count no suggestions as failures. Reversed and random-phase controls receive the identical procedure. Phase randomization uses the existing waveform helper with seed 196401 in the fixed source order.
- Require at least 24 traced frames spanning at least 12 seconds within the manual observation interval. Interpolate the reference at each measured frame. Count **absolute pitch** agreement if at least 70% of those frames fall within 3% of the published frequency. For **shape**, allow one multiplicative frequency scale per passage by subtracting the median log-frequency ratio. Apply the same 70% and 3% thresholds. There is no time shift or time warping. A different harmonic can have the same shape, so report both measurements.
- Reversal and phase counts describe erroneous proposals out of all 40 controls of each kind. They do not measure false location matches per hour. The 2.0 proposals scan more windows than the fixed centre test. The intentionally selected single-pass research files do not represent long ambient recordings.
- In development, harmonic jumps explained several bad traces. The revised continuity cost penalizes rapid jumps and inconsistent direction. A 1/3 frame-support requirement was added to the automatic scanner after an early development run produced one reversed proposal and one incompatible forward proposal. These are tuning data. The final thresholds were frozen before the reserved replay.

## Counts

Every cell is a count out of the indicated number of original passages or matched controls. A shape agreement includes both a successful proposal and the reference agreement criterion. Raw pitch is scored independently of the scale-adjusted criterion.

| Detector and input | Files | Proposed | Shape | Absolute pitch | Reversed proposals | Random phase proposals |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1.3, centre clip | 40 | 36 | 32 | 6 | 3 | 0 |
| 2.0, centre clip | 40 | 37 | 36 | 9 | 0 | 0 |
| 2.0, full recording | 40 | 39 | 39 | 9 | 1 | 0 |
| 1.3, reserved centre clips | 18 | 17 | 16 | 3 | 1 | 0 |
| 2.0, reserved centre clips | 18 | 16 | 15 | 3 | 0 | 0 |
| 2.0, reserved full recordings | 18 | 18 | 18 | 3 | 1 | 0 |

The newer centre-clip extraction lost one shape agreement on the reserved day compared with 1.3. Scanning the entire file recovered more reference shapes but also produced a reversed suggestion. Only nine of the forty full-file results agreed in absolute frequency. The other apparent agreements rely on allowing a constant scale. This check does not show that a flight, location or time was correctly inferred.

## Reproduce

Run `python3 -S tools/recording_check.py` to verify every count and the checked source files from [the anonymous ledger](../results/recording-check.json). For a numerical replay use Python 3.12 with the pinned research dependencies and Node 24. Prepare only the [checked archival inputs](reproduction.md) first, disconnect, then run `python3 tools/recording_check.py --replay`. The launcher streams relative reference points and samples through a local pipe and checks the resulting flags against the ledger. The recordings and curves are not distributed.

The legacy extractor is the spectrum and trace code from [the 1.3 release](https://github.com/nazeeh111/Skyharmonic/blob/f942ae35619da24cc816264e488ed4b9096e0bd9/web/inference.js). The 2.0 application and this check share the production signal and scanning functions.
