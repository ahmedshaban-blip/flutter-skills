# Checks

Fifty checks in eight groups. Each line is the judging rule: what the check found, what decides it, and what a fix may change. The scanner's finding carries the evidence; this page decides whether it stands.

`S` marks a check that returns `suspected` by design. It points at a place to read, and the agent's read is the verdict.

## Storage

- **ST-01** Credential in Dart source. Judge: a key that grants access is Critical and needs rotation; a publishable identifier (`AIza` Google keys, a Firebase client config) is Info. Fix: remove, load from build or backend, rotate.
- **ST-02** Secret file in the tree. Judge: gitignored is Info, one line; tracked or untracked and not ignored is Critical. A keystore is always Critical. Fix: ignore it, rotate what it held, never delete a signing key without a replacement.
- **ST-03** `S` Token or personal data in preferences or a plain file. Judge: is the value a credential or personal data, and is the file readable by another app or a backup. Fix: move it to the keystore.
- **ST-04** Secure storage weaker than the data. Judge: `first_unlock` or `passcode` accessibility, `resetOnError`, or Android without encrypted preferences. Fix: `first_unlock_this_device`, `resetOnError: false`, encrypted preferences.
- **ST-05** `S` Unencrypted store with personal data. Judge: a personal-data column and no encryption wrapper. Fix: encrypt the store, or keep personal data out of it.
- **ST-06** Sensitive value in a log call. Judge: a credential or personal data on a path that ships. Fix: drop the value, or guard with `kDebugMode`.
- **ST-07** Android backup captures app data. Judge: `allowBackup` true, or absent (the platform default is true). Fix: `false`, or extraction rules that exclude the token files.
- **ST-08** `S` Authorization header near a cache write. Judge: is the header written to disk with the response. Fix: a cache that drops credentials, or a memory-only cache.

## Cryptography

- **CR-01** ECB, a fixed IV, or a key literal. Judge: is it protecting real data. Fix: an authenticated mode, a random IV per message, a key from the keystore.
- **CR-02** Fast hash on a password. Judge: is the input a password. Fix: bcrypt, scrypt or Argon2, and prefer the server.
- **CR-03** `Random()` for a security value. Judge: must an attacker fail to guess it. Fix: `Random.secure()`.
- **CR-04** Key read from storage the app can read. Judge: does the key protect data at rest. Fix: generate it in the keystore, keep a handle only.
- **CR-05** `S` No rotation, no invalidation on enrollment. Judge: long-lived keys on sensitive data. Fix: invalidate on enrollment change, plan rotation.

## Authentication

- **AU-01** `S` Local value deciding what the user may do. Judge: does a server enforce the same rule. Fix: enforce on the server; the client check is presentation.
- **AU-02** `S` Logout that leaves the session alive. Judge: does the token, the cache or the push registration survive. Fix: clear all three in the same path.
- **AU-03** `S` Biometric check that only flips a boolean. Judge: is the data readable without passing the check. Fix: bind the key to the check.
- **AU-04** `S` Refresh with no single-flight guard. Judge: can two requests each refresh. Fix: one in-flight future; refresh token in the keystore.
- **AU-05** `S` Deep link routed with no session check. Judge: does the destination render data without a session. Fix: check the session on the route.
- **AU-06** `S` Sensitive action with no re-authentication nearby. Judge: is the action sensitive and nothing upstream re-authenticates. Fix: ask for the device credential.

## Network

- **NW-01** Cleartext allowed. Judge: does the release build allow plain HTTP. Fix: remove the flag, or narrow it to one domain.
- **NW-02** Certificate validation disabled. Judge: a callback or override that accepts anything. Fix: delete it and let the platform validate.
- **NW-03** Plain HTTP endpoint. Judge: does that host carry data. Fix: `https`. Ignore loopback, the emulator host and namespace URLs.
- **NW-04** `S` Pinning claimed with no pin. Judge: read the claim and search for the pin. Fix: pin the key with a backup pin and a rotation plan.
- **NW-05** `S` Backend or exception text shown to the user. Judge: does the value come from a response or an exception. Fix: a fixed message, detail in the log.

## Platform

