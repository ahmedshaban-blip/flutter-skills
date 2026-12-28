# Policy

The one place numbers live, besides the per-row durations in `catalogue.md`. If two files disagree, this one wins and the catalogue row is a bug.

## Modes

The mode is a pace dial the user chooses, not a style the agent invents.

| mode | feel | enter | exit | move | travel | scale from | stagger | max staggered | overshoot | zoom max | parallax | hero |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| calm | reserved, still seen | 250 | 200 | 220 | 8 | 0.96 | 0 | 1 | none | 2.5 | 0 | no |
| medium | the product default | 600 | 400 | 320 | 16 | 0.92 | 35 | 5 | 1.01 on small controls | 3 | 0.15 | yes |
| bold | expressive, once per flow | 1200 | 800 | 640 | 32 | 0.80 | 70 | 6 | 1.05 on small elements | 4 | 0.3 | yes |

Durations are milliseconds. Caps: one enter sequence finishes inside 450 (calm), 950 (medium) or 1800 (bold). Default to medium when the user has no opinion.

Ask for the pace once, before building, in the user's language:

> الحركة تكون بأي سرعة: سريع، متوسط، أم بطيء؟ السريع للشاشات اليومية، المتوسط لمعظم الشاشات، والبطيء للسبلاش والـ Onboarding ولحظات الإنجاز.

Then implement the mode they pick, and name the mode in the report.

## Nine principles

Compressed from the animation principles; the Flutter expression is what matters.

| principle | Flutter expression | when |
|---|---|---|
| Anticipation | 4 to 8 px counter-move or 0.98 pre-scale before the travel | bold only, never scroll-driven |
| Squash and stretch | non-uniform `Transform.scale` on shapes, never on text | bold only, 2 to 5 percent |
| Follow-through | one trailing element on the same controller via `Interval` | 40 to 80 ms lag by mode |
| Arcs | `MaterialPointArcTween` or a two-axis tween instead of a straight line | medium and bold |
| Slow in and slow out | `curveIn` for arrivals, `curveOut` for exits, `linear` only for progress | always |
| Timing and spacing | same duration with longer travel reads faster; timing carries weight | always |
| Exaggeration | `easeOutBack` peak on elements 48 dp or under | medium 1.01, bold 1.05 |
| Secondary action | one supporting element at 30 percent of the primary amplitude | never competing with the hero |
| Staging | one thing moves, everything else holds still | always |

## One hero

One hero moment per screen. The catalogue marks hero rows with `tier: hero`; the selector drops them unless the inventory names the hero element, and never returns two. A hero is a shared element, a staged entrance, or a completion moment. If two things compete for attention, neither reads. A `Hero` rides the route transition and never gets a duration of its own.

## Direction and distance

- Push goes forward and pop goes back. Mirror the direction in RTL through directional APIs, never by flipping pixels.
- Near surfaces move less than far ones: a dialog moves 8 to 26 px, a page changes place.
- Never animate a change the user did not cause, unless data arrived or a sync finished. Then use the quietest option in the mode.

## Reduced motion

One gate, three outcomes, matching the `reduced` column in the catalogue.

```dart
bool reduced(BuildContext c) => MediaQuery.maybeOf(c)?.disableAnimations ?? false;

Duration gate(BuildContext c, Duration d, String policy) => switch (policy) {
      'instant' => reduced(c) ? Duration.zero : d,
      'fade' => reduced(c) ? const Duration(milliseconds: 100) : d,
      _ => d, // 'none': the motion is already safe at any setting
    };
```

- `instant`: the state change stays, the travel, scale, stagger and loop go.
- `fade`: a short cross-fade replaces the travel. This is the one case where the sample and the rule agree: a fade is not a travel.
- `none`: pointer feedback and focus rings, which aid comprehension and are not vestibular triggers.
- Custom routes do not honour the flag themselves: check it inside `transitionsBuilder` and return the child unchanged.
- Also honour `accessibleNavigation` for autoplaying carousels, and `prefers-reduced-motion` on web through the same `MediaQuery` value.

## Never animate

- `width`, `height`, `padding`, `fontSize`, `constraints`, or elevation and shadow across a large subtree. Layout and shadow re-raster every frame.
- A per-frame value through `setState`, a controller in `build`, or one controller per list item.
- More than one hero, or a screen the user opens fifty times a day.
- A list longer than a screenful, or items while scrolling.
- `Curves.elasticOut` on a control the user must hit.
- A decorative loop behind content, especially under a `BackdropFilter`.
- A `SpringSimulation` and `Curves.easeOutBack` inside one sequence.
- More than 3 flashes per second, or a full-screen white flash.
- A duration literal in a widget when the theme token already holds it.

## Tokens

Put the mode in the theme so one switch changes the whole app. Full class, with a `lerp` that actually interpolates: `examples/motion_spec.dart`.

```dart
final motion = Theme.of(context).extension<MotionSpec>() ?? MotionSpec.medium;
// ThemeData(extensions: const [MotionSpec.medium])
```

Two rules the class must keep: `copyWith` for every field, and `lerp` that blends every numeric and `Duration` field so a theme change animates instead of stepping. A `lerp` that returns one side or the other is a bug, not a shortcut.

## Anti-slop

- Space, hairlines and one accent beat cards, shadows and gradients. The generic look is five colours and a drop shadow on everything.
- Use the type scale that exists. Never hand-pick a font size, an inset, or a radius.
- One accent, and it only ever marks active, now or mine.
- Contrast and a 48 dp tap target are not optional.
- If a decorative element carries no information, delete it before animating it.

## Audit before delivery

Four questions, answered in the report:

1. What does each motion tell the user: where it came from, what changed, or that the app heard them?
2. Does anything move that the user did not cause?
3. Is any hero competing with another hero?
4. Would the screen read the same with every animation removed? If yes, the motion is decoration, not hierarchy.

## Out of scope

Spatial computing, watchOS, Android home-screen widgets, Live Activities, TV: Flutter has no runtime there. After Effects and Figma plugin mechanics are process, not a Flutter surface. `catalogue.md` carries the same list next to the rows it does not have.
