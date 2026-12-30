# The audit layer

Read this when a screen is measured rather than judged, or when the council needs numbers beside the images.

Four things are measurable without a device, and one needs the capture stage.

## 1. The source scan

`python3 scripts/design_audit.py --src lib` walks the Dart files and reports, with `file:line`:

- a colour written as a literal (`Color(0xFF...)`, `Colors.purple`) instead of a theme token;
- a gradient or a blur, the two tells that survive a token layer;
- a spacing, radius, font size or font family written inline;
- a user-facing string in a widget instead of the copy layer, and lorem.

It produces tells only. The Design Critic judges them against the brief, and a screen with no written concept fails whatever the scan says.

## 2. The token audit

`--tokens design-tokens.json` audits the theme the same way the web layer audits a token file:

- the contrast of each pair, WCAG AA at 4.5:1, P0 below 3:1, once per theme;
- the spacing scale on the 4px grid;
- the radius scale (more than five distinct radii is a P2);
- duplicate values under different names, orphan tokens, and the missing roles (`surface`, `text`, `danger`, `outline`);
- type roles outside the four the standards name.

The file is a small explicit shape: `colors`, `space`, `radius`, `type`, `pairs`. It is the `ThemeExtension` and `ColorScheme` values written down, so the audit does not have to run the app to read them.

## 3. Semantics assertions

Asserted in widget tests, not eyeballed:

- every interactive widget has a semantic label, or is a button with a visible one;
- every tap target is at least 48 by 48 (`Semantics` rect or the widget's own size);
- the heading order is monotonic (`Semantics(header: true)` in reading order);
- no meaning is carried by colour alone: a state that is only a colour difference fails;
- the tree reads in the visual order with `SemanticsTester` or `meetsGuideline(labeledTapTargetGuideline)`.

## 4. A widget test per state

loading, empty, error, long text, and the loaded screen. One test each, so the state matrix from the standards is a fact rather than a claim. The skeleton is compared with the page: the same block keys, in the same order.

## 5. The capture

Goldens or a device capture, from [capture.md](capture.md). `--goldens test/goldens --cells 12` counts the images the harness produced against the twelve cells the matrix expects, and raises a finding for any shortfall: a missing cell is an open item, never a pass.

## The report

`--out .audit/report.json`, schema `flutter-design-audit/1`: the repro block, every check `measured`, `judged` or `skipped` with a reason, the findings with `file:line` or a measured value, the grades with their basis, `estimated` when most findings are judged, and `diff` against `--prev`. The summary prints at most 20 lines, one per rule.

A check that could not run is reported as skipped with its reason, never as passed: no Dart toolchain means the scan and the token audit still ran and the tests did not.

## Calibration

`assets/fixtures/{slop,clean,borderline}` are three small screens with their token files. `test/test_design_audit.py` grades them and fails if a rule drifts: slop F, clean A with nothing found, borderline B with exactly one finding.
