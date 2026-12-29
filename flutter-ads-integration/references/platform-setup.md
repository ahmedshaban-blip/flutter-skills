# Platform setup and test devices

Read this when: Step 7 touches `pubspec.yaml`, the manifest, `Info.plist`, or a test device.

## Before any of it

- The Google Mobile Ads Flutter plugin supports **Android and iOS only**. It does not support web or desktop, so it is never the answer for a web build.
- Its own quick start states the Flutter version it needs. Read that page today and check `environment:` in `pubspec.yaml` against it. Do not carry a number from memory.
- A **web** target follows a different path entirely: `web.md`. Nothing in this file applies to it.
- Ask which platforms he ships. A web build in the same repo gets no ad code.

## Android

`android/app/src/main/AndroidManifest.xml`, inside `<application>`:

```xml
<meta-data
    android:name="com.google.android.gms.ads.APPLICATION_ID"
    android:value="ca-app-pub-xxxxxxxxxxxxxxxx~yyyyyyyyyy"/>
```

- The value is the **app ID**, the one with `~`, not an ad unit ID with `/`. A wrong value crashes at launch.
- Add `<uses-permission android:name="android.permission.INTERNET"/>` if it is missing.
- The ads SDK declares the advertising ID permission itself. Check the merged manifest: if it was stripped to tighten privacy, ad serving and measurement on newer Android versions are affected, and that trade has to be his decision.
- Do not add `DELAY_APP_MEASUREMENT_INIT` to fix a consent bug. Consent is a code path, not a manifest flag.
- Remove `android:taskAffinity=""` from the activity that shows ads. With it, the ad opens as a second entry in the device's task list and the impression is lost when the user closes it.
- A network that asks for `ACCESS_NETWORK_STATE` (Start.io does, and its own page calls it mandatory) gets it, or the SDK refuses to initialize and says so in its log.

## iOS

`ios/Runner/Info.plist`, inside the root `<dict>`:

```xml
<key>GADApplicationIdentifier</key>
<string>ca-app-pub-xxxxxxxxxxxxxxxx~yyyyyyyyyy</string>
<key>NSUserTrackingUsageDescription</key>
<string>Your reason, in the app's voice, for tracking.</string>
```

## SKAdNetwork: the whole list, or none

- `SKAdNetworkItems` is a list, and a partial list loses attribution silently. Do not paste the five identifiers you remember.
- Copy the **full** array from Google's own page, `https://developers.google.com/admob/ios/privacy/strategies`, on the day you integrate. Google states that page carries the latest updates.
- Then add each mediation partner's own identifiers from that partner's documentation. A mediator with a missing partner identifier loses that partner's installs.
- If he uses no iOS attribution at all, say that out loud in the walkthrough rather than shipping a stub list.

## app-ads.txt

- Not mandatory, and strongly recommended: it is how buyers verify that the app's inventory is sold by him.
- The file goes at the **root** of the developer website listed on the store listing, one line per authorized seller, with his publisher ID.
- If he has no site, Firebase Hosting on that domain is a documented route.
- After publishing, the AdMob console has to crawl and verify it. Tell him it is not instant.

## Test devices

- Two ways to get test ads: Google's sample ad units, or his own ad units on a registered test device.
- Android emulators and iOS simulators are test devices already.
- A physical device ID comes from the log line after one ad request with a sample unit. Copy it from the log, never from memory.
- Then `MobileAds.instance.updateRequestConfiguration(RequestConfiguration(testDeviceIds: [...]))`.
- Registered devices usually serve test ads within 15 minutes, and can take up to 24 hours.
- Sample units show a "Test Ad" label. **Mediated ads do not**, so each partner needs its own test mode or you risk an invalid-traffic flag.

## Per network, beyond the code

Read that network's own setup page today; this is the shape of what to expect, not a substitute.

- **AdMob**: the app ID in the manifest and the plist, the full SKAdNetwork list from Google's page, and `app-ads.txt`.
- **AppLovin MAX**: the SDK key is passed in code, so there is no manifest key for it. It needs its own SKAdNetwork identifiers, its own test mode, and, for every network MAX aggregates, that network's adapter dependency and any key it wants. Never add the AppLovin SDK dependency yourself: the plugin pins the version it is certified against, and adding it breaks the build.
- **Unity Ads**: the Game ID is passed in code. It needs Unity's SKAdNetwork identifiers and its dashboard test mode, and on Android the plugin notes that the ad shows up as a separate entry in Recent Apps.
- **Unity LevelPlay**: the app key is passed in code. Its own page states the Kotlin and Xcode requirements, the Play services dependencies on Android, the App Transport Security setting on iOS, and the SKAdNetwork identifier to add. Read that page before the first build: a mismatch there is a failed build, not a failed ad. Every network it mediates adds its own adapter dependency and its own identifiers.
- **Start.io**: `com.startapp.sdk.APPLICATION_ID` in the manifest and in the plist. Return ads and splash ads are on by default and both are turned off here, with the exact keys the package's own page shows.

## pubspec

- Add only the SDK the route needs: `google_mobile_ads` for AdMob, plus the `gma_mediation_*` adapters on the mediation route; `applovin_max` for MAX; `unity_levelplay_mediation` for LevelPlay; `unity_ads_plugin` for Unity Ads standalone; `startapp_sdk` for Start.io.
- One controller: never two mediator SDKs in one app.
- `app_tracking_transparency` only when iOS ATT is in scope.
- Do not add a package whose last publish is years old without saying so. See `versions.md`.
