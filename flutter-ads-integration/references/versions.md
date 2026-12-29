# Versions: read them today, never from memory

Read this when: Step 1 or Step 4 touches `pubspec.yaml`, or a plan quotes a version.

Checked on 2026-12-29 against pub.dev:

| Package | Current stable | What its own page says it covers |
|---|---|---|
| `google_mobile_ads` | 9.3.0 | AdMob and Ad Manager, banner, interstitial, rewarded, native, app open |
| `unity_ads_plugin` | 0.7.0 | Unity banner and video ads |
| `applovin_max` | 4.6.4 | interstitial, rewarded, banner, MREC |
| `facebook_audience_network` | 1.0.1, last published 4 years ago | Meta formats, unmaintained |
| `app_tracking_transparency` | 2.0.7 | iOS ATT prompt |

A row here is a date, not a promise. The table tells you what was true when this file was written; it does not tell you what is true when you read it.

## The check step, before you write any code

1. Open the package page on pub.dev and read the version at the top.
2. Open its changelog and read every entry for the current major. Ad SDKs break their API across majors, and a snippet from an older major compiles only sometimes.
3. Open the API reference for the class you are about to call and read the signature. Not the README, the reference.
4. Write the version and the date you checked it into the plan, and into the walkthrough.
5. Never write "latest" without a number, and never quote a version you did not read today.

## Signatures that changed and are easy to get wrong

Verified on `google_mobile_ads` 9.3.0, and worth re-reading on the next major:

- `ConsentInformation.instance.requestConsentInfoUpdate(params, onSuccess, onError)` returns `void`. It is not awaitable.
- `canRequestAds()` returns `Future<bool>`, and is false until the update above has run.
- `ConsentForm.loadAndShowConsentFormIfRequired(listener)` takes a listener and returns `Future<void>`.
- `RequestConfiguration` deprecates `tagForChildDirectedTreatment` in favour of `ageRestrictedTreatment`.
- App open uses `AppStateEventNotifier.appStateStream`, not `WidgetsBindingObserver`.
- `AdSize.getCurrentOrientationAnchoredAdaptiveBannerAdSize(width)` returns a nullable `Future`.

## A package that fails the check

Say so and stop. Do not pin an old major to keep a remembered snippet working, and do not build on a package that has not been published in years when a mediated route exists.
