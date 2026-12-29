# Archive search, playback and audio timing

[Workload](runtime-design.md) · [Both raw timing tables](../results/performance.json) · [Harness](https://github.com/nazeeh111/Skyharmonic/blob/main/tools/benchmark.cjs) · [Recount](https://github.com/nazeeh111/Skyharmonic/blob/main/tools/check_performance.py)

Two runs used the complete [15 December 2026 UTC archive](data.md#full-day-checks). Each query returned exactly the same ordered results as the prior scan. With the new search structure built from scratch, 320 searches took **4.172 s** and **7.387 s**, down from 68.165 s and 80.985 s. This comparison starts after opening the archive directory.

## What was timed

The test uses the shipped JavaScript reader in Node v24.14.0 on an Apple M4 with 10 logical processors and 32 GiB RAM, macOS on arm64. It measures a single machine under exceptionally heavy load. The one-minute system load at the beginning and end of each run was 356 → 376 and 398 → 343. Elapsed time includes pauses while the process waited to run. CPU time counts work by the process. Both vary. Two runs cannot predict a browser's latency on another device.

The previous code scanned 105,551 service segments and sorted matches. The new code builds a compact prefix index in memory and checks the same four fields. The benchmark uses 160 inputs and repeats them in reverse order, with 132 distinct query strings. It alternates which implementation runs first and warms both on separate input. Every timed query has at least one match. Empty, missing, duplicate and case-sensitive cases have separate correctness tests. Actual queries and results stay local.

| Run | Measure | Scan (s) | Indexed (s) | Setup (s) | Indexed + setup (s) | Warm ratio | With setup |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | Elapsed | 68.165 | 3.195 | 0.976 | 4.172 | 21.33× | 16.34× |
| 1 | CPU | 3.667 | 0.199 | 0.132 | 0.331 | 18.45× | 11.08× |
| 2 | Elapsed | 80.985 | 4.039 | 3.347 | 7.387 | 20.05× | 10.96× |
| 2 | CPU | 3.616 | 0.194 | 0.167 | 0.361 | 18.60× | 10.01× |

“Setup” is the first lookup, which builds the index. “Warm ratio” divides the scan total by the indexed total. “With setup” includes one setup per 320 searches. The working typed arrays account for 5,722,832 bytes. Full application memory also includes objects, strings, cached tracks and runtime overhead. This speedup applies only to this query mix. With few queries the setup cost can dominate.

### Elapsed milliseconds per query

P90 is the smallest observed time at or above the 90th percentile by rank. Each field contributes 80 timed lookups per run. A field labels where the query string came from. Each lookup searches **all four** fields.

| Run | Field or group | Scan median | Scan P90 | Indexed median | Indexed P90 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | All | 82.87 | 557.41 | 0.21 | 14.80 |
| 1 | Callsign | 44.66 | 400.68 | 0.23 | 18.67 |
| 1 | ICAO address | 41.61 | 434.58 | 0.21 | 15.97 |
| 1 | Registration | 70.15 | 454.76 | 0.25 | 14.80 |
| 1 | Type | 267.35 | 959.70 | 0.17 | 2.86 |
| 2 | All | 108.55 | 685.45 | 0.19 | 9.92 |
| 2 | Callsign | 109.20 | 456.67 | 0.25 | 18.26 |
| 2 | ICAO address | 42.44 | 595.70 | 0.21 | 11.10 |
| 2 | Registration | 112.37 | 455.40 | 0.22 | 8.76 |
| 2 | Type | 328.58 | 1,071.90 | 0.15 | 0.47 |

## Indexed playback

The local file has 935,569,270 bytes and contains 46,716,427 retained reports. Opening the directory used three reads and 4,411,807 bytes, taking 9.364 s and 14.980 s. No map tiles or traffic downloads enter these timings. File system cache state was uncontrolled.

The first view of a dense window took up to 18.289 s on this system. Every immediate repeat returned identical data with **zero additional file reads**. The table gives elapsed milliseconds. Counts of permitted joins and gaps refer to one complete checked flight per view. A sampled window has a display limit.

| Window | Segments | Bytes read | Calls | First A | Repeat A | First B | Repeat B | Joins / gaps |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| North America (sampled) | 1,090 | 1,869,741 | 2,169 | 18,289.00 | 315.95 | 15,771.56 | 18.72 | 81 / 0 |
| Europe | 404 | 833,596 | 772 | 7,407.72 | 148.62 | 3,724.58 | 145.70 | 947 / 1 |
| East Asia | 252 | 661,261 | 505 | 3,443.49 | 4.55 | 3,560.11 | 8.91 | 379 / 1 |
| Date line | 30 | 323,597 | 55 | 614.60 | 1.34 | 184.24 | 0.91 | 616 / 4 |

The flight position at each selected time matched its full-track reconstruction exactly. Each run checked 2,023 joinable intervals and six gaps at their midpoints. Deliberately changing a directory byte caused a checksum rejection.

## Numerical sound matching

These timings use generated 42-second audio. They include the actual search on previously extracted pitch, with one warmup and five measured iterations. P90 therefore equals the slowest measured iteration. The second pitch trace is prepared outside the timer. The app can display a bundled simulation quickly because its checked weights are already available. **Recalculate** invokes the numerical solver.

| Run | Operation | Elapsed median | Elapsed P90 | CPU median | CPU P90 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | Extract first pitch | 2,208.87 | 2,419.42 | 134.35 | 149.60 |
| 1 | Rank first pass | 44,132.83 | 47,991.56 | 1,339.19 | 1,405.65 |
| 1 | Rank crossing pass | 12,496.99 | 14,829.94 | 406.08 | 480.99 |
| 1 | Combine | 5,252.60 | 6,236.57 | 175.18 | 277.19 |
| 2 | Extract first pitch | 2,076.15 | 4,072.15 | 124.95 | 174.79 |
| 2 | Rank first pass | 45,901.87 | 51,543.63 | 1,420.05 | 1,486.04 |
| 2 | Rank crossing pass | 14,205.56 | 15,375.94 | 399.58 | 483.03 |
| 2 | Combine | 5,186.93 | 8,523.21 | 184.53 | 188.25 |

Each first pass returned two regions covering 8.3984375 km² in total, with a start interval from −28 to +28 seconds. Combining the crossing pass reduced that to 0.390625 km² and +6 to +8 seconds. The generating cell and second had joint support. A constant tone was rejected. These are output checks on a simulation. Faster archive search does not imply faster sound fitting or better field accuracy.

## Repeat on your computer

In the reproduction tree use Node 22 or later and Python 3.12. The last command requires the [same complete archive](reproduction.md). The harness writes a fresh measurement to standard output. Diagnostics go to standard error. It never overwrites the two published timings.

```sh
python3 -S tools/check_performance.py
node tests/search.cjs
node tools/benchmark.cjs
node tools/benchmark.cjs .local/data/2026-12-15.sky
```
