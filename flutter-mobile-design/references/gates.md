# The gates

Read this when a screen needs the trigger, motion, responsive, theming or edit question answered.

Five gates. A gate is a question with a defined default, asked once, answered before the work it blocks. Ask them together, in one message, so the user answers once instead of five times.

## Gate 0 - Does this skill run at all?

Read the project before deciding. Routes and screens first:

```
rg -n "class .*Screen|GoRoute|MaterialPageRoute|onGenerateRoute" lib
ls lib/features/*/presentation/screens lib/features/*/presentation/widgets 2>/dev/null
```

- **The screen or feature does not exist yet** - this skill runs, from step 1.
- **It exists and the work is not a design change** (logic, data, a bug in behaviour) - this skill does not run. Say so and stop.
- **It exists and the work is an edit to its design** - this skill runs on the edit path, which starts at gate 4 and then runs only the roles the delta needs.

Do not start designing a screen that is already in the project without saying that it is there.

## Gate 1 - Motion

Every screen is scanned for elements that need motion: the primary action's result, a list entering, a sheet or dialog, a state change, a gesture.

- Ask: **do you want motion on this screen?** A yes or no, in one question.
- On yes, motion always goes through `flutter-motion-design`. This skill does not invent durations or curves of its own, and the preview page rule in [preview.md](preview.md) still holds: the page is built and shown before any Dart is written.
- **If `flutter-motion-design` is not installed**, say so plainly, name what would be missed, and ask whether to continue without motion or to install it first. Do not silently drop motion, and do not fake it with ad-hoc curves.
- On no, record the decision in `.agent/design/<screen>.md` and move on. A no is a real answer, not a gap.

## Gate 2 - Responsive

Two routes, and the user picks one. Do not pick for him.

```
grep -n "flutter_screenutil" pubspec.yaml
```

- **`MediaQuery`** - no dependency, sizes derived from the layout constraints. The default when the project has no design-size convention.
- **`flutter_screenutil`** - the project's design size drives `.w`, `.h`, `.sp`. Only offer it when it is already in `pubspec.yaml`; if it is not, say it would be a new dependency and let the user decide.

State which one the project already uses when `pubspec.yaml` answers it, and ask only when it does not.

## Gate 3 - Theming

Read `lib/core/theming` before writing a widget:

```
ls lib/core/theming
rg -n "ThemeData|ColorScheme|TextTheme|ThemeExtension" lib/core/theming lib
```

- **It exists** - every colour, size, space and font comes from it. Extend it rather than working around it.
- **It does not exist** - propose the structure (tokens, `ThemeExtension`s, the type scale and the font), show it, and get an approval before creating it. Do not scatter constants through the feature and call them tokens later.

No hardcoded colour, spacing or font size anywhere in `presentation/`, and no font outside the one the theme configures: if the theme configures none, Cairo is the default and nothing else is introduced. A literal is a finding in the council's Flutter pass.

## Gate 4 - Editing a design that exists

When the work edits an existing page or its design, two things are at risk: the design system, and the skeleton that mirrors the page.

1. **Work out what would change** in the tokens or the design system: a colour, a radius, a type role, a font, a component's shape, a spacing step.
2. **Tell the user what changes, in named terms.** "The card radius goes from 12 to 16 and the secondary surface darkens one step" is a change he can judge. "Some design updates" is not.
3. **He approves, or he keeps the current design.** Keeping the current one is a normal answer: then the edit is made inside the existing system.
4. **The roles run on the delta, not on the whole screen again.** Design Lead and UX / IA always run, scoped to what is being added, what is removed, and how the page's hierarchy re-orders because of it. UI Designer runs when the change touches the visual system or adds a component. Motion Designer runs when the change involves motion. Accessibility and the Flutter Lead always run. The table is in [team.md](team.md).
5. **The skeleton stays in sync.** Any element added, removed or reordered on the page is mirrored in its skeleton in the same change, so the skeleton still has the same blocks in the same places. A skeleton that no longer matches its page is a blocking item for the UX Critic and for the Flutter Auditor, not a follow-up.

The council reviews the edit like any other screen: all five members, with the Design Critic's added question and the escalation rules in [council.md](council.md).

## Gate 5 - Capture, before the council

Not a question with a default this time: a stage. The council does not sit until the matrix is captured, and at this gate you ask the user once, numbered:

1. goldens in CI (the default, no device needed)
2. a real device through `flutter-hillclimb` (ask for the VM Service URI)
3. both

A missing cell is an open item. If the device route fails, say what is missing and fall back to the goldens only with his agreement. Detail: [capture.md](capture.md).
