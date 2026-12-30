# Skyharmonic Live

For a recording you already have, start with **Skyharmonic-Match.html**. Try **Scan full example** with no account, uploads or microphone. For an enrolled stationary site, use **Prepare Day.command** on Mac or **Prepare Day.cmd** on Windows first, or run `python3 -m sky.day` from this folder. The public day importer needs Python 3.12, curl, internet access and several gigabytes. It asks for a UTC date only. Then disconnect, open the matcher and select your own reviewed recording. See the [recording workflow](https://github.com/nazeeh111/Skyharmonic/blob/main/docs/match.md).

The desktop ZIP includes the offline guide in `docs/match.md` and the paper in `output/pdf`. The flight app needs no extra Python packages. The research instructions and `requirements.txt` apply to the separate [scorer and reproduction downloads](https://github.com/nazeeh111/Skyharmonic/releases/latest).

## Choose a flight

Open **Skyharmonic.html** to try the demonstration. Tap any plane and press **Hear flight**. If the selected track is grounded or missing a speed or altitude, choose **Pick flight** to move to an airborne example.

To see a current airport, open **Live**. Type a city or choose a quick airport, then press **Get live traffic**. Leave updates checked for a session of up to 15 minutes. The first request and each refresh cover 80 nautical miles around the selected public airport. Refreshes are spaced by at least 20 seconds after each completed reply. Stop with **Stop auto**, switch views or hide the tab. A stale reply or a failed update stops automatic requests. The page displays the provider time and retains the last view if a refresh fails. Refreshes use the [provider allowance](https://www.adsb.lol/docs/open-data/api).

## Live on your computer

The public demo and the standalone file may be unable to read an airport feed directly because of browser access rules. For continuous updates, unpack **Skyharmonic-Live.zip**. The local version uses Python 3.12 with no extra packages.

- On macOS, open **Skyharmonic.command**. On Windows, open **Skyharmonic.cmd**. The launcher starts a local server and opens the airport chooser. No query runs until you choose to start it.
- On Linux or from a terminal in that folder, run `python3 -m sky --port 0 --open --live`. Leave the terminal open while using the viewer. Control-C stops the server.
- With only a browser, expand **Open saved traffic** and choose **Open the airport feed**. Copy the entire JSON response. Paste it back into the viewer and check the UTC time and report count. Choose **Open pasted data** for one snapshot. It is always labeled as saved.

### See what changed between replies

[Try a replay](https://nazeeh111.github.io/Skyharmonic/explorer.html#replies) or choose **Live → Try a simulated replay**. There are five replies. The arrows beside the response time move one reply at a time. Select **What changed?** to compare with the immediately preceding reply. Counts include every eligible track in the reply, even outside the current map.

The fifth reply has four tracks. One is new to this reply, one time is repeated, one position is newer and another position is 13 seconds older. **Inspect older position** selects the largest backward jump. The selected track stays selected as you step backwards, even when it disappears. An empty reply can occur in a busy sky. On the timeline between replies the viewer may interpolate from surrounding observations. The reply controls return you to the exact reports.

### Build a replay from the browser

Choose **Keep for replay** after pasting the first response. Return to the airport feed and reload it after a short wait. Paste a second response from the same airport. Choose **Open replay**, or keep adding responses. Use the time picker to step through the actual captures. An empty response can be part of a timeline. Saved files can also be opened together with **Choose snapshot files**.

Choose up to 60 responses within a single 24-hour window. Each response can occupy up to 12 MiB, with a total limit of 48 MiB. The application reads only text you paste or files you select. It retains filtered points in memory. Closing the dialog discards the pending list. **Clear all** lets you start again. A timestamp already in the pending list is rejected. If the public airport link itself fails, leave the archive selected and try another time.

### Keep a replay on disk

In the desktop package, place the saved airport responses under `.local/sources`. From that package folder, give your files and an unused destination name.

```sh
python3 -m sky.live .local/sources/first.json .local/sources/second.json --output .local/data/replies.sky
```

Open the new `.sky` file with the folder button in the map. A successful import prints one JSON summary with counts. If a live request fails, choose **Live → Open saved traffic** and use saved airport responses. The file contains traffic records and identifiers. Keep it on your device. Existing files are preserved. No network access is needed for this command.

## Sound arrival

[Try a generated pass](https://nazeeh111.github.io/Skyharmonic/explorer.html#arrival) or select an airborne position with known altitude and choose **Sound arrival**. Select a public airport in the list. The two clocks show the estimated time the sound left the aircraft and when it reached a virtual listener at the airport.

Choose **Play track**, or move the received-time slider with the arrow keys. **Selected instant** returns to the sound from your chosen position. The app uses up to 24 seconds of continuous trajectory, respecting time gaps, altitude changes and the track's actual elapsed time. A single supported position can show a delay without providing enough history for playback.

The tone is generated at 219 Hz and shifted with radial motion. Stereo places east on the right. The model uses a local flat plane, a sea-level listener and a constant sound speed of 340 m/s. It does not infer audibility, measure actual sound, or use a device's location. A real airport at higher elevation can have a different delay. A slow traffic report is a further source of error.

## Quick sound and live updates

**Hear flight** plays a ten-second stereo illustration. It uses the selected report’s ground speed, heading and geometric or pressure altitude as inputs to a straight, constant-speed flyby. A virtual listener is 460 metres to one side of the path. The model solves for sound travel time at 340 m/s, compresses elapsed time and changes pitch with radial velocity. The engine harmonics, turbulence and loudness are synthetic. Height is a scale for the illustration and the listener is imaginary.

**Hear live** appears when automatic traffic updates are active and a supported moving aircraft has a heading. The tone is synthesized from each received observation. It rises on approach and falls on departure relative to the chosen airport. Stereo balance indicates east or west. The sound fades between updates. Stopping automatic updates or losing the selected report stops that tone. These modes use no microphone. Flight reports carry no cockpit audio, air traffic control radio or actual engine sound.

## Local microphone

Press **Local mic** to see live ambient frequency levels on your device. Only start at your own stationary site with permission from everyone present. Use a current browser on HTTPS or localhost. The browser may also ask for microphone permission. The live spectrum shows a peak in the 45–2,200 Hz band. Wind, people and other sounds can dominate it. It cannot identify which plane made a sound.

By default the microphone is connected only to a local spectrum analyser. To hear the ambient sound through headphones, plug them in, lower the device volume, and check **Play mic audio too** before starting. The app cannot verify your output route. Stop before disconnecting headphones to prevent feedback. The volume slider controls a low-gain monitor. The option resets on each use. A browser-reported device change also stops monitoring. There is no recording, upload, link to flight identity or GPS request. The spectrum is cleared on stop. **Stop mic**, changing views, leaving the tab and the 15-minute limit each end microphone use. The microphone and synthesized sound cannot run together. Use a separate offline, consented study for any research. This live display does not create a study session.

Contains information from [adsb.lol contributors](https://www.adsb.lol/) under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Data are incomplete. Unsuitable for navigation.
