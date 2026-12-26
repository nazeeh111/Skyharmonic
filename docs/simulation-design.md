# Fresh simulations for the recording matcher

The three short built-in passes use one fixed receiver. A second demonstration generates an unfamiliar case from a public integer between 1 and 999,999. It never uses a device location or microphone. The seed defines a reproducible example, including background noise. It cannot be counted as a blind trial. Reveal is an interface action. Anyone with the seed and the source can recover the answer.

## Model

Place a stationary virtual site within 4 km east and north of the centre of the declared 20 km square. Move a simulated aircraft on a straight path with a random heading, arrival relative to the nominal start, speed, altitude and miss distance. Draw an integer recorder error between −24 s and +24 s. Use two separate 42-second passes eight minutes apart. The heading difference is between 65 and 115 degrees.

For each pass draw a propagation speed from 336 to 344 m/s. Use the independent analytic constant-velocity inverse of the travel-time equation to generate phase at the receiver. Add a second harmonic, a fixed interfering tone, gain variation and noise. Independently sample the path every four seconds. Add an unrelated path and randomize the source index. In the drift condition change the source frequency smoothly by up to 1.2% without changing the trajectory or clock. In the missing condition omit the generating path of pass 2. Keep the interfering path. Never pass the seed, receiver or generating index to the scoring worker.

## Rehearsal

Use cases 101–112 inclusive. Keep every run. Compare the first pass, both passes, both with source pitch drift and both with the second path missing. Check the source and omission conditions with exactly the same primary samples. Use the production solver and existing no-match rules. The fit combines passes at one common position and clock. Record area, central clock span, presence of the generating trajectory among retained paths, containment in the displayed area and time interval, and support at the true cell and second jointly. Count any answer after removal as a false match. Record if the map or clock excludes the virtual site or the pair has no support. The generator is intentionally idealized. Its assumptions about motion, environmental conditions, detectability and geometry limit transfer to real recordings.

The results measure software behaviour under a stated simulation. The truth may lie between samples. A grid cell is 312.5 m wide. Do not convert cell inclusion to metre-level point accuracy. Never select a seed as an accuracy example without preserving all twelve outcomes.
