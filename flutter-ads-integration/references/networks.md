# The four routes, and what each one really is

Read this when: Step 2, before the intensity level.

## The question

Ask which network he wants, and offer the four routes. Do not ask whether AdMob is available: a publisher with no account cannot answer that, and `prerequisites.md` is what creates the account, the app and the IDs. Account state enters only when he raises it.

| Route | The SDK in the app | Networks it can serve | Code that ships |
|---|---|---|---|
| AdMob with mediation | `google_mobile_ads` | AdMob, Unity Ads, AppLovin, Meta, and more through AdMob's ad sources | the AdMob adapter, plus the official adapter package per partner |
| AppLovin MAX | `applovin_max` | MAX's own network plus every network MAX has an adapter for | the MAX adapter, plus MAX's native adapters |
| Unity Ads standalone | `unity_ads_plugin` | Unity Ads only | the Unity adapter |
| Start.io standalone | `startapp_sdk` | Start.io only | the Start.io adapter |

## What each route is, in one paragraph

- **AdMob with mediation** is the shortest path to several networks: one SDK, one consent flow, one test-device list, and the partners configured as ad sources in the AdMob console. It needs a healthy AdMob account, and it is the default only for that reason.
- **AppLovin MAX** is a mediator in its own right. It aggregates other networks through MAX's own adapters, configured in the MAX dashboard, and it needs no AdMob account at all. When AdMob is unusable, this is the route that still gives several networks. Its own network is one of the sources it sells.
- **Unity Ads standalone** is one network with one SDK: banner, interstitial and rewarded video. It is not a mediator, so the fill comes from Unity's demand alone.
- **Start.io standalone** is one network through `startapp_sdk`, published by start.io, last published two years ago. It is a third-party package and is labelled that way in the plan, the walkthrough and the report. It has no per-placement IDs: the app ID is the integration, and the format is chosen in code.

## One network, or several: the three shapes

Ask for one or several. The answer space is exactly three, and the plan names the one it builds before any code is written:

| Shape | In the app | Init | What it costs |
|---|---|---|---|
| One network | one SDK, one adapter file | one init | the lightest build |
| One controller, several networks inside it | `google_mobile_ads` plus one official adapter per partner, or `applovin_max` plus MAX's adapters | one init, the partners init inside it | the controller's SDK plus each partner's adapter |
| Several direct SDKs, a code-level waterfall | one SDK per network, one adapter file each, behind `waterfall_adapter.dart` | one init per SDK, in order | every SDK in full, the heaviest shape |

- **Recommend one controller when there is more than one network.** It is one initialization, one consent flow, one test-device list, one place where the order and the eCPM live, and one console to read. Ordering and price are decided by the mediator, on its own side, not in the app.
- **A code-level waterfall is the shape with no mediator.** It exists for combinations that no single controller can hold, such as Unity Ads and Start.io together: neither is a mediator, so neither can aggregate the other, and the app's own code arbitrates. `examples/waterfall_adapter.dart` is that shape: the networks are tried in the order he chose, the first that has an ad wins, and a network that fails or has no fill hands over to the next. Init, disposal, failure and the fallback order are all his, per network, and the build carries both SDKs.
- **Say what a waterfall is not.** It is sequential fallback, not an auction: the second network is only asked when the first has nothing, so it never competes on price for the same request. Real arbitration between networks needs a mediator, and the same two networks become ad sources inside AdMob mediation or MAX instead of direct calls.
- **Warn against two mediators.** AdMob mediation and MAX in the same app means two SDKs, two inits, two preload paths, two consent hand-offs and two dashboards, and the second controller's SDK is dead weight in the build. If he asks for it, say what it costs and let him decide; do not build it quietly.
- **Cost is measured, not estimated.** Each SDK adds app size and startup time. Measure the build before and after with `flutter build apk --analyze-size`, and read the init time from the log, rather than repeating a number from a blog post.
- Fill and revenue are the other half of the same decision, and the skill does not promise either: the networks decide.

## Formats per route

Read each package's page today before promising a format; this table is what the pages said when the skill was written.

| Route | Banner | Interstitial | Rewarded | Native | App open |
|---|---|---|---|---|---|
| AdMob with mediation | yes | yes | yes | yes | yes |
| AppLovin MAX | yes | yes | yes | no (MREC instead) | no |
| Unity Ads standalone | yes | yes | yes | no | no |
| Start.io standalone | yes | yes | yes | listed, not implemented in the adapter here | no |

A format the route does not have is absent from the adapter's `supportedFormats`, and the core refuses it with a clear message. Never fake a format with another one.

## When his AdMob account is the problem

He says it, not a question you ask. Three cases, three answers:

- **Suspended or rejected.** Stop the ad work. Say plainly that this is an account problem and not a code problem, and that no adapter change can serve ads through an account that cannot serve. Then read Google's current pages at run time, on the day: the AdMob policy centre, the help page about suspended accounts and reinstatement, and the appeals process. Tell him what those pages say and where they are. **Never give appeal or policy advice from memory**, and never quote a remembered policy: these rules change and a wrong answer costs him an account.
- **Unusable for another reason** (no payment profile, a country restriction, an app rejected from the programme). Name the specific blocker, point at the page that states it, and offer the standalone routes.
- **Healthy.** AdMob with mediation stays the primary route.

Never write code that routes around a disabled account: no second publisher ID to hide an app, no proxy, no borrowed account. That is a policy breach, and it ends the account rather than saving it.

## A package that is stale or unmaintained

Before a route is offered, read the package's own page and say what it shows. A package that has not been published in years, has an unverified publisher, or whose own page marks it beta or invitation-only is reported in the plan and in the walkthrough with that fact attached, and the user decides. It is never quietly recommended because it is the only package for that network, and the alternative (a mediator, or a different network) is named next to it. Start.io is the live example: one third-party package, last published two years ago, offered with that sentence attached.

## Extending this skill with another network

The shape is fixed, and adding a network does not change it:

1. One adapter file in `examples/`, implementing the same three members as every other adapter, declaring only the formats that network really has.
2. One entry in `prerequisites.md`: the account, the app registration, the IDs, the test mode, and the page each value comes from.
3. One line in the route table above, and one in the format table.

No change to the core, no change to a screen, no new parameter threaded through the app. If an adapter cannot be written that way, the network is not supported yet and the plan says so.

## What no route changes

- The skill guarantees code that works, not fill. Whether an ad is served depends on the network's demand, the account's standing, and the ad unit's age. Say this in the plan and in the walkthrough.
- A new ad unit can take up to a day before it serves, on every route.
- Each route needs its own account, its own app registration and its own IDs, walked through in `prerequisites.md`.
- Consent is required before any request on every route. `consent.md` says what each SDK needs.
