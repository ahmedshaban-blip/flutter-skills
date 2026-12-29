# Fix mode

The audit finds. Fix mode asks before each change, and the guard decides whether the change is even allowed. `checks.md` is not loaded in this mode; this page carries the judging line for each class and the fix.

## The loop, one finding at a time

1. Take one finding from the JSON, highest severity first.
2. Write the smallest change that closes it. One file, one hunk where possible.
3. Show the diff to the person, with the finding's `file:line`, its control, and one line on what the change does. Nothing is applied before their yes.
4. Run the guard:

```bash
git diff -- lib/core/api.dart > /tmp/fix.patch
python3 scripts/fix.py --diff /tmp/fix.patch --root . --file lib/core/api.dart
```

5. Refused: do not apply it. Rewrite it smaller, or turn the finding into a recommendation in the report with the reason.
6. Applied: re-run `scan.py run` and confirm the finding is gone and no new finding appeared. If a new one appeared, the fix was wrong: revert it and report that.
7. Next finding. Critical and High one at a time. Medium and Low may go as one batch, after a single yes that lists every change in it.

## What the guard allows

- A value change in a config file: a manifest attribute, a plist key, a gradle value, a network security config, a proguard rule, a CI build flag.
- Removing a log call, a clipboard write, a permission, a test ad id, a debug banner.
- Removing a weak crypto call (`AESMode.ecb`, `IV.fromUtf8`, `IV.fromLength`, `md5.convert`, `sha1.convert`), a `Random()` used for a security value, an `addJavaScriptChannel`, a `queryParameters[...]` destination.
- At most 12 changed lines in a file, at most 2 hunks in a file, and only files the finding names.

## What the guard refuses, and the skill never does

- `pubspec.yaml`, `pubspec.lock`, `Podfile`, `Podfile.lock`: a dependency is never added, removed or upgraded without a yes for that package, and then it is the person's edit, not the skill's.
- `key.properties`, `.env`, `*.jks`, `*.keystore`, `*.p12`, `*.pem`, `*.key`, `*.mobileprovision`: a signing or key file is never edited. A leaked key is reported for rotation.
- Any added line in a Dart file that changes behaviour: `if`, `else`, `for`, `while`, `switch`, `try`, `catch`, `return`, `await`, `setState`, `notifyListeners`, `Navigator`, a new function, a new import. That is app logic, and it is a recommendation instead.
- Any removed Dart line that is not a leak from the list above. A fix that has to delete ordinary code is not a security fix.
- Anything outside the project root, and anything over the size limits.

## The recipes

| Finding | The change | The recommendation when the guard refuses |
| --- | --- | --- |
| ST-01, ST-02 | Nothing in the code. The report names the rotation step. | Remove the constant and read it from the backend; rotate the key |
| ST-03, ST-08 | Move the value to the keystore, or drop it from the cache | If the call site is inside a data layer that would need restructuring, recommend it |
| ST-04 | `first_unlock_this_device`, `resetOnError: false`, encrypted preferences | A migration for values already stored in the clear |
| ST-05 | Nothing: encryption changes the schema | Recommend an encrypted store and a migration |
| ST-06 | Delete the log line, or add a `kDebugMode` guard | If the log is the only signal in a catch block, recommend a redacted log |
| ST-07 | `allowBackup="false"`, or extraction rules that exclude the token files | A backup rule that keeps legitimate backup working |
| NW-01 | Remove the flag, or narrow it to one domain | A domain that still needs cleartext for a legacy endpoint |
| NW-02 | Delete the callback or the override | A pinning implementation with a rotation path |
| NW-03 | `https` in the constant | A host that has no TLS |
| PL-01 | `android:exported="false"`, or the narrowest permission | A component that must stay exported for a partner app |
| PL-03, PL-04 | Restrict the delegate, remove the channel | A bridge that the page genuinely needs: a typed, validated API |
| PL-05 | Narrow the scheme or the domain | A scheme shared with a partner |
| PL-06 | `FLAG_SECURE` on the screen | A design change for the iOS snapshot cover |
| PL-07 | A neutral notification body | A notification that must carry the code for a watch |
| PL-08 | Delete the clipboard write | A share flow the product needs |
| PL-09 | Narrow the provider path | A path outside the app's files that a feature needs |
| CR-01 to CR-04 | Replace the weak call with the strong one, same signature | A migration of data encrypted with the old key |
| CD-01 | Raise `targetSdk` to the baseline | Raising `minSdk` needs a product decision |
| CD-02 | Nothing: an update gate is a feature | Recommend the gate with the screen it needs |
| CD-04 | Pin the dependency in `pubspec.yaml` | The guard refuses it: it is the person's edit |
| CD-05, CD-06, CD-07 | Remove the sink, or the dynamic load | Validation belongs in a layer the skill must not restructure |
| RS-01 | Add `--obfuscate --split-debug-info` to the build command | Keeping the symbols somewhere the release can read |
| RS-02 | Remove the attribute, the banner, the test id | A flavor that needs the debug build |
| RS-03 | Nothing: the guard refuses signing files | A new release key, held outside the repository |
| AU-01 to AU-06 | Nothing: each one needs a decision the server or the product owns | Recommend the server rule, the key binding, the step-up screen |
| PV-01 | Remove the permission | The feature that justifies it |
| PV-02 | Move the init after the consent gate | A consent flow the app does not have yet |

## After a fix

The report is regenerated, not edited by hand. A fix that leaves the same finding in the JSON did not work, and the report says so rather than claiming the fix.
