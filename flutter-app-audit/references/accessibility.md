# Accessibility

Read this when: semantics, focus, contrast, text scaling, RTL or keyboard use is in scope.

A finding here names the control, the condition and what an assistive user gets instead. "Missing semantics" is not a finding; "the icon-only delete button on the note card announces nothing, so a screen reader user hears an unlabeled button" is.

## Semantics

- An icon-only `IconButton`, a `GestureDetector` or an `InkWell` with no label, or a label that is the icon name.
- A meaningful image with no `semanticLabel`, a decorative one that announces itself.
- A `Text` split across widgets that a screen reader reads in a broken order, or reads twice.
- A custom painter or a chart with no semantic description.
- A state change (saved, failed, synced, offline) that is visible but never announced: no `SemanticsService.announce` or live region.
- A list item whose tappable area is smaller than its visible row.
- A toggle that announces a button rather than a checked or selected state.

## Focus and keyboard

- A dialog or a bottom sheet that does not take focus, or does not trap it.
- A focus order that follows the widget tree instead of the visual order.
- A custom control reachable by touch and not by keyboard, or the reverse.
- A focused element with no visible focus indicator.
- A form that validates on submit and moves focus nowhere, so the user cannot find the error.
- An error message that is not tied to its field for a screen reader.

## Contrast and size

- Text below the platform's contrast minimum against its background, in either theme. Name the two colors and the ratio you measured, and say whether the value is from the design tokens or a hardcoded color.
- Information carried by color alone: an error state, a status dot, a required field.
- A tap target under the platform minimum, on the control that matters rather than a decorative one.
- Disabled and loading states that only change opacity.

## Text scaling and layout

- A fixed-height container around text, which clips at a large text scale.
- A `Row` that overflows at a large scale or in a long locale.
- Text with `maxLines` and no ellipsis where the full value matters.
- A hardcoded font size instead of the theme's text style.
- Safe areas and keyboard insets ignored on the screen with a form.

## RTL and locale

- A layout built with `left` and `right` where `start` and `end` belong.
- An icon that must mirror (back, next, progress) and does not, or one that must not mirror and does.
- A number, a date or a phone number rendered with the wrong direction inside RTL text.
- A hardcoded string inside an RTL screen.

## How to check without a device

Reading gets you most of this: `rg -n "IconButton|GestureDetector|InkWell|Image\(" lib` and check the semantics beside each hit; `rg -n "Semantics\(" lib` to see what was labeled; `rg -n "fontSize:|height: \\d" lib` for fixed sizes. A screen reader walk-through or a large-text run is `unverified` until someone does it, and the finding says so.

## Common false positives

- A `ListTile` with a `title`, which already carries a label.
- A button whose label is a child `Text`.
- A decorative image inside a labeled row.
- Contrast that fails only in a theme the app does not ship.
