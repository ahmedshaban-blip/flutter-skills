# Release readiness

Read this when: signing, the keystore, flavors, version numbers or the release pipeline are in scope.

## Signing

- `key.properties` referenced by the build file and missing from the machine: the release build fails, so the audit says which file and which line references it, and whether the project documents how to supply it.
- A keystore, a `.jks`, a `.p12` or a `key.properties` committed to the repository: Critical, and the fix is rotation, not deletion.
- `signingConfig = signingConfigs.debug` on the release build type: the artifact is debug-signed and cannot be published as an update to a released app.
- A signing key whose alias or password comes from a hardcoded string.
- iOS: a team and a provisioning profile the project expects, an export options file that is missing, a capability enabled in the code but not in the entitlements.
- An upload key and an app signing key confused in the documentation, which loses the update path when the key changes.

## Version and identity

- `version:` in `pubspec.yaml` with a build number that does not increase, or a version the store already has.
- `applicationId` or bundle id changed between builds, which the store reads as a different app.
- A flavor with no distinct application id, so two flavors cannot be installed side by side.
- The app name, the icon and the version that disagree between the store listing and the build.

## Configuration that must not ship

- A dev or staging base URL, a debug Firebase provider, a test ad unit id, a sandbox key or a seeded test account in a release build.
- `kDebugMode` guards missing around a log, a banner or a diagnostic screen.
- `assert` used for a production check, which disappears in release.
- A `--dart-define` the build needs and the pipeline does not pass, so a release silently uses a default.
- Logging left on, with the level or the sink that writes to disk.

## The pipeline

Read `.github/workflows` and any other CI config the detection output lists.

- A release workflow that builds without signing secrets, or signs with a secret exposed to a pull request from a fork (`pull_request_target` plus a checkout of the PR head).
- Secrets in the workflow as plain text rather than a secret store, or a secret echoed in a step.
- A workflow that publishes on any push to a branch rather than a tag.
- No artifact retention for the signed build and its symbols, so a crash cannot be symbolicated later.
- A build step that runs `pub get` with a floating constraint, so two builds of one commit differ.
- Tests that do not gate the release build.
- A tag that can be moved, or a release that can be re-published over an existing version.

## Verification without shipping

You may read the workflow, the build file, the entitlements and the version. You may not sign, publish, upload or deploy. When the only way to settle a signing question is a real build, the finding is `unverified`, with the exact command he would run and what to look for in its output.

## Evidence to quote

The build file line with the signing config, the workflow step with the secret, the `version:` line, the entitlements key. One line each, with `file:line`.
