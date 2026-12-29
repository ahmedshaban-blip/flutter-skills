# Decisions: one network, or a mediator

Read this when: Step 5a confirms the route Step 2 chose.

## The question that decides the architecture

One network, or the best fill from several?

- **One network.** Integrate that network's SDK directly, behind its adapter. One SDK, one consent flow, one test-device list, one lifecycle to dispose.
- **Several networks.** Put them inside one controller: AdMob mediation, or AppLovin MAX. The app still integrates **one** SDK, and the other networks are adapters configured in the controller's dashboard, not Dart code in the app.
- **Several networks with no controller.** A code-level waterfall: one SDK and one init per network, and the app's own code tries one then the next. `examples/waterfall_adapter.dart`, and `networks.md` has the three shapes with what each one costs.

Wiring four SDKs by hand into one app is almost never right. It means four consent flows, four test-device lists, four dispose paths, four inits at startup, and a fill decision you cannot make from the client.

## The decision test

Any "yes" below means one controller, not a pile of SDKs:

1. He wants more than one network.
2. Fill rate matters more than one network's own dashboard.
3. He does not want per-network lifecycle and dispose code in the app.
4. He wants one consent flow and one test-device list.
5. He wants to change the network mix without a code change.

Every "no", and a single named network, means a direct adapter.

## What this skill ships, stated plainly

| Network | Route in this skill | What ships |
|---|---|---|
| Google AdMob | direct, or as the mediation controller | the AdMob adapter with all five formats, working code |
| Unity Ads | `gma_mediation_unity` inside AdMob, `unity_levelplay_mediation` for native, or `unity_ads_plugin` standalone | the LevelPlay adapter, the Unity adapter, and the mediation entry |
| AppLovin MAX | `gma_mediation_applovin` inside AdMob, or `applovin_max` as its own controller | the MAX adapter with native and app open, and the mediation entry |
| Meta Audience Network | `gma_mediation_meta` only | the mediation entry, with the reason below |
| Start.io | `startapp_sdk` standalone | the Start.io adapter with native, labelled third-party |
| Google AdSense and Ad Manager (web) | a web adapter over the page | a page-level script or a platform view, not an SDK integration |

- **Meta has no usable direct path.** Its own Flutter package last shipped in 2021, so building on it would be building on a dead SDK. Meta is reached through `gma_mediation_meta`, which Google maintains.
- **Start.io is one third-party package, last published two years ago.** It ships here because he may want it, and it is labelled as third-party in the plan, the walkthrough and the report.
- **Unity's native format is in LevelPlay, not in the other two Unity routes.** `unity_ads_plugin` exposes banner, interstitial and rewarded, and AdMob's adapter for Unity Ads marks the same three. LevelPlay, Unity's own mediator, has an official Flutter plugin with native, and `examples/levelplay_adapter.dart` is that adapter. Saying "Unity has no native" is wrong; saying "our adapter has no native" was true before that file existed.
- **`applovin_max` shows an unverified uploader on pub.dev**, and it does carry native and app open: `MaxNativeAdView`, `loadAppOpenAd` and `showAppOpenAd`. The adapter here implements both. Read its page before promising a format, and do not read a thin pub.dev description as the package's API.
- **`startapp_sdk` carries native too**, through `loadNativeAd` and the `StartAppNative` widget, so the Start.io adapter implements it. Its app open equivalent is a splash ad, which this skill never turns on.
- **The `google_adsense` package is not the web route**: its own page says web games only, H5 Games Ads in beta with an application, and the Ad Unit Widget experimental and invitation-only. `web.md` covers what to do instead.
- **A mediator does not remove the need for an adapter.** It changes what the adapter talks to: the controller's SDK stays the only one in `pubspec.yaml`, and the partners live in its dashboard.

## The honest-scope rule

- Say what ships, per network, in one line each in the plan and in the walkthrough. Never list a network as supported because it is in a menu.
- Never write adapter code for a network whose plugin you have not read today. A package name and a version from memory is not reading it.
- A package whose page shows it is stale, unmaintained, or from an unverified publisher is reported with that fact, and the alternative is named next to it.
- When he picks a network with no route here, the plan offers two: a mediator that carries it, or a new adapter he approves as new work with its own plan.

## Controller notes worth saying once

- In AdMob mediation, the format has to be integrated in the app first, the SDK initialized and finished before ads load, and each partner added in AdMob's Privacy and messaging settings for consent to reach it. `mediation.md`.
- In MAX, MAX is the SDK and the partners are configured in the MAX dashboard. Do not add a second mediator on top.
- Two controllers in one app is the shape to refuse: two SDKs, two inits, two consent hand-offs, and a second dashboard nobody reads.
