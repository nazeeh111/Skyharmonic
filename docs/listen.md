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
- With only a browser, expand **Open saved traffic**. Use the airport link and paste the JSON into the viewer or open a file. Multiple files from the same airport form a timeline. Saved responses always show their original timestamp.

## Two ways to listen

**Hear flight** plays a ten-second stereo illustration. It uses the selected report’s ground speed, heading and geometric or pressure altitude as inputs to a straight, constant-speed flyby. A virtual listener is 460 metres to one side of the path. The model solves for sound travel time at 340 m/s, compresses elapsed time and changes pitch with radial velocity. The engine harmonics, turbulence and loudness are synthetic. Height is a scale for the illustration and the listener is imaginary.

**Hear live** appears when automatic traffic updates are active and a supported moving aircraft has a heading. The tone is synthesized from each received observation. It rises on approach and falls on departure relative to the chosen airport. Stereo balance indicates east or west. The sound fades between updates. Stopping automatic updates or losing the selected report stops that tone. These modes use no microphone. Flight reports carry no cockpit audio, air traffic control radio or actual engine sound.

## Local microphone

Press **Local mic** to see live ambient frequency levels on your device. Only start at your own stationary site with permission from everyone present. Use a current browser on HTTPS or localhost. The browser may also ask for microphone permission. The live spectrum shows a peak in the 45–2,200 Hz band. Wind, people and other sounds can dominate it. It cannot identify which plane made a sound.

By default the microphone is connected only to a local spectrum analyser. To hear the ambient sound through headphones, plug them in, lower the device volume, and check **Play mic audio too** before starting. The app cannot verify your output route. Stop before disconnecting headphones to prevent feedback. The volume slider controls a low-gain monitor. The option resets on each use. A browser-reported device change also stops monitoring. There is no recording, upload, link to flight identity or GPS request. The spectrum is cleared on stop. **Stop mic**, changing views, leaving the tab and the 15-minute limit each end microphone use. The microphone and synthesized sound cannot run together. Use a separate offline, consented study for any research. This live display does not create a study session.

Contains information from [adsb.lol contributors](https://www.adsb.lol/) under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Data are incomplete. Unsuitable for navigation.
