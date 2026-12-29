# Every cause of an ad that does not show

Read this when: Step 7 writes the core or an adapter, Step 8 verifies, audit mode runs, or he says no ads appear.

## The two questions, in this order

1. Did a request leave the app and reach the network? That is the integration, and every cause of a missing request is prevented in the shipped code, not advised against.
2. Did the network fill the request? That is demand, the account and the ad unit, and no code change moves it.

**The golden rule: if test ads render, the integration is sound and the cause is demand, the region or the configuration. If even test ads do not render, the cause is the integration: an ID, the initialization, or the network path.** His notes state it, and Google's troubleshooting guide draws the same line: test ads first, then the account and the demand. Use it before changing any code.

Every row below has four parts: what the log shows, what the shipped code does about it (the file in `examples/`), what to check when it still happens, and the source. His own field notes on a live app are S10; every cause added from a network's documentation carries its page.

## A. Code and timing

| Id | Cause | What the log shows | What the code does | If it still happens | Source |
|---|---|---|---|---|---|
| A1 | A request made before consent or initialization | no line at all for that format | `ad_gate.dart`: the request is held and replayed when the gate opens | check the gate line: it names the reason | S10 |
| A1b | A held request that is never replayed | the gate opens and still nothing loads | `open()` replays every held request in the order it arrived | the queue was cleared by `disposeAll` before it opened | S10 |
| A2 | The screen never rebuilds when the ad lands | loaded, nothing on screen | `ad_slot.dart` listens to `AdCore.revision` and rebuilds | a screen that builds its own ad widget is the defect | S10 |
| A3 | `show` called before the load finished | show failed, not ready | `show` refuses when `isReady` is false and loads instead | find the call site that skips `isReady` | S10, S2 |
| A4 | A format with no method of its own, so a screen calls another one | no line for that format | one method per format in `ad_calls.dart` | a screen that reaches for `show` directly | S10 |
| A4b | A rewarded routed through the interstitial method | no line, and the reward never arrives | the rewarded method is separate, and only it carries the reward callback | the call site, by name | S10 |
| A5 | A single-use ad shown twice with no reload | the second show fails | `show` starts a fresh load for every full-screen format | a screen that shows twice from a cached handle | S10, S2 |
| A6 | A handle disposed by a rebuild | the ad appears, then goes | `disposeAll` cancels retries and disposes handles; screens dispose in `State.dispose` | a `dispose` inside `build` | S10 |
| A7 | The box is zero high or clipped | loaded, nothing visible | `ad_slot.dart` gives the box a floor and clips nothing | a parent `SizedBox` or `ClipRect` around the slot | S10, S2 |
| A8 | A banner reports ready before it filled | loaded, nothing shown | the walkthrough marks ready-means-requested for the widget-mounting networks | read the widget's own log line, then the ad inspector | S10, S3 |
| A9 | An ad held so long it expired | show failed, expired | app open is reloaded when it is older than its own lifetime | a handle kept across a long session | S2 |
| A10 | Two shows in flight at once | show failed, already showing | one show per handle, a second returns false | a trigger fired twice from one tap | S2 |
| A11 | An app open shown before the first frame, or on every resume | it covers the splash, or shows twice | `appOpenMode` decides in the core, and the listener starts after the first frame | the call site that starts the listener | S10, S14 |
| A12 | A call site reaching the core through something the app never registered: a provider, a locator, a singleton of its own | an exception before the navigation, and no ad | the call site uses the way the app already reaches its objects, and `app_surface.py` fails a pattern the app does not use | grep the app for that pattern: if it exists only in the ad code, it is new | S10 |
| A13 | An ad that is not ready or fails changes the app's behaviour | the action never completes, or a screen does not open | `show` returns false and the caller runs its action; nothing waits on an ad | the flow test, with ads off and with an ad failing | S10 |
| A14 | A change outside the ad surface: a flow, navigation, state, routing or business logic | behaviour differs once the ads are removed | `app_surface.py` fails every changed file outside the ad surface, instead of noting it | the diff, before the merge | S10 |
| A16 | No proof that the flow is unchanged | nothing | the plan requires a test of the flow with ads off and with an ad failing | the test, or its absence | S10 |

## B. IDs and setup

