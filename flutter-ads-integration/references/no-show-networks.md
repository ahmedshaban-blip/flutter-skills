# Network and platform causes of an ad that does not show

Read this when: the route is Start.io, AppLovin MAX, Unity Ads or LevelPlay (when the skill offers that route), or Step 8 reaches the manifest, the plist or a network console. The causes that live in the code are in `no-show.md`, with the same ids.

Every row has what the log shows, what the shipped code or the setup does about it, what to check when it still happens, and the source page.

## F. Start.io

| Id | Cause | What the log shows | What the code does | If it still happens | Source |
|---|---|---|---|---|---|
| F1 | An old third-party package | varied, sometimes a black screen | the plan labels it third-party and offers a route with a current SDK | the package page, today | S10, S8 |
| F2 | Return ads or splash ads on by default | ads outside the plan | `platform-setup.md` turns both off with the package's own keys | the manifest's two keys | S10, S8 |
| F3 | Test mode left on in release | no revenue | `setTestAdsEnabled(kDebugMode)` | the release build | S10, S9 |
| F4 | No per-placement IDs, so the tag is wrong | reports do not match the app | one app ID, the format chosen in code | the portal's app ID | S10 |
| F5 | A banner covered by another view | impression dropped | the slot is not inside a stack that covers it | the log line that names the reason | S9 |
| F6 | INTERNET or ACCESS_NETWORK_STATE missing | the SDK could not be initialized | `platform-setup.md` lists both permissions | the merged manifest | S9 |

## G. Platform

| Id | Cause | What the log shows | What the code does | If it still happens | Source |
|---|---|---|---|---|---|
| G1 | `taskAffinity` set, so the ad opens as a second app | the ad shows in another task, or not at all | the manifest rule removes it | the merged manifest | S10 |
| G2 | INTERNET missing | network error | the manifest rule adds it | the merged manifest | S10 |
| G3 | An SKAdNetwork list that is partial or missing | ads serve, attribution is lost | the full list from Google's page, plus each partner's | the plist, against Google's page today | S10, S11 |
| G4 | An old minSdk or targetSdk | a build error, or a crash | the plugin's own page states what it needs | `pubspec.yaml`, then the Gradle files | S10 |
| G5 | The advertising ID permission stripped from the merged manifest | lower fill, weaker measurement | `platform-setup.md` says it is his trade to make | the merged manifest | S10 |
| G6 | No ad inspector run before a guess | nothing | `verification.md` opens the SDK's own inspector first | run it, and read the waterfall | S3 |
| G7 | A component with no `android:exported`, on a target that requires it | the build fails, or the SDK's own activity never starts | `platform-setup.md` sets it on every component with an intent filter | the merged manifest | S16 |

## H. LevelPlay (ironSource mediation)

| Id | Cause | What the log shows | What the code does | If it still happens | Source |
|---|---|---|---|---|---|
| H1 | A wrong or missing app key | init failed | the app key is read from the build, from the Apps page | the key in the console, pasted again | S12, S13 |
| H2 | The app never initializes LevelPlay | no ad events at all | one initialization in the core, before any load | the init callback in the log | S12 |
| H3 | An ad unit that is not switched to live | no fill | the plan records the ad unit state it was built against | the toggle on the ad unit page | S13 |
| H4 | A mediation network activated in one place only | the controller fills, the partner never does | `mediation.md` activates the network and its ad unit on both dashboards | the Mediation Setup page and the network's own dashboard | S13 |
| H5 | A placement name missing from the show call | the ad shows with no placement, or fails | one placement name per ad unit, from the console | the placement names on the ad unit page | S13 |
| H6 | `show` before the ad-available event | show failed, not ready | `isReady` before every show, in the core | the load callback in the log | S12 |
| H7 | No test inventory before the app is live | no ads at all | the plan runs the Integration Helper and the test module before it calls the route done | the helper's own report | S12, S13 |

## Sources

- S8 `https://support.start.io/hc/en-us/articles/4414596841618-Flutter-Integration` (Start.io app ID, return and splash ads on by default)
- S9 `https://support.start.io/hc/en-us/articles/4401980822930-Test-Your-Android-Integration` (test mode, mandatory permissions, dropped impressions)
- S10 his own field notes from a live app: `.ads/troubleshooting.md`, categories A to G
- S11 `https://developers.google.com/admob/ios/privacy/strategies` (the full SKAdNetwork list)
- S16 `https://developer.android.com/about/versions/12/behavior-changes-12` (android:exported on every component with an intent filter)
- S12 `https://docs.unity.com/en-us/grow/levelplay/sdk/android/troubleshoot-no-ads-displaying` (test ads first, app key, initialization, the ad-available event)
- S13 `https://docs.unity.com/en-us/grow/levelplay/sdk/android/frequent-mistakes-checklist` (app key, live ad units, both-dashboard activation, placement names, the integration helper)
