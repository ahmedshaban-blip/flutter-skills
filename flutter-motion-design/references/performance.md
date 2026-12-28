# Performance

A motion that drops a frame is worse than no motion: it reads as a broken app, not a designed one. This file is the budget, not a wish list.

## Cost tiers

| tier | what it costs | examples | rule |
|---|---|---|---|
| A | compositor only: transform, opacity | fades, slides, scales, ripples, indicator slides | use freely |
| B | one raster per frame: clip, blur, shader, animated size | clip reveals, shimmer, size transitions, blurred images | one per screen, never two over the same subtree |
| C | layout or paint of a large subtree | layout animations, window resize reflow, big shadows | needs a profile on a real device before it ships |

The selector returns at most one C row unless the inventory sets `allow: heavy`, and its `cost` column is the tier per motion.

## Never

- Animate layout (`width`, `height`, `padding`, `constraints`) when a transform would do the same job. Scale and slide, do not resize.
- Wrap a scrollable in `AnimatedSize`, or animate a list item's height while it is in the viewport.
- Put a `BackdropFilter` behind anything that moves.
- Run a decorative animation on a screen that is not visible. `TickerMode` stops controller tickers, but hand-built `Ticker`s and `Timer`s keep running: cancel them in `dispose`.
- Rebuild a whole screen from an animation. Use `AnimatedBuilder` with a `child:` so only the animated part rebuilds.
- Create a controller per list item. One controller per screen, `Interval` per item.

## Controllers

- Create in `initState` or as a late field, dispose in `dispose`. A controller created in `build` leaks one per frame.
- `vsync: this` with `SingleTickerProviderStateMixin`, or `TickerProviderStateMixin` when a screen genuinely needs two.
- One controller drives one sequence. Stagger, follow-through and secondary action all ride `Interval`s of that one controller.
- For a gesture, `AnimationController.unbounded` plus `animateWith(SpringSimulation(...))`, and pass the release velocity. A bounded controller clamps at 1.0, so an overshoot spring cannot show its overshoot.

## Long lists

- Animate the first screenful only. Everything below the fold enters without motion.
- Never animate items while the user is scrolling; the scroll itself is the motion.
- Above a few thousand items, `super_sliver_list` keeps the offset exact when you insert or jump. It is 0.x, so verify it compiles before adopting.
- `RepaintBoundary` around an item that animates on its own, not around every item.

## Verifying

1. Run in profile mode on a real device. Debug mode timings are meaningless.
2. Open DevTools Performance, record the interaction, and read the frame chart. A janky frame is over 16 ms on a 60 Hz screen, over 8 ms on 120 Hz.
3. Check both threads: UI thread jank is Dart work in the frame, raster thread jank is paint and blur.
4. Re-check with a full list and with the largest text scale the app allows.
5. Report what you measured, on which device, and what you did not measure.

## What this skill cannot verify without a device

- Real frame times, jank, and thermal throttling.
- Whether a shader compiles ahead of time or stalls the first frame. Impeller mostly removes this, but a custom fragment shader still needs `flutter build` with `--bundle-sksl` equivalent checks on Skia.
- Battery cost of a long-running loop.
- How it feels: an enter that reads as confident in the simulator can read as sluggish on a phone in a hand.

Say so in the report rather than claiming smoothness you have not measured.
