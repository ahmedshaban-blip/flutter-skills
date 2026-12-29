# Store readiness

Read this when: store readiness is in scope: data safety, the privacy manifest, permission justifications, or a listing that must match the app.

The finding is always a mismatch between what the app does and what the store is told, or a required declaration the app cannot support.

## Google Play

- **Data safety**: the form declares what is collected, shared, encrypted in transit and deletable. Compare it with what the code sends: analytics, crash reporting, ad identifiers, the account fields, the device identifiers, location. Name each gap with the code that contradicts the form.
- **Permission declarations**: a sensitive permission (SMS, call log, background location, all files, exact alarms, a foreground service type) needs a justification the reviewer accepts. Name the permission, its manifest line, and the feature that needs it, or say there is none.
- **Account deletion**: an app with accounts must offer deletion in the app and a web route. Check both exist.
- **Target API level**: the level the store requires now, against `targetSdk` in the build file.
- **Ads and families**: an ads declaration when ad code ships, and the families policy when the app targets children.
- **Content rating and the listing**: screenshots and descriptions that promise a feature the build does not have.

## App Store

- **Privacy manifest**: `PrivacyInfo.xcprivacy` present, with the required-reason APIs the app and its SDKs use (file timestamps, user defaults, disk space, active keyboards), and the collected data types that match the code.
- **Tracking**: `NSUserTrackingUsageDescription` present exactly when tracking happens, and the ATT prompt asked at the right moment, not at launch.
- **Usage descriptions**: each `NS*UsageDescription` matches a capability the app actually requests, and says why in the user's terms. A camera string for an app that never opens the camera is a rejection risk.
- **Login**: Sign in with Apple offered when another third-party login is offered.
- **Background modes**: each declared mode has a feature that uses it.
- **Encryption**: the export compliance answer matches what the app uses.

## Links and verification files

- `assetlinks.json` for Android App Links, at the domain's `/.well-known/`, with the release certificate's fingerprint.
- `apple-app-site-association` for Universal Links, with the right paths and team id.
- `app-ads.txt` when ads ship, at the developer website's root.
- A privacy policy URL that resolves, and matches the data the app collects.

## What cannot be settled by reading

A reviewer's decision, a console form's current wording, a store policy that changed this month: check the live policy page when the audit is online, quote the requirement, and mark the app's side `unverified` when only the console can confirm it. Never state a policy requirement from memory.

## Evidence to quote

The manifest permission line, the plist key, the SDK call that contradicts the data safety answer, the missing verification file's path. One line each.
