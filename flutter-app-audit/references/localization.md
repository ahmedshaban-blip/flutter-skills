# Localization

Read this when: the app ships more than one locale, or the detection output reports missing keys, hardcoded strings or no localization setup.

Localization completeness is a finding here, not a preference: a shipped locale with missing keys shows the key or the fallback language to a real user.

## Start from the detection output

- `l10n.enabled`: whether `flutter_localizations` and `intl` are declared, and whether `l10n.yaml` exists.
- `l10n.template`: the template ARB the project generates from.
- `l10n.arb_files`: every ARB with its key count.
- `l10n.missing`: per locale, the keys the template has and that locale does not, capped with a total.
- `l10n.extra`: keys a locale carries that the template dropped, which is how a renamed key hides.
- `l10n.hardcoded`: the Dart files where a user-facing string sits in the widget.

Open the files the output names, not the tree.

## Missing and stale keys

- A key in the template and not in a shipped locale: the screen shows the fallback or the key itself. Severity by where it lands: a payment or an error screen is High, a settings label is Medium.
- A placeholder count or a type that differs between locales (`{count}` in one, `{n}` in another), which throws at runtime in that locale only.
- A plural that exists in one language and not another, so a count renders wrong.
- A key that is present but still the English text copied across, when the app claims that locale.
- An ARB with a broken JSON or a duplicate key, which fails generation.
- A generated localization file committed while its source ARB changed, or the reverse.

## Hardcoded strings

The signal names the file; confirm each hit is user-facing before reporting it.

- A `Text('...')`, a `labelText:`, a `hintText:`, a `title:`, a `SnackBar` message, a dialog title or an error string in Dart.
- A string in a constant file or a theme that is really copy.
- A string built by concatenation, which no translation can reorder.
- A date, a number, a currency or a duration formatted by hand instead of `intl`.
- A store listing or a permission rationale that lives in the app and not in the store console.

Report one finding per file or per screen with a count, not one per string, unless the string is a Critical path (payment, auth, destructive confirmation).

## Locale behavior

- A locale the app declares but has no ARB for.
- `supportedLocales` that omits a shipped ARB, so the translation never loads.
- A fallback that is not the template language, or a `localeResolutionCallback` that overrides the device choice.
- Dates, numbers and currencies rendered in the device locale when the value is a fixed business value.
- A right-to-left locale without `Directionality` or with `left`/`right` in the layout ([accessibility.md](accessibility.md)).
- Text in a language the app does not declare, reachable from a deep link or a stored setting.

## What to report

One line per problem, with the locale, the count and the file:line of the first occurrence. Missing keys: the locale, the number missing, the worst three keys by name. Hardcoded strings: the file, the count, and the screen the user reaches. Never propose a translation you cannot verify; the fix prompt asks for the keys to be added and the text left to the project's own translation flow.