- **PL-01** Exported component with no permission. Judge: a launcher activity must be exported, so it is never a finding; anything else that acts on data is. Fix: `exported="false"`, or the narrowest permission.
- **PL-02** `S` Link parameter used as a destination. Judge: is there an allow-list between the parameter and the sink. Fix: allow-list the host and the routes.
- **PL-03** WebView with unrestricted JavaScript and any host. Judge: both halves in the same WebView. Fix: restrict the navigation delegate.
- **PL-04** JavaScript channel to page content. Judge: can the handler do more than read what the page may have. Fix: narrow the channel, validate every message.
- **PL-05** `S` URL scheme or associated domain wider than the flows. Judge: a wildcard, or a scheme another app can claim. Fix: narrow to what the app owns.
- **PL-06** `S` Sensitive screen with no screenshot guard. Judge: is the screen capturable and does it show a credential. Fix: `FLAG_SECURE`, cover on resign active.
- **PL-07** Code or personal data in a notification body. Judge: does it show on a locked device. Fix: a neutral line, the code inside the app.
- **PL-08** Credential to the clipboard. Judge: is the value a credential. Fix: do not copy it; if it must be, clear it and flag it sensitive.
- **PL-09** Provider path reaching the storage root. Judge: does the path leave the app's own files. Fix: narrow the path.

## Code and dependencies

- **CD-01** `targetSdk` below the Play baseline. Judge: the baseline in `scripts/data/baseline.json`, with its source and date. Fix: raise it, then re-run. A value from the Flutter plugin is `blocked`.
- **CD-02** `S` No update gate. Judge: can a security fix reach a user who never updates. Fix: a minimum-version check with a blocking screen.
- **CD-03** Dependency with a known advisory. Judge: the advisory and the resolved version, from OSV. Fix: upgrade past the fix, or remove the package. Blocked without `osv-scanner`.
- **CD-04** Unpinned git or path dependency. Judge: can the shipped code change without a review. Fix: pin to a commit or a tag.
- **CD-05** `S` Untrusted value reaching a sink. Judge: where the value comes from. Fix: validate and encode at the sink.
- **CD-06** Code loaded from outside the bundle. Judge: `Isolate.spawnUri`, `dart:mirrors`, `Function.apply` on a server string. Fix: remove it.
- **CD-07** `S` Server field used as a destination. Judge: is the field allow-listed. Fix: validate against fixed values.

## Resilience (profile MAS-R)

- **RS-01** Release build without obfuscation. Judge: the shipped command. Fix: `--obfuscate --split-debug-info`, keep the symbols. Obfuscation renames symbols: it does not encrypt resources and does not stop reverse engineering.
- **RS-02** Debug artifact in release. Judge: `debuggable` in a main or release manifest, the banner, a test ad id. Fix: remove it.
- **RS-03** Release signed with the debug key, or a keystore in the repo. Judge: either one is Critical. Fix: a release key held outside the repository.
- **RS-04** `S` No root or jailbreak signal. Absence, not a defect: Low unless the threat model needs it.
- **RS-05** `S` No integrity or attestation check. Same: Low unless the threat model needs it.

## Privacy (profile MAS-P)

- **PV-01** `S` Permission with no matching code. Judge: does anything in the project need it. Fix: remove it, or add the path that justifies it.
- **PV-02** `S` Ads SDK before consent. Judge: does the SDK start before a consent call. Fix: initialize after the gate.
- **PV-03** `S` Identifier used to link a user. Judge: is it stable across sessions and used for tracking. Fix: a per-install random id.
- **PV-04** `S` Declaration not matching the code. Needs `--store-listing`; skipped without it. Judge: a category collected and not declared.
- **PV-05** `S` No delete or export path. Judge: does the app store personal data and offer no control. Fix: a delete and an export path that reach the server and the store.

## What a fix never touches

App logic, a screen flow, state, a business rule, an architecture. A dependency, without a yes for that package. A keystore, a signing file, a key: reported for rotation, never generated or deleted by the skill. `pubspec.yaml` and the lockfile. And nothing outside the finding's own hunk: the diff shows one change, and the rest of the file stays byte for byte.

A fix that would need any of those is written as a recommendation in the report, with the reason, and the finding stays open.
