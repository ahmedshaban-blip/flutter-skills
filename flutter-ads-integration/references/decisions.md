# Decisions: one network, or a mediator

Read this when: Step 3a starts, before you ask him which network.

## The question that decides the architecture

Ask one thing before the network list: does he want one network, or the best fill from several?

- **One network.** Integrate that network's SDK directly, behind its adapter. One SDK, one consent flow, one test-device list, one lifecycle to dispose.
- **Several networks.** Use a mediator: AdMob mediation or AppLovin MAX. The app still integrates **one** SDK. The other networks are adapters configured in the mediator's dashboard, not Dart code in the app.

Wiring four SDKs by hand into one app is almost never right. It means four consent flows, four test-device lists, four dispose paths, and a fill decision you cannot make from the client.

## The decision test

Any "yes" below means a mediator:

1. He wants more than one network.
2. Fill rate matters more than one network's own dashboard.
3. He does not want per-network lifecycle and dispose code in the app.
4. He wants one consent flow and one test-device list.
5. He wants to change the network mix without a code change.

Every "no", and a single named network, means a direct adapter.

## What this skill ships, stated plainly

| Network | Direct Flutter SDK today | What ships here |
|---|---|---|
| Google AdMob (`google_mobile_ads`) | yes | full adapter and working code |
| Unity Ads (`unity_ads_plugin`) | banner and video ads only | adapter plan, **no implementation ships** |
| AppLovin MAX (`applovin_max`) | interstitial, rewarded, banner, MREC | adapter plan, **no implementation ships** |
| Meta Audience Network | no usable Flutter SDK | plan only, reach it through a mediator |
| Google AdSense and Ad Manager (web) | no official plugin for an ordinary web app | a web adapter over the page: a page-level script or a platform view |

- Meta is **bidding only** now, and `facebook_audience_network` was last published 4 years ago. Do not build on it.
- `applovin_max` lists no native and no app open format in its own description, and its pub.dev publisher is an unverified uploader. Read its page before promising a format.
- The `google_adsense` package is not the web route: its own page says web games only, H5 Games Ads in beta with an application, and the Ad Unit Widget experimental and invitation-only. `web.md` covers what to do instead.
- A mediator does not remove the need for an adapter. It changes what the adapter talks to: GMA or MAX stays the only SDK in `pubspec.yaml`, and the partners live in the mediator's dashboard.

## The honest-scope rule

- If you are not writing the adapter for a network, say so in one line in the plan and in the walkthrough. Never list a network as supported because it is in a menu.
- Never write adapter code for a network whose plugin you have not read today. A package name and a version from memory is not reading it.
- When he picks a network with no implementation here, the plan offers two routes: a mediator, or a direct adapter he approves as new work with its own plan.

## Mediator notes worth saying once

- In AdMob mediation, the format has to be integrated in the app first, the SDK initialized and finished before ads load, and each partner added in AdMob's Privacy and messaging settings for consent to reach it.
- In AppLovin MAX, MAX is the SDK and the partners are configured in the MAX dashboard. Do not add a second mediator on top.
