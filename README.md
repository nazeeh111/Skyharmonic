# Skyharmonic

**Follow a civil flight, replay its reports and see where the evidence runs out.** Skyharmonic combines a worldwide ADS-B explorer with a separate, offline study of what aircraft sound adds to a known time window.

[Open the explorer](https://nazeeh111.github.io/Skyharmonic/) · [Download the standalone HTML](https://github.com/nazeeh111/Skyharmonic/raw/refs/heads/main/Skyharmonic.html) · [Read the manuscript](output/pdf/Skyharmonic.pdf) · [See the study ledger](results/ledger.csv) · [Compare data sources](docs/data.md)

![Simulated flights over the US Northeast. A highlighted path distinguishes earlier observations and later archive history.](docs/assets/simulated-map.png)

*The initial map is a simulation. No private recordings, receiver positions or actual movement database are bundled.*

## Try a flight

1. Open **Skyharmonic.html** in a current browser. Search for **SIM101** and choose the matching row. Select **Isolate track** and play. The time control accepts UTC. Use the bracket keys to move one minute at a time.
2. Watch what happens at **16:17 UTC**. This example has a deliberate reporting gap. A hollow aircraft normally sits between two reports. Where the interval exceeds 45 seconds, the marker disappears. A dashed path indicates later archived history.
3. Select **Live** and choose a public airport such as JFK, LHR or SIN. The local server requests a current 80-nautical-mile snapshot from adsb.lol. On GitHub Pages some responses lack cross-origin permission. Use **Open the airport feed**, save its JSON and select **Choose snapshot file**. The viewer reads the file locally and labels it **Saved**. Direct refresh is on demand and preserves the previous view on error.
4. To explore an entire day, use the folder control to open a private indexed **.sky** file from disk. Aircraft search accepts callsign, type, registration or ICAO address. City and airport search use a local map.

Civil coverage is deliberately conservative. A missing report does not establish that an aircraft was absent. This is a research tool and is unsuitable for navigation or operational decisions.

## Index a real day locally

Use Python 3.12. The explorer needs only the standard library. Keep several gigabytes free for the original parts and the two local indexes.

```sh
python3 tools/prepare.py day --date 2026-12-15
python3 -m sky.archive .local/sources/v2026.12.15-planes-readsb-prod-0.json .local/sources/v2026.12.15-planes-readsb-prod-0.tar.* -o .local/data/2026-12-15.sqlite
python3 -m sky.bundle .local/data/2026-12-15.sqlite
```

Open `.local/data/2026-12-15.sky` with the folder button. For a multi-day library, repeat the steps for each day and run `python3 -m sky`. Visit the printed loopback address. Neither the publisher nor a map tile server receives your pan, search or playback history. [Data formats and limits](docs/data.md)

## What can sound add?

Open **Study** to toggle the Doppler overlay, compare one pass with two and inspect each virtual session. Try **V04** for an empty window or **V01** for an example of false confidence. [Manuscript source and text edition](manuscript/) · [Offline scorer](sky/study/field.py) · [How to reproduce the results](docs/reproduction.md)


In the 40 selected [Pathak passages](https://zenodo.org/records/24075029), the released clip windows were already separated well enough for the jittered clock to distinguish all 40. When five candidates were deliberately assigned the same time, the published full-curve measurements paired correctly **75.0%** of the time versus **19.2%** with time alone. This tests signature association, not the location of an unknown recorder.

The negative control matters. Removing the correct track in a 12-curve comparison still produced **10 answers** with the first rule. The stricter exploratory rule reduced this to two, while answering only three positive cases. No field accuracy has been established.

- [Fixed-reference comparisons](results/pathak.json) and [AircraftWitness rescoring](results/witness.json)
- [Constructed, time-ordered trials](results/ledger.csv) and [matched-rate comparison](results/replay.json)
- [Archive design](docs/archive-design.md) and [future field protocol](docs/protocol/field.md)
- [Reproduction and validation](docs/reproduction.md) and [component credits](docs/lineage.md)

The 12 development and 20 check scenarios in the ledger use virtual listeners. The separate field study has **zero completed sessions**. Its future enrollment, registration, custody and blind evaluation remain open.

## Privacy and rights

Use the offline study only with consenting, enrolled stationary sites in a declared region and window. The public viewer has no recording upload or location lookup for media. The scoring process needs no model or network. The optional interpretation command can send a reviewed count summary only after a separate, exact approval. Never submit recordings, precise locations, archive extracts or participant information in issues.

Flight databases derived from [adsb.lol](https://www.adsb.lol/) contain information made available under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Source recordings retain their own terms. [Data sources, attribution and reuse](docs/data.md)
