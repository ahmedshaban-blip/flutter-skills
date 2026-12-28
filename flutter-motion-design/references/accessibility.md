# Accessibility

Motion is an accessibility feature before it is a design one. A screen that ignores this is not finished, however good it looks.

## The gate

Every animation goes through the reduced-motion gate in `policy.md`. The catalogue's `reduced` column says which of the three outcomes applies: `instant`, `fade` or `none`. There is no fourth option and no exception.

## What reduced motion must keep

- The state change. A toggle still toggles, a sheet still opens, a save still confirms.
- The information. If motion was the only signal that something happened, it was never accessible: add text, an icon change, or an announcement.
- The focus move. Focus still lands on the new surface.

## Announce, do not only animate

A visual change with no semantic equivalent is invisible to a screen reader.

```dart
SemanticsService.announce('Message copied', Directionality.of(context));
```

- Announce the outcome, not the animation. "Saved" is information; "check mark appeared" is not.
- Use `Semantics(liveRegion: true)` for a status line that changes in place.
- Move focus after a route or dialog opens: `FocusScope.of(context).requestFocus(node)` on the first meaningful control, and back to the trigger on close.

## Vestibular and photosensitive safety

- No parallax, zoom, spin or bounce when reduced motion is on. Those are the motions that cause nausea, not fades.
- No more than 3 flashes per second, ever, and never a full-screen white flash. This is a hard limit, not a style choice.
- Autoplaying carousels and decorative loops stop when reduced motion or `accessibleNavigation` is on, and they are pausable regardless.
- Large-area movement (a full-screen slide) is the riskiest pattern: keep it for route changes and let the mode shorten it.

## Contrast, targets, text

- Body text at 4.5:1, large text and icons at 3:1, against the actual background including gradients and images.
- Tap targets at 48 dp minimum, with spacing so a near miss does not hit the neighbour.
- Text scales to at least 1.3 without clipping. Motion that assumes a fixed height breaks here first: check the animated region at a large scale.
- Animated text must respect the platform's bold-text and text-scale settings; do not bake sizes into the animation.

## Platform settings to read

- `MediaQuery.disableAnimations`: the reduced-motion gate.
- `MediaQuery.accessibleNavigation`: autoplay and long loops.
- `MediaQuery.boldText`, `MediaQuery.textScaler`: layout under motion.
- `MediaQuery.highContrast` where the platform provides it: strengthen borders rather than adding shadow.
- `MediaQuery.platformBrightness` for a reveal that must not flash white in dark mode.
- On web, `prefers-reduced-motion` arrives through the same `MediaQuery` value.

## RTL and Arabic

- Direction comes from `Directionality` and directional widgets (`EdgeInsetsDirectional`, `AlignmentDirectional`), never from flipping a transform. A flipped transform mirrors text and icons.
- Slide directions mirror; curves and durations do not.
- Per-glyph wordmark animation is wrong for Arabic script, which is joined: animate the word, not the glyph.
- Test the same screen in both languages before delivery: a transition that reads forward in English can read backward in Arabic if it was hardcoded left to right.
