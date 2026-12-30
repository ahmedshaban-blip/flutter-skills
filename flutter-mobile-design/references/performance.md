# Performance as experience

Read this when checking a screen for jank, dropped frames or memory leaks.

A slow screen reads as a broken screen. Three failures to check on every screen:
jank, dropped frames, and memory leaks. The first two are measured, the third is
read from the code.

## Jank

Main-thread work that blocks a frame. Look for:

- Image decode or JSON parse on the main isolate in `build` or `initState`.
- A `setState` that rebuilds a whole screen for one field.
- A heavy widget tree built eagerly inside a `ListView` child.
- `MediaQuery.of(context)` inside a leaf that only needs one value; use the
  specific accessor (`MediaQuery.sizeOf`, `paddingOf`) so it does not rebuild on
  every change.
- Opacity, `ClipRRect` and `BackdropFilter` wrapped around long scrolling
  content; they cost a save layer per frame.

## Dropped frames

- Run `flutter run --profile`, scroll the screen, and read the frame chart.
  Above 16ms on a 60Hz device is a dropped frame; note where it happens.
- Long lists use `ListView.builder` or `SliverList`, never a `Column` inside a
  `SingleChildScrollView` for unbounded data.
- Fixed extents where the item height is known (`itemExtent`,
  `prototypeItem`), so the list does not measure every child.
- Images are sized and cached; a `Image.network` without `cacheWidth` decodes at
  full resolution for a thumbnail.
- Animations run on the compositor where they can: `Transform`, `Opacity` on a
  short-lived widget, `AnimatedBuilder` around the smallest subtree.

## Memory leaks

Read the code for these; each one is a finding with `file:line`:

- A `StreamSubscription`, `AnimationController`, `ScrollController`,
  `TextEditingController` or `FocusNode` created and never disposed.
- A listener added to a singleton or a service and never removed.
- A `Future` that completes after the widget is gone and calls `setState`; guard
  with `if (!mounted) return;`.
- A cache, a map, or a list that only ever grows.
- A `BuildContext` captured in a callback that outlives the widget.
- Timers started in `initState` and never cancelled.

## What to report

One line per finding, each labelled:

- **measured** - from a profile run, with the frame number or the memory reading.
- **suspected from reading** - with the `file:line` that makes it suspect.

Say which of the three (jank, dropped frames, leaks) the finding belongs to, and
what it costs the user. A performance claim without a measurement is labelled as
suspected, never stated as fact.
