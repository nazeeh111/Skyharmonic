# Reading and testing the interface

[Sound match](https://nazeeh111.github.io/Skyharmonic/) · [Flight explorer](https://nazeeh111.github.io/Skyharmonic/explorer.html) · [Benchmarks](https://nazeeh111.github.io/Skyharmonic/explorer.html#benchmarks) · [Developer checks](development.md)

The first task is to hear the changing pitch and see which places and times remain possible. The app opens on a tagged simulation. A listener can try the sound without granting microphone access. Local comparison asks for a reviewed recording, an enrollment receipt, an archive, an approximate time and a declared area. The app cannot authenticate permission or recover an arbitrary date.

## Shared controls

- **Sound.** The spectrum, time cursor, pitch reading, moving plane and sound delay use one playback position. The solid plane marks emission and the outline marks reception. Space plays or pauses from the slider. Shift and an arrow move by five seconds. Toggle the guides for a clear spectrum.
- **Space and time.** Each proposed area has a button. Choose a time to inspect a conditional map or return to all times. The same numbers are available without reading the colours. Refining one position keeps all original weights and regions.
- **Forecast.** Hold out one pass. Compare its measured and predicted changes on tones that start at the same pitch. The pitch chart, keyboard slider and table display the same 17 comparisons. The shifted timing rival changes the overlay only. Missing pitch stays missing.
- **Study.** The 40 recorded signals have a 61-step clock control, previous and next buttons, a selector and a full table. Changing screen size preserves the selected result. In the two-sound comparison the selectors duplicate the matrix. A dot and a cross distinguish the outcomes in addition to colour.
- **Live.** The viewer distinguishes the age of the feed from that of an aircraft position. A stale or superseded report pauses the live illustration. Saved replies retain their times and are labelled as captures. Microphone activation and monitoring are separate decisions.

## Checks and open questions

The public desktop and narrow views were inspected at 1440, 1280, 1024, 768, 390, 375 and 320 CSS pixels across the app. Initial phone checks exposed a wrapped Close label and a study navigation grid that displaced the result. The updated layout reserves space for Close and places section choices on one scrolling line. A prior resize returned the study to its first section. The selected section, case and timestamp now survive a resize.

Run `python3 tools/workbench.py ui` after installing the optional development dependencies. The interaction suite checks the delivered HTML, audio cancellation, keyboard movement, input removal and the alternative tables. Browser checks and numerical tests complement each other. They do not establish WCAG conformance, physical microphone performance, or usability with every screen reader.

The visual direction is **Data terminal**, seed 2008392233. Public Sans uses tabular figures for the clock and measurements. Dark chart surfaces keep low-level frequency traces readable. Mint identifies a model or active control and warm markers identify measurements or warnings. Text, line styles and marker shapes distinguish roles without relying solely on colour.

## New decision controls

[One answer](https://nazeeh111.github.io/Skyharmonic/#reach) opens on a two-pass simulation. The two percentages act as buttons. The active one has a pressed state. Each bar also has a numerical label. The chart and keyboard slider share one clock. Open the [shared timestamp check](https://nazeeh111.github.io/Skyharmonic/#clock-bias) to test a common offset. Closing the dialog discards its summaries. A numerical check guards the two- and three-pass teaching examples against disagreement with an independent rational calculation. A discrepancy suppresses that summary.

[Match the full set](https://nazeeh111.github.io/Skyharmonic/explorer.html#lineup) uses the same forecasts as the two-sound comparison. Select a forecast or press a failure shortcut. **Forbid this link** displays the best alternative using all the sounds. **Remove two others** follows one deletion that can change the selection. This action is disabled when the chosen link survives every permitted deletion. The table gives the original and current assignments and whether they are correct without reading the lines or colours.

A single reading of the demonstration's three-pass score differed from the independently calculated value. The discrepancy did not recur across six fresh launches, the browser check or the numerical replay. The exact sum gives 67.15% to two decimal places. An automated test now injects a disagreement and checks that the display withholds the summary. The bars refer to the selected centre. In the two-pass example that centre initially retains 2.89% at worst, while moving it can raise the minimum to 3.04%.

In the full assignment view a dashed line preserves the original link while a solid one shows the current link. Text states which sound was chosen before and after the change. The mobile study scrolls within its own pane, keeping the header and navigation available.
