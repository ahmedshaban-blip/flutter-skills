# App side: make the app drivable

`fp` only works against an app that carries the Pilot binding. That binding
ships with this repo in `packages/pilot_flutter`, a renamed fork of LeanCode's
`marionette_flutter` 1.1.0 with the same extension names and wire format.

## 1. One command

```bash
fp setup-app ../my_app            # --dry-run to look first, --package to override
```

It does two independent things and reports each one:

| Line | Meaning |
| --- | --- |
| `pubspec.yaml: ok (pilot_flutter -> ../../flutter-pilot/packages/pilot_flutter)` | the dependency is there and points at this package |
| `pubspec.yaml: added (...)` | it was missing; it was inserted under `dependencies:` |
| `pubspec.yaml: warn (...)` | present but pointing somewhere else, or not a path dependency: left untouched |
| `lib/main.dart: ok (main() already calls PilotBinding)` | nothing to do |
| `lib/main.dart: added (...)` | the `kDebugMode` block was inserted, or `WidgetsFlutterBinding.ensureInitialized()` was replaced by it |
| `lib/main.dart: warn (...)` | `main()` already initializes another binding, or has no block body: left untouched |

Nothing is ever rewritten twice: a second run prints `nothing to change` and
leaves both files byte-identical. Line endings are preserved.

Then `flutter pub get`, and **hot restart** or relaunch: the binding is set up
in `main()`, and a hot reload does not re-run `main()`.

## 2. By hand

`pubspec.yaml`:

```yaml
dependencies:
  pilot_flutter:
    path: ../flutter-pilot/packages/pilot_flutter
```

`lib/main.dart`:

```dart
import 'package:flutter/foundation.dart';
import 'package:pilot_flutter/pilot_flutter.dart';

void main() {
  if (kDebugMode) {
    PilotBinding.ensureInitialized();
  } else {
    WidgetsFlutterBinding.ensureInitialized();
  }
  runApp(const MyApp());
}
```

Flutter allows one `WidgetsBinding` per process. If another package already
owns it (Sentry, a crash reporter, an SDK), mix `PilotBindingMixin` into one
combined binding instead of calling `ensureInitialized` twice. Get this wrong
and the app hangs on the splash screen, because the binding assertion is
swallowed before `runApp`.

## 3. A custom design system needs one configuration

Zero config recognizes Flutter's own widgets (`ElevatedButton`, `TextField`,
`Switch`, ...) and reads text from `Text`, `RichText`, `EditableText`,
`TextField`, `TextFormField`. If the app wraps its own buttons or fields, the
listing will look sparse and refs will be missing:

```dart
PilotBinding.ensureInitialized(
  PilotConfiguration(
    isInteractiveElement: (element) => switch (element.widget) {
      MyButton() || MyTextField() => true,
      _ => false,
    },
    extractText: (element) {
      final widget = element.widget;
      if (widget is MyText) return widget.data;
      return null;
    },
  ),
);
```

Match on `element.widget` with `is` or a pattern: that covers generics
(`MySelect()` matches `MySelect<String>`) and subclasses. Keep this in its own
file behind `kDebugMode`, not inline in `main.dart`.

## 4. `material_ui` / `cupertino_ui` apps

Flutter 3.50 deprecates `package:flutter/material.dart` and
`package:flutter/cupertino.dart` in favour of the standalone `material_ui` and
`cupertino_ui` packages, and they are **separate copies of the widgets, not a
re-export**: in 3.50 the framework's `material.dart` still declares its own
`src/material/*`, so an app's `ElevatedButton` is a different type depending on
which library it imported.

`pilot_flutter` here is a fork of `marionette_flutter` 1.1.0 and matches the
framework's own widget types (`package:flutter/material.dart`,
`package:flutter/cupertino.dart`). It is deliberately **not** migrated:

- its `pubspec.yaml` supports Flutter `>=3.27.0`, and `material_ui` requires
  `>=3.47.0`, so moving the fork would drop every app older than 3.47;
- matching on `material_ui` types instead would make an app still on the
  framework imports opaque, which is the common case today.

So an app that has migrated to `package:material_ui/` sees those widgets as
opaque until an integration that imports `material_ui` exists. Upstream solves
this with the separate `marionette_material` and `marionette_cupertino`
packages; they are not forked here. Until then, drive such an app with
`PilotConfiguration.isInteractiveElement` / `extractText` (section 3) covering
its widgets.

For the app's own code, follow the project's version: `package:material_ui/`
on 3.47 or newer, `package:flutter/material.dart` below that, and migrate only
when asked (`dart fix --apply --code=migrate_design_widgets`).

## 5. Check what the running app reports

```bash
marionette -i <instance> doctor            # or --uri <uri> doctor
```

It names a missing integration package, a version mismatch, or an unset
collector. `fp snap` also prints `! app not in front (...)` when the app is
not the foreground app, which makes taps miss.

## 6. Which app: URI or instance

`flutter run` prints a VM service URI. Either paste it per session with
`fp use <uri>`, or register a name once:

```bash
marionette register iphone --uri http://127.0.0.1:8181/AbC=/
fp use -i iphone
```

`marionette list` shows registered instances. With several devices running at
once, register each one; the URI changes every `flutter run`.

## 7. Where the state lives

`fp` keeps refs in `~/.flutter-pilot/state.json`, one entry per target.
Override with `FP_STATE=/path/state.json`. Delete it any time; the next
`fp snap` starts a fresh numbering.
