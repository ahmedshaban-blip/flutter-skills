# Measured mode

Read this when: measured was chosen after the work mode, or the page is slow and there is a device to run it on. Static mode reads none of this, because nothing here can be produced without a running app.

## Before a number means anything

- Profile mode, not debug: `flutter run --profile`. Debug frame times are far slower than the app the user gets, and a number from debug is not a measurement.
- A real device when one is attached. An emulator's frame times mislead on both ends.
- One page, one path: navigate the way he described the problem, or say which path you measured.
- Warm up. The first frames after launch are not the page's steady state.

## What to capture, and where

| Question | Where | What counts as the answer |
| --- | --- | --- |
| Which widgets rebuild, and how often | DevTools Performance page, "Track widget builds" on, then the rebuild stats table | A count per widget per interaction |
| Is a frame over budget | Performance page frame chart, UI and Raster bars per frame | The bars over the device's frame budget, with the interaction that produced them |
| How much jank | The same recorded frames | The share of frames over budget in that recording |
| Startup cost | `flutter run --profile --trace-startup` | Time to first frame, and what ran before it |
| Leaks | DevTools Memory tab, navigate in and out ten times | Growth per cycle |
| What repaints | `debugRepaintRainbowEnabled` | The areas that flash, not a fix on its own |

DevTools opens from the URL `flutter run --profile` prints. Rebuild tracking has to be switched on before the interaction you are counting.

## Quoting a measurement

A measured finding names four things: the tool, the interaction, the number, and the device or build.

> `ProductCard` rebuilt 41 times per scroll frame (DevTools rebuild stats, profile mode, Pixel 6, scrolling the orders list).

A number missing any of the four is not a measurement, so it is not written as one. Keep the raw table in `.agent/page-doctor/<page>.md` so a second review does not measure again.

## When measurement is not possible

No device, no profile build, a page behind a login you do not have: say that in one line, continue static, and label every performance finding `suspected-from-reading`.

Do not estimate a number to fill the gap. No "probably 40 rebuilds", no "around 30ms", no count from counting `setState` calls by hand and calling it a rebuild count. The label is `suspected rebuild`, and the reason a number is missing goes in the same line.

## What measurement cannot settle

A number tells you what happened, not why. The cause still comes from reading the traced code, and the fix still comes from [patterns.md](patterns.md). When the measurement and the reading disagree, say both and check the interaction again before choosing.

## Handing measured numbers into the report

The report template in [report.md](report.md) has one line per finding. A measured performance finding carries its four parts in that line and the label `measured`. Everything else in the same report stays `suspected-from-reading`, because only the measured part was run.
