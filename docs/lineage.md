# Design and provenance

Skyharmonic combines civil flight playback with a separate instrument for evaluating what sound adds. The two workflows use different data and different evidence standards.

| Prior work checked | Decision |
| --- | --- |
| [Cascade](https://github.com/nazeeh111/cascade) | Adapt the availability audit in cascade/modeling.py. Keep the time of a report distinct from the time a decision can use it. BTS disruption forecasts cannot describe a flyover. |
| [SoundMap](https://github.com/nazeeh111/SoundMap) | Reuse the PCM decoder from evaluation/offline.py with bounded reads. A microphone array scan plane is a different observation from a stationary single-channel recording. |
| [ChirpMotion](https://github.com/nazeeh111/ChirpMotion) | Retain the spectrum and the reason for withholding an estimate. Its active, emitted chirps are absent here. |
| [EchoSight](https://github.com/nazeeh111/EchoSight) | Separate measured, calibrated and simulated inputs. A room reflection model does not describe a moving aircraft. |
| [Second Lab](https://github.com/nazeeh111/Second-Lab) | Reuse canonical JSON, duplicate-key checks and externally pinned locks from evaluator.py. Compare pass selection strategies with the same estimator. |
| [AircraftWitness](https://github.com/nyu-kr/aircraftwitness) | Run the published scoring checks and use released results for baselines and negative controls. A pass label alone establishes proximity only. |

The [publisher’s research archive](https://doi.org/10.5281/zenodo.24075029) provides the fixed benchmark, with the corresponding [first-edition ZIP manifest](waveform-sources.json). The earlier 12-case validation, 40 plotted comparisons and 40 direct recordings reuse this cohort. Keep all three analyses separate from live field validation.

The license notices for adapted components accompany this file. Only source and redistributable material belong in the release. Raw research data, live snapshots and user files stay on the machine.

## Reconstructing the question

The saved project goal and the current brief put the listener's uncertainty at the centre of the experiment. The original conversation link required sign-in. There is no verified transcript of that earlier pitch in this release. The [working brief](https://github.com/nazeeh111/Skyharmonic/blob/main/docs/brief.md) records the requirements used here. Skyharmonic is a standalone project.

The experimental design workflow drew on the scientific brainstorming procedure in [Kassis et al., Scientific Agent Skills, 2026](https://arxiv.org/abs/2609.00065). Its role was to compare hypotheses, seek counterexamples and request adversarial checks before computations. These were design reviews within an AI-assisted project, not independent scholarly peer review. The mathematical statements, numerical procedures, failure cases and input hashes are available for inspection.
