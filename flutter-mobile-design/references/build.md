# Building it

Read this when writing the Dart: file layout, tokens, strings and tests.

The Flutter Lead's rules. They are structural, so they are checked by reading the
file list and the diff, not by opinion.

## Where files go

```
lib/features/<feature>/presentation/screens/<name>_screen.dart
lib/features/<feature>/presentation/widgets/<name>.dart
lib/features/<feature>/presentation/widgets/<name>_skeleton.dart
```

- One widget per file. A private helper widget inside a screen file counts as a
  second widget and gets its own file.
- A screen file holds the `Scaffold` and the composition, not the pieces.
- The skeleton is its own widget, next to the screen it mirrors.

## Size

- **150 lines per file, maximum.** Over that, split by responsibility, not by
  chopping the build method in half.
- A build method longer than about 60 lines is a sign the pieces belong in
  widgets.
- No file that exists only to re-export another.

## Tokens, never literals

| Instead of | Use |
| --- | --- |
| `Color(0xFF1B1B1F)` | `context.colors.surface` (or the project's accessor) |
| `EdgeInsets.all(16)` | `EdgeInsets.all(context.spacing.md)` |
| `SizedBox(height: 12)` | the spacing scale's step |
| `fontSize: 15` | `Theme.of(context).textTheme.bodyMedium` |
| `fontFamily: 'Cairo'` | the family the theme configures, or `Cairo` only when it configures none |
| `BorderRadius.circular(12)` | the radius token |

If the token does not exist yet, add it to `lib/core/theming` first (gate 3),
then use it. Never the other way round.

## Strings

- No user-facing string in `presentation/`. It comes from the project's strings
  layer, or from a single file that the project can localise later.
- If the project has no strings layer, say so and put the copy in one place
  rather than inline, so moving it later is one edit.
- Right-to-left is the default here: use `EdgeInsetsDirectional`, `AlignmentDirectional`,
  `TextAlign.start`, and mirrored icons for back and forward.

## States

Each of the six states from [standards.md](standards.md) is a widget, selected by
one switch in the screen, so the state is testable without a network:

```dart
switch (state) {
  LoadingState() => const OrderSkeleton(),
  EmptyState() => const OrderEmpty(),
  ErrorState(:final message) => OrderError(message: message),
  ...
}
```

## Tests

- A widget test per state: loading, empty, error, and the loaded screen.
- A golden or a screenshot at real size for the loaded screen.
- A test that the skeleton and the page share their block structure: pump the
  skeleton, pump the page, and assert the same number of block keys.
- `flutter analyze` clean, with no new ignores.
