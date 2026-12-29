# Consent, ATT and regions

Read this when: consent is in scope, or iOS is a target.

## One initialization, after consent

`MobileAds.instance.initialize()` is called in exactly one place: the core's `initialize()`, after consent allows ad requests. The consent helper never initializes the SDK, and no adapter does either. Two initialization paths is the defect this section exists to prevent.

Order in the core:

1. Ask for consent (UMP), every launch.
2. Ask whether ads may be requested (`canRequestAds()`).
3. If yes, initialize once, then preload.
4. If no, stay silent. No ad request, no retry loop, no crash.

## UMP flow

```dart
final params = ConsentRequestParameters();
ConsentInformation.instance.requestConsentInfoUpdate(
  params,
  () async {
    await ConsentForm.loadAndShowConsentFormIfRequired((FormError? error) {});
    if (await ConsentInformation.instance.canRequestAds()) await core.initializeAds();
  },
  (FormError error) async {
    if (await ConsentInformation.instance.canRequestAds()) await core.initializeAds();
  },
);
```

- `requestConsentInfoUpdate` runs on **every** launch: consent can be required for the first time, or an earlier decision can expire.
- `loadAndShowConsentFormIfRequired` shows only the forms that are actually required. When none are, its callback fires immediately. Do not add your own "should I show the dialog" logic on top.
- `canRequestAds()` is false until `requestConsentInfoUpdate` has been called. Check it after the update and again after the form, and use one boolean so you do not request twice.
- A privacy options entry point is required when `getPrivacyOptionsRequirementStatus()` returns `required`. Show a real, visible control that calls `ConsentForm.showPrivacyOptionsForm`. GDPR requires a way to withdraw consent.
- On a UMP error, fall back to the previous session's state through `canRequestAds()` rather than blocking ads forever.

## Regions

- EEA, the UK and Switzerland are the GDPR markets: consent is required under Google's EU user consent policy.
- US state privacy laws are served by the same UMP messages when they are configured in AdMob.
- Do not detect the region in Dart. UMP decides what is required, per device and per message configuration. Guessing a region is how a publisher ends up showing nothing in one market or a form where it is not needed.
- Consent is a launch-time step, not a one-time onboarding screen.

## Age and child-directed apps

- Set `tagForUnderAgeOfConsent: true` on the consent request for a child user.
- UMP does **not** forward that tag to the ads SDK. Set `ageRestrictedTreatment` on the ad request configuration as well, or Google cannot tell that the user is under the age of consent.
- A child-directed app is a policy gate, not a setting. See `policy-gates.md` before writing any ad code.

## iOS: App Tracking Transparency

- Add `NSUserTrackingUsageDescription` to `Info.plist`. Without it the prompt cannot appear.
- Request ATT after the first frame, when the app is active. Calling it at launch, before any UI, is refused by the system.
- Ask only once. `requestTrackingAuthorization` shows the dialog once; later calls return the stored status.
- Without authorization the IDFA is zeroed: ads still serve, but they are not personalized and attribution gets weaker, which shows up as lower revenue rather than as an error. Say that to him before he decides to skip ATT.
- ATT and UMP are separate steps and both are needed. The order is ATT, then UMP, then initialize.

Read the status with `AppTrackingTransparency.trackingAuthorizationStatus` and, only when it is `TrackingStatus.notDetermined`, call `requestTrackingAuthorization()`.

## Each network's own consent call

UMP settles consent for Google's SDK. Every other network has its own flag, and a request that ignores it is a consent defect, not a serving problem.

- **AdMob mediation**: the partner has to be added to the GDPR ad partners list and the US state regulations list in AdMob's Privacy and messaging settings, or consent does not reach it. `mediation.md`.
- **Unity Ads**: `UnityAds.setPrivacyConsent(bool)` from the same consent step, before `initialize`. The adapter file carries the one-line helper that does it.
- **AppLovin MAX**: MAX has its own consent and age flags and its own privacy page. Read that page today, set the flags from the same consent answer, and do not assume UMP's answer reaches MAX.
- **Start.io**: read the package's page for a consent switch in the version you are on. If it documents none, say that in the plan as a gap and do not claim consent is forwarded to it.

The order stays the same on every route: consent, then one initialization, then preload.

## On web

The consent tool described here ships inside the mobile SDK. A web target needs its own consent platform; `web.md` covers what that means and what has to exist before an ad request.

## Testing consent

- `ConsentDebugSettings(debugGeography: DebugGeography.debugGeographyEea, testIdentifiers: ['<hashed device id>'])` forces the EEA path.
- Debug settings work only on a test device. Add the device ID from the log line, not from memory.
- `ConsentInformation.instance.reset()` is for testing only. It must not ship.
