# Per-format rules

Read this when: Step 7 writes the adapter or a screen, and always before wiring a trigger.

Interstitial, rewarded and app open are mobile formats. On web the realistic units are banner and native-style, served through the page; `web.md` covers that path.

## What each network has

`networks.md` holds the full matrix, per network and per route, with the page each cell came from. Read it there and do not repeat it here. Two rules come out of it:

- The adapter declares the formats its own package exposes, and nothing else. A format the network has but the package does not is absent from `supportedFormats`, and the plan says which of the two it is: the network, or the package in front of it.
- A format the network genuinely does not have is never faked with another one. App open is the live case: AdMob and AppLovin serve it, Unity Ads, Start.io and Meta do not.

A banner that loads by mounting its widget (Unity, MAX, Start.io) reports ready once the core has asked for it, and the widget reports the real outcome in the log. That is the one exception to "ready means loaded", and the walkthrough says so.

## One method per format

| Format | Load | Show | Ready |
|---|---|---|---|
| Banner | `loadBanner(placement)` | rendered by `AdWidget`, no show call | `isBannerReady(placement)` |
| Interstitial | `loadInterstitial(placement)` | `showInterstitial(placement)` | `isInterstitialReady(placement)` |
| Rewarded | `loadRewarded(placement)` | `showRewarded(placement, onReward:)` | `isRewardedReady(placement)` |
| Native | `loadNative(placement)` | rendered by `AdWidget`, no show call | `isNativeReady(placement)` |
| App open | `loadAppOpen()` | `showAppOpen()` | `isAppOpenReady()` |

- A rewarded trigger calls `showRewarded` and nothing else. Never route a rewarded trigger through an interstitial method: the ad does not show and the reward callback never fires.
- The reward callback is passed only to `showRewarded`. If a screen has a reward handler, the call site names the format.
- The walkthrough lists the exact call for each format he picked, copied from the code that was written.

## Load failure, retry, backoff

- A load failure is normal, not an error state. Log the code, keep the screen usable, and retry.
- Backoff: 1 second, then 2, then 4, and stop after 3 attempts for that placement in that app session. A new session starts fresh.
- Do not retry while offline. Wait for connectivity, then load once.
- Never show a spinner or block a screen while an ad loads. An ad that is not ready is simply not shown, and the user's action continues.

## The inline box

- An inline ad box never collapses to zero while the ad is ready, and nothing clips it: a zero-height or clipped box draws a loaded ad nowhere, and the log still says loaded. `ad_slot.dart` gives the box a floor, and the screen passes its own height when the design has one.
- A slot inside a stack that covers it, or inside a scrolling list that recycles it, drops the impression. Keep one slot at a stable place on the page.
- The slot listens to the core, so an ad that loads after the first frame appears without the screen rebuilding itself.

## Disposal

- Banner and native: created in `initState`, disposed in `State.dispose`, and disposed again when the widget is rebuilt with a different placement.
- Interstitial, rewarded, app open: dispose in the dismiss callback and in the failed-to-show callback, then start a fresh load. Never hold a shown ad.
- The adapter exposes `disposeAll()` and the app calls it when the session ends, so a hot restart in development does not leak.

## Showing rules

- Never show a full-screen ad while a screen is loading data, or while a dialog, sheet or keyboard is open.
- Never show a full-screen ad on the first action of a session.
- Interstitial and rewarded are shown from a user action he chose in the interview, not from a timer and not from a `build`.
- Offline: skip the show, run the action, and load again when the connection returns.

## Frequency caps

- The numbers are **his choice**, asked in the interview. This skill states no default and no recommendation: a cap that fits one app damages another.
- One constant per placement, in one file, so he can change it without reading the ad code.
- Count per placement, not per format. A banner has no cap.

## App open

- The interview asks which behaviour he wants: **cold start only**, or **also on resume**.
- The default, when he does not care, is **cold start only**. It is the quieter behaviour and it cannot interrupt a return from a phone call.
- Honour the answer in one place. A resume listener that always shows is a defect, not a simplification.
- Google's own guide notes an app open reference times out after four hours, so check age before showing and reload when stale.
- Use `AppStateEventNotifier.appStateStream` for foreground events rather than `WidgetsBindingObserver`: the latter also fires when an interstitial takes the screen, which is indistinguishable from a resume.

## Native

- Native is a platform view in a fixed-height box. Give the widget an explicit height and let the ad fill it.
- Do not put a native ad inside a scrollable that recycles it every frame. One ad per list, at a stable index.