| Id | Cause | What the log shows | What the code does | If it still happens | Source |
|---|---|---|---|---|---|
| B1 | A wrong app ID, or a unit ID used as an app ID | init failed, or a crash at launch | the app ID is the one with `~`, checked in `platform-setup.md` | the manifest and the plist, character by character | S10, S5 |
| B1b | A placeholder or an empty ID | invalid request | `_unitId` throws a named error instead of sending a placeholder | search the source for the sample publisher prefix | S10, S4 |
| B2 | A unit for the wrong format, or the wrong placement | invalid request, or unit does not match format | one unit per format per placement, named in the plan | the console: each unit's format | S10, S2 |
| B3 | A placement that is not enabled, or set up as bidding | no fill | the plan records the setup mode it used | the network console, not the code | S10, S6 |
| B4 | An Android unit on an iOS device, or the reverse | request inconsistent with device platform | one map key per format and placement, per platform | the unit's platform in the console | S10, S2 |
| B5 | A missing app ID key in the manifest or the plist | crash, or silence | `platform-setup.md` gives the exact key per network | the merged manifest, not the source one | S10, S8 |
| B6 | Test mode on in release, or off in debug | no revenue, or no fill | every adapter ties its test switch to `kDebugMode` | the release build, on a real device | S10, S9 |
| B6b | Test mode forced on in the code | test ads in production, and no revenue | the switch follows `kDebugMode`, and no call forces it on | a line that passes a literal true | S10, S9 |
| B7 | An account or app still in review | account not approved, app not approved | `prerequisites.md` says when approval happens and what it blocks | the console's status, then wait | S10, S1 |
| B8 | An app not listed on the store yet (iOS) | no fill, and no error | the plan states that iOS serves after the store listing | the store listing's state | S1 |
| B9 | No ad meets the eCPM floor set on the unit | no fill | the plan leaves the floor at the network's default unless he set one | the unit's floor in the console | S2 |
| B10 | A frequency cap reached on the unit | frequency cap reached | the cap is his number, in one file, and the console cap is read too | the unit's cap, and the app's own counter | S2 |
| B11 | A Unity Game ID that is wrong or from another platform | init failed, invalid Game ID | the Game ID is one per platform, from the dashboard | the dashboard's Game ID, not the store ID | S6 |
| B12 | A Start.io app ID missing or empty | invalid app id passed to init | the app ID is the whole integration, in both platform files | both files, and the portal's value | S9, S8 |
| B13 | An AppLovin SDK key with a trailing space, or the wrong key | SDK key is invalid | the key is read from the build, never typed into a screen | the dashboard's key, pasted again | S7 |
| B14 | Test device IDs left in a release build | test ads in production, or an invalid-traffic flag | test devices are registered in debug only, from the log line | the release build's request configuration | S10, S4 |
| B15 | A dependency the app did not already have | a build error, or a second provider in the tree | `app_surface.py` fails a new pubspec dependency that is not an ad package | the pubspec diff | S10 |

## C. Fill and demand

| Id | Cause | What the log shows | What the code does | If it still happens | Source |
|---|---|---|---|---|---|
| C1 | No demand for the format in his region | no fill | nothing: the code is sound, and the walkthrough says so | test ads first, then the network's own fill reports | S10, S1 |
| C2 | A new ad unit or a new account | no fill | the plan states the wait before serving | the unit's age, and the account's approval | S10, S1 |
| C3 | No app-ads.txt, so buyers cannot verify the seller | low fill, no error | `platform-setup.md` and `prerequisites.md` put it in the plan | the file at the developer website root | S10 |
| C4 | A new app on the network | low fill | nothing to change: fill grows with real impressions | the network's own dashboard, over weeks | S10 |
| C5 | Little traffic | low fill | nothing to change | the request count in the console | S10 |
| C6 | Season | low fill | nothing to change | the month, and the network's own reports | S10 |

## D. Device and environment

| Id | Cause | What the log shows | What the code does | If it still happens | Source |
|---|---|---|---|---|---|
| D1 | An ad blocker or a private DNS filter | network error | the pre-flight asks for a second device | a second device with no filter | S10 |
| D2 | A VPN | no fill, or a region with no demand | the pre-flight asks for it to be off | the device's VPN state | S10 |
| D3 | An emulator | odd or missing logs | the walkthrough asks for a real device | a real device | S10 |
| D4 | A wrong device clock | TLS failures, network error | the pre-flight asks for the clock | the device's date and time | S10 |
| D5 | No real connection | network error | the core retries with backoff and stops while offline | open a page in the device's browser | S10 |
| D6 | An OS older than the SDK supports | no ads in any mode | `platform-setup.md` states the minimum the plugin asks for | the device's OS version | S7 |

