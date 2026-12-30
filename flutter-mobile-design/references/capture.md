# Capture, before the council

Read this when a screen is finished and the council is about to sit.

The council never votes blind. Capture is a stage of the pipeline, it comes before the council, and its output is what the five members look at. No capture, no council: if the capture stage did not run, the council does not sit, and that is said plainly rather than worked around.

## The one question

Ask it once, in one message, numbered, with a default:

```
The screen is ready for review. How should it be captured?
1. Golden tests in CI - no device needed, the default (recommended)
2. A real device or emulator that is running now, captured through flutter-hillclimb
3. Both: goldens for the record, the device for this review
```

Option 1 is the default because it runs in CI and never depends on hardware. If he picks 2 or 3, ask for the VM Service URI in the same message and start from it.

## The matrix, whichever route is used

Three sizes, two themes, two locales. The same cells every time, so two runs can be compared:

| Axis | Values |
| --- | --- |
| Size | 360 x 800 (small phone), 412 x 915 (large phone), 768 x 1024 (tablet) |
| Theme | light, dark |
| Locale | en, ar (RTL) |

## Route 1: golden tests in CI

- Pump the screen inside the project's theme and locale, at each size, and `expectLater(find.byType(...), matchesGoldenFile('goldens/<screen>-<size>-<theme>-<locale>.png'))`.
- **Pin the font in the harness.** A golden compared against a font the test machine does not have fails for no reason at all: load the project's font files in `flutter_test_config.dart` with `FontLoader`, or `loadAppFonts()` from `golden_toolkit`, before any test runs. This is the single most common cause of a golden that fails on CI and passes locally.
- Regenerate with `flutter test --update-goldens`, and review the diff as an image before committing it. A golden updated without looking is a rubber stamp.
- Fonts, text scale and `MediaQuery` come from the harness, not the machine.

## Route 2: the device, through flutter-hillclimb

- Ask for the VM Service URI. With it, `flutter-hillclimb` captures the running screen through `hc` without needing `adb` on the same machine.
- If `adb` or the device turns out to be unavailable, say so, name what is missing, and fall back to the goldens **only with his agreement**. Do not silently swap the route.
- A device capture is for this review. It does not replace the goldens unless he says it does, because a screenshot on one phone is not a regression guard.

## What the council receives

- The images from the matrix, and the audit report (`references/audit.md`) with its summary.
- The cells that are missing: `design_audit.py --goldens <dir>` counts them against the twelve the matrix expects and raises a finding for the shortfall. A missing cell is an open item, not a pass.
- Nothing else: the council does not vote on a description of the screen.

## Re-capture after a fix

When a member fails an item, the fix is followed by another capture before that item can pass. It is scoped, not the whole matrix: only the cells the change touched, on the same route as the first capture. If the fix moved a global token, every cell that uses that token is re-captured, and the verdict says so. The rules, including the two-round cap, are in [council.md](council.md).

## After the fixes

The climb loop stays optional, as [hillclimb.md](hillclimb.md) says: it runs after the council has passed, on the criteria of the weakest item, with the rounds asked for. Capture is mandatory; the climb is not.
