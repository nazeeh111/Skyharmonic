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

During 4.0 development one demonstration returned 47.95% for the three-pass score. Six fresh launches, the browser and the numerical replay gave 67.15%. In a later suite the screen withheld that result once. The test saw a blank value and did not capture its cause. Fourteen instrumented runs of the older path then agreed. The original intermittent cause remains unresolved. The exact sum gives 67.15% to two decimal places. An automated test now injects a disagreement and checks that the display withholds the summary. The bars refer to the selected centre. In the two-pass example that centre initially retains 2.89% at worst, while moving it can raise the minimum to 3.04%.

The current **Clock check** uses a separate implementation. It reconstructs the weights from the selected passes, searches time intervals and omissions together, then directly checks its winning answers against the dense grids. The two- and three-pass examples additionally compare all 52 teaching values with integer references. A disagreement hides the summary. A separate calculation holds the original grid point fixed and compares every limiting share with the corresponding optimized value. Test the original grid row, the time and distance shift, and the case where no shift can help. Changing the clock and selecting a threshold, one pass, a local file or a new example must never revive a stale value.

The new clock optimizer matched all 408 earlier decisions at the published precision, including the 108 full fits and 88 omission values. Six fresh app runs under each of Node 24.14 and 24.24 checked the clock modes, cancellation, all 13 steps and injected disagreement. After adding the original-point comparison, a separate calculation checked the original point against the locked shares at ±1.5 s for all 48 returned fits, including invalid controls. It checked 624 settings for consistency across the 13 bounds.

The **Starts that can keep** strip has the same information in text. In the three-pass example at the half-weight target and with a pass missing, the eligible corrections span +6.5 to +7.5 seconds at ±1.5 s. At ±2 s just +7 seconds qualifies. Above ±2 s no start qualifies. The [case exercise](https://nazeeh111.github.io/Skyharmonic/#clock-cases) keeps 15 fixed simulations separate from any recording. Choosing **Try another case** clears the previous errors and returns keyboard focus to the new choice. The tests verify every displayed error and share against the checked cases.

The reply player offers an example through **Live**. Test the change in position age, a missing position, one empty response, a fractional clock, a reply without a predecessor and a selected track that disappears. Exact observations, interpolated time and a missing response need different labels. The direct index check reads the file without consulting original provider JSON.

In the full assignment view a dashed line preserves the original link while a solid one shows the current link. Text states which sound was chosen before and after the change. The mobile study scrolls within its own pane, keeping the header and navigation available.
