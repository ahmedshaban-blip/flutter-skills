# motion demo

One real screen - a task list with a detail route, a sheet, a dialog, a menu and a primary action -
animated with the numbers from `flutter-motion-design`. Not a gallery of demos: the point is to feel
the skill's pace on something that looks like an app.

The mode (calm / medium / bold) and reduced motion are switchable while the app runs, from the bar at
the bottom of the screen, so the same interaction can be compared without a rebuild.

## Where the numbers come from

Everything the app animates is read from two files, and nothing is typed at a call site:

| file | holds |
|---|---|
| `lib/src/motion/mode_tokens.dart` | the skill's mode table: enter, exit, move, travel, scale from, stagger, max staggered, hero |
| `lib/src/motion/motion_rows.dart` | the catalogue rows this screen uses: each row's calm/medium/bold durations, its curve, its reduced-motion outcome, and the geometry the row's own sentence states |

The reduced-motion gate is the skill's: `instant` drops the travel, scale and stagger and keeps the
state change; `fade` replaces them with a 100 ms fade; `none` leaves pointer feedback alone.

`flutter-motion-design/tests/test_app_tokens.py` fails if either file stops matching the skill's
`references/policy.md` and `references/catalogue.md`, and fails if any file outside `lib/src/motion/`
holds a duration of its own.

## Running it

The Android platform folder is generated rather than committed, so the app is always built against the
Flutter toolchain that is actually installed:

```sh
cd motion-demo-app
flutter create --platforms=android --org com.ahmedshaban --project-name motion_demo .
flutter pub get
flutter run
```

The APK is built by `.github/workflows/motion-demo-apk.yml` and attached to the `motion-demo-latest`
release; the workflow runs `flutter analyze` and `flutter test` first.

## What to look at

- **The list** enters staggered (`list.stagger`), the first screenful only.
- **A row** opens the detail screen with a fade and a rise (`nav.push`).
- **New task** opens a sheet from 24 px below (`overlay.sheet`), and the check that lands afterwards
  scales in (`state.success`).
- **Delete** asks in a dialog that scales 0.92 to 1 with `easeOutBack` (`overlay.dialog`).
- **The menu** in the app bar grows from its anchor (`overlay.menu`).
- **The button** presses to 0.97 with a tint (`button.press`) - the one motion that stays under
  reduced motion, because pointer feedback is not a vestibular trigger.
- **The header image** fades in over its placeholder (`media.image-fade`).

Switch to bold and the same interactions take 950 ms with 26 px of travel and 55 ms between rows;
switch to calm and they take 250 ms with 8 px and no stagger at all.