## E. Consent and compliance

| Id | Cause | What the log shows | What the code does | If it still happens | Source |
|---|---|---|---|---|---|
| E1 | Consent not resolved, so no request is allowed | the gate names consent | `allowAds` is the only switch, and the gate says why | the consent step's own log line | S10 |
| E2 | Child-directed or age settings that block formats | no fill, or fewer formats | the policy gates run before the plan | the console's content settings | S10 |
| E3 | A policy violation on the app | no fill, or a disabled account | `policy-gates.md` runs before any ad code | the policy centre | S10 |
| E4 | iOS ATT missing | not personalized, lower revenue | ATT runs after the first frame, with its plist key | the plist key, then the prompt | S10, S5 |
| E5 | A store data-safety answer that does not match the SDKs | a policy problem, not a serving one | the walkthrough lists what to answer | the store listing | S10 |
| E6 | A partner network missing from the consent lists | the controller fills, the partner never does | `mediation.md` adds each partner to both lists | the privacy and messaging settings | S10 |
| E7 | No privacy options entry point, so consent cannot be withdrawn | a consent problem in the EEA, not a serving one | `consent.md` shows the control when UMP says it is required | the settings screen | S10, S15 |

## The quick diagnosis

| What he sees | Most likely | Start at |
|---|---|---|
| No log line at all | the request never left the app | A1, A2 |
| Init failed | the app ID, the network, the account | B1, B11, B13 |
| No fill | demand in his region or for that format | C1, C2 |
| Test ads show, live ones do not | the integration is sound: demand | C1 to C6 |
| Loaded, but nothing visible | the box, the rebuild | A2, A7 |
| Shows once, then never | no reload after the close | A5 |
| The reward never arrives | the wrong method, or a skipped reward | A4 |
| Works in debug, not in release | test mode, or the IDs in the release build | B6, B1b |

## The pre-flight, before anyone says it is done

Run `python3 scripts/preflight.py --root <project>` in integration mode before the walkthrough, and in audit mode before the report. It reads the user's code, not this skill:

- A `MISSING` line is the integration not being done, whatever the plan says. Fix it, or say plainly that it is not done.
- A `MANUAL` line is a check no scan can make: the device, the network's demand, the unit's age. Each one gets an answer in the walkthrough or the report.
- An `NA` line is a check that does not apply to this project, such as an iOS file in an Android-only app. Say why it does not apply.

It also runs `scripts/app_surface.py`, which prints the app-side checks: the call sites use the access pattern the app already uses (A12), the app's own action completes when an ad is skipped or fails (A13), the diff stays inside the ad surface (A14), a test proves the flow with ads off (A16), and no dependency the app did not have is added (B15). Pass `--base <the commit before the ad work>` so the diff has something to compare against.

In audit mode the script's output is a finding list, never an edit: the audit reports, then asks whether to fix.

## Sources

- S1 `https://support.google.com/admob/answer/9469204` (account approval, new units, iOS needs a store listing)
- S2 `https://support.google.com/admob/answer/9905175` (format mismatch, size requirements, eCPM floor, frequency cap, publisher data not found)
- S3 `https://support.google.com/admob/answer/10159602` (ad inspector, the waterfall per request)
- S4 `https://developers.google.com/admob/flutter/test-ads` (sample units, test devices, mediated ads carry no label)
- S5 `https://developers.google.com/admob/ios/quick-start` (the plist keys and the SKAdNetwork identifiers)
- S6 `https://docs.unity.com/en-us/grow/ads/references/faq` (wrong Game ID, campaigns exhausted in a region)
- S7 `https://support-preview.axon.ai/en/max/faq/why-am-i-not-seeing-any-ads` (AppLovin: SDK key, frequency cap, low demand, old OS)
- S10 his own field notes from a live app: `.ads/troubleshooting.md`, categories A to G
- S14 `https://developers.google.com/admob/flutter/app-open` (app open times out after four hours, and its own test units)
- S15 `https://developers.google.com/admob/android/privacy` (UMP: consent on every launch, and the privacy options entry point)
