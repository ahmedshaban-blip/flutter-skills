# Checks, Phase 1

Twelve checks. Each names its control, weakness, Top 10 tag and profile. Default severity is where the check starts; the agent moves it by what is reachable at the line, by the rule in [report.md](report.md).

| ID | Finds | Control | MASWE | Top 10 | Profile | Starts at |
| --- | --- | --- | --- | --- | --- | --- |
| ST-01 | A credential written into Dart source: provider keys, private key blocks, JWTs, an assigned token or password | MASVS-STORAGE-1 | MASWE-0004 | M1 | MAS-L1 | Critical for a key block or a live provider key, Medium for a generic assignment |
| ST-02 | Secret material in the package: `key.properties`, `.env`, a keystore, a `.p12`, a `.pem` | MASVS-STORAGE-1 | MASWE-0004 | M1 | MAS-L1 | Critical when it is not gitignored, Info when it is |
| ST-06 | A token, password, auth header or personal data reaching a log call | MASVS-STORAGE-2 | MASWE-0005 | M9 | MAS-L1 | High for a credential, Medium for personal data |
| ST-07 | Android backup that captures app data: `allowBackup` true or absent, or backup rules that include sensitive files | MASVS-STORAGE-2 | MASWE-0006 | M9 | MAS-L1 | Medium |
| NW-01 | Cleartext allowed: `usesCleartextTraffic`, `cleartextTrafficPermitted`, ATS arbitrary loads, an insecure HTTP exception | MASVS-NETWORK-1 | MASWE-0026 | M5 | MAS-L1 | High |
| NW-02 | Certificate validation disabled: `badCertificateCallback` returning true, a global `HttpOverrides`, `onBadCertificate` accepting | MASVS-NETWORK-1 | MASWE-0027 | M5 | MAS-L1 | Critical |
| NW-03 | An `http://` endpoint in Dart or config | MASVS-NETWORK-1 | MASWE-0026 | M5 | MAS-L1 | High |
| PL-01 | An exported Android component with no permission guarding it | MASVS-PLATFORM-1 | MASWE-0032 | M8 | MAS-L1 | High |
| PL-03 | A WebView with unrestricted JavaScript and a navigation delegate that allows every host | MASVS-PLATFORM-2 | MASWE-0035 | M8 | MAS-L1 | High |
| RS-01 | A release build command with no `--obfuscate` and no `--split-debug-info` | MASVS-RESILIENCE-3 | MASWE-0059 | M7 | MAS-R | Medium |
| RS-02 | A debug artifact that reaches release: `debuggable` in a main or release manifest, the debug banner, a test ad unit | MASVS-RESILIENCE-4 | MASWE-0061 | M7 | MAS-R | Critical for `debuggable`, Low for a banner |
| CD-01 | `targetSdk` below the current Google Play requirement, or `minSdk` below the platform floor | MASVS-CODE-1 | MASWE-0042 | M8 | MAS-L1 | High |

## Judging each one

**ST-01.** The scanner reports the line with the value replaced. Open the line and decide what the value is. A key that grants access to a service, a private key block, a live provider secret: Critical, and the fix is rotation first. A Google API key of the `AIza` shape, a Firebase client config, a project id: publishable, Info, and say so once. A value assembled from two constants, a key in an asset, a key in a platform file: the scanner may miss it, and a miss is not a pass, so say in the coverage row that the pattern class was read by hand.

**ST-02.** Present and gitignored is normal for `key.properties` and `.env`: Info, one line. Present and not ignored, or tracked in git history: Critical. A keystore in the tree is always Critical, and the fix is a new key plus a rotation, not a deletion.

**ST-06.** A log call is a finding when the value is a credential or personal data and the call is in a path that ships. `debugPrint` behind `kDebugMode` is Info. A `print` in a release path is High.

**ST-07.** Android's default is `allowBackup=true`, so an absent attribute is a finding, not a pass, and the finding says it comes from the platform default. The fix is `allowBackup="false"`, or backup rules that exclude the token files, and the second is better when the app has legitimate backup needs.

**NW-01.** `usesCleartextTraffic="true"` in a main manifest is High. A network security config that permits cleartext for a named domain is Medium, and the finding names the domain. An ATS exception with a domain and a justification is Info.

**NW-02.** Read the block. A callback that returns true, or an override that installs one globally, is Critical: every TLS guarantee is gone for that client. A callback that compares a pin and returns false on mismatch is not a finding, and the report says the pin was seen.

**NW-03.** Exclude loopback, the emulator host, and XML namespace URLs. An `http://` host that carries data is High. An `http://` host in a comment is not a finding.

**PL-01.** `android:exported="true"` with no `android:permission` is High when the component does something, and Info when it is a launcher activity that only opens the app. An absent `exported` on a component with an intent filter is `suspected`: the platform default made it exported before API 31.

**PL-03.** Both halves must be present in the same WebView: unrestricted JavaScript, and a navigation decision that allows any host. Unrestricted JavaScript with a host allowlist is Info. A JavaScript channel that hands native capability to the page is a separate finding, and Phase 2 owns it.

**RS-01.** Read the command, not the file. `flutter build apk --release --obfuscate --split-debug-info=build/symbols` passes. The finding says what to add, and that obfuscation renames symbols: it does not encrypt resources and does not stop reverse engineering.

**RS-02.** `android:debuggable="true"` in `src/main` or `src/release` is Critical. The same attribute in `src/debug` is not a finding. The debug banner is Low. A test ad unit id is Low.

**CD-01.** The baseline and its source are in `scripts/data/baseline.json`, and the report prints both. When the baseline is older than 90 days, verify the requirement at `https://developer.android.com/google/play/requirements/target-sdk` before judging. A gradle file whose value is `flutter.targetSdkVersion` is `blocked` for that file, with the reason: the number comes from the Flutter plugin, so it must be read from the merged manifest or the resolved build.

## Fix recipes

Only in audit-then-fix mode, one finding at a time, with the diff shown first.

| Check | Fix | Never |
| --- | --- | --- |
| ST-01 | Remove the constant, read the value from `--dart-define` at build time or from the backend, then rotate the key | Commit a new key in its place |
| ST-02 | Add the file to `.gitignore`, remove it from the index, rotate the secret | Delete a keystore without a replacement plan |
| ST-06 | Remove the value from the call, or guard the call with `kDebugMode` | Change the log's purpose or its level elsewhere |
| ST-07 | Set `allowBackup="false"`, or add `dataExtractionRules` with excludes | Touch anything else in the manifest |
| NW-01 | Remove the cleartext flag, or narrow the config to the one domain that needs it | Remove a flag a local dev flow depends on without saying so |
| NW-02 | Delete the callback and the override | Replace it with a pin that fails closed with no update path |
| NW-03 | Change the scheme to `https` in the constant | Rewrite the client or the interceptor |
| PL-01 | Set `android:exported="false"`, or add the narrowest permission | Remove an intent filter the app needs |
| PL-03 | Restrict the navigation delegate to the app's own hosts | Turn off JavaScript the page needs |
| RS-01 | Add `--obfuscate --split-debug-info=<dir>` to the command and keep the symbols | Claim obfuscation is a security control |
| RS-02 | Remove the attribute, the banner, or the test id | Change a build type's purpose |
| CD-01 | Raise `targetSdk` to the baseline, then re-run the audit | Raise `minSdk` to the same number without asking |
