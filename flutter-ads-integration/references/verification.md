# Proving ads actually serve

Read this when: Step 8, or when he says no ads appear.

## On a real device, with test ads

1. Register the device (`platform-setup.md`), run with the sample ad units.
2. A banner, interstitial or rewarded ad that served shows a small "Test Ad" label. No label on a sample unit means the request never reached Google.
3. Read the log for the request. A filled request logs the ad unit ID and the ad source; a failed one logs an error code.
4. `MobileAds.instance.openDebugMenu(adUnitId)` opens the SDK's own inspector on the device, and `MobileAds.instance.openAdInspector(listener)` does the same programmatically. Use it before guessing.
5. `ad.responseInfo` on any loaded ad names the network that filled it. With a mediator, that line is how you prove the partner is in the mix.

## The golden rule, before any code change

If test ads render, the integration is sound: the cause is demand, the region or the configuration, and no code change moves it. If even test ads do not render, the cause is the integration: an ID, the initialization, or the network path. `no-show.md` has every cause with what to check, and `scripts/preflight.py` checks the code side of it in his project.

## What a failed fill looks like

| Code | Meaning | First thing to check |
|---|---|---|
| 0 | internal error | the app ID and the plugin version |
| 1 | invalid request | an ad unit ID copied wrong, or an app ID missing from the manifest |
| 2 | network error | connectivity, or a device with no route to the ad server |
| 3 | no fill | no demand, or an ad unit created minutes ago |

- Code 3 is the common one and it is not a code defect. A new ad unit can take up to 24 hours before it serves.
- Codes 1 and 8 (app ID missing) are configuration defects. Fix them before touching the ad code.
- A mediation error also reports the partner's own error. Keep both numbers in the report.

## Per route

The Test Ad label only exists on Google's sample units. Every other route needs its own evidence:

- **AdMob direct**: the label on a sample unit, then `responseInfo` on a loaded ad, which names the network that filled it.
- **AdMob mediation**: log the adapter statuses at init (they are the proof each partner loaded), then `responseInfo` on a served ad to see which partner filled. A mediated ad carries no Test Ad label.
- **AppLovin MAX**: the listeners report the filling network on every load and show, so the log line is the evidence. Turn MAX's own test mode on first.
- **Unity Ads**: test mode is a dashboard switch, so the log and the placement ID are the evidence; a placement with no demand logs a load failure with its own code.
- **Unity LevelPlay**: `LevelPlay.validateIntegration()` prints the adapter state for every network it mediates, and that log is the proof a partner loaded. A served ad's `adInfo` names the network that filled it. Turn on LevelPlay's test suite first.
- **Start.io**: the package's own test switch in a debug build, and its log lines. There is no response info object to read.

## What counts as evidence

Write into the walkthrough, for each format he picked: the placement, the format, the device, what the screen showed (label, or the network from `responseInfo`), and the error code when it failed.

What proves nothing: the app compiling, a widget that renders as an empty box, or "it worked yesterday". An empty box is the designed result of an ad that did not load.

## The ship checklist

- No sample ad unit ID left in the build. Search the source for the sample publisher prefix before shipping.
- No test device IDs left in `RequestConfiguration`.
- Consent verified once with a forced EEA debug run, then the debug settings removed.
- App open honours the mode he chose, checked by backgrounding and returning.
- Every handle disposes: leave a screen with a banner, come back, and watch the log for a leaked ad warning.
- Frequency caps are his numbers, visible in one file.
