# The core interface and the adapter contract

Read this when: Step 6 plans files, or a new network is added.

## Why a core

Screens must never import a network SDK. When they do, a network change becomes a screen change, and every screen carries that network's types, loaders and dispose rules.

One small interface, one adapter per network, and screens talk to the core only.

## The five types

```dart
enum AdFormat { banner, interstitial, rewarded, native, appOpen }

abstract class AdHandle {
  AdFormat get format;
  bool get isReady;
  Future<void> load();
  Future<bool> show({void Function(int amount, String type)? onReward});
  void dispose();
}

abstract class AdNetworkAdapter {
  String get id;
  Set<AdFormat> get supportedFormats;
  Future<void> initialize();
  AdHandle create(AdFormat format, {required String placement});
}
```

- `show` returns whether it actually showed. The caller decides what to do with a `false`, and never assumes the action was interrupted.
- `onReward` exists on the interface because the core cannot know which format rewards. Only a rewarded handle calls it; every other format ignores it.
- `isReady` is false before the first load, false while showing, and false again after a show until a reload starts.

## Adapter contract

1. One adapter file per network, `lib/ads/adapters/<network>_adapter.dart`, holding the routing, plus one file per format beside it (`applovin_native.dart`, `mobile_fullscreen.dart`). Nothing else in the app imports the SDK, and every one of those files stays under the house line limit.
2. `supportedFormats` is declared, not implied. A format the SDK does not have is absent from the set, and the core refuses it with a clear message instead of a silent no-op.
3. One show method per format, named for the format. No shared "show anything" method.
4. Every handle disposes in one place: the owner's `dispose`, or the dismiss callback for full-screen formats.
5. The adapter never initializes the SDK. The core does, once, after consent. See `consent.md`.
6. Test IDs live in the adapter, chosen by `kDebugMode`, and nowhere else.

## The adapters that ship

`examples/` carries one adapter file per route, with the per-format files beside it: `mobile_ads.dart` (with `mobile_banner.dart`, `mobile_native.dart`, `mobile_fullscreen.dart`) for AdMob, `applovin_adapter.dart` (with `applovin_banner.dart`, `applovin_native.dart`, `applovin_fullscreen.dart`) for MAX, `unity_ads_adapter.dart` for Unity through `unity_ads_plugin`, `levelplay_adapter.dart` (with `levelplay_banner.dart`, `levelplay_native.dart`, `levelplay_fullscreen.dart`) for LevelPlay, `startio_adapter.dart` (with `startio_banner.dart`, `startio_native.dart`, `startio_fullscreen.dart`) for Start.io, and `web_ads.dart` for the web path. Every one implements the same types above and declares only the formats its own package exposes. `waterfall_adapter.dart` is itself an adapter over several of them, for the shape with no mediator.

Banner and native are the two inline formats: `slot()` returns their widget, and `loadBanner` or `loadNative` is the only call a screen makes for them. Interstitial, rewarded and app open are not widgets, so their handles mix in `NonWidgetAd` and the core's `show` methods drive them.

A banner that loads by mounting its widget (Unity, MAX, Start.io) reports ready once the core has asked for it, and the widget reports the real outcome in the log. `formats.md` says so, and the walkthrough repeats it.

## Reaching the ad object the app's way

Ads are additive. The integration adds a connection point and changes nothing about how the app runs: no new provider, no new service locator, no inherited widget the app did not already have, and no change to navigation, state or startup order.

- **Find how the app already reaches its services, and use that.** If a screen calls a singleton (`AdCore.instance`), the ad code calls the same singleton. If the app already injects its services through a provider or a locator, the ad object is registered there and reached the way its other services are.
- **Never convert one into the other.** A screen that called `AdCore.instance` and starts calling `context.read<AdCore>()` throws when nothing above it provides that type, and the throw lands before whatever the screen was doing. The case that produced this rule: a `Navigator.push` never ran, so the page and its ad broke together.
- **One connection point.** One place registers the adapter, one place initializes, and screens call the core. Anything else the integration touches is a defect.
- **The ad can never break the screen.** A missing ad, a failed load or a refused consent leaves the screen working and the user's action running.
- **Nothing outside the surface moves.** A flow, a state class, a route or a name outside `lib/ads/` that looks wrong goes in the walkthrough as a note, not in the diff. `scripts/app_surface.py` fails the run if the diff touched it, and fails a new pubspec dependency that is not an ad package.
- **Prove it.** One test under `test/` runs the screen's own action with ads off and with an ad failing: the action completes, the screen opens, and nothing throws. `no-show.md` has the row, and the pre-flight looks for the test.

## Adding a network in three steps

1. Read the plugin's page and changelog for the current major, today.
2. Write `supportedFormats` from what the plugin actually exposes.
3. Implement `create` for those formats only, with the per-format rules in `formats.md`.

That is the whole point of the split: a new network is a new file, not a rewrite. A web adapter is its own adapter for the same reason: the same interface, a completely different implementation behind it.

## The files, and what each one prevents

| File | Holds | The cause it prevents |
|---|---|---|
| `ad_types.dart` | the formats, the handle and adapter contracts, the ID map | one place for the contract, so no screen invents its own |
| `ad_gate.dart` | why a request waits, the held requests, the readiness signal | a request made before consent or initialization is dropped |
| `ad_core.dart` | the registry, the gate, the one initialization, retry, dispose | two initializations, a lost request, a retry that outlives its handle |
| `ad_calls.dart` | one method per format | a rewarded routed through the interstitial path |
| `ad_slot.dart` | the widget a screen puts in its tree | an ad that loads and never appears, or appears in a zero-height box |
| `ads.dart` | one import for a screen | a screen reaching into an adapter |

## The core owns three things

- **Initialization once.** One `initialize()` that the app calls once, before the first ad request.
- **The gate.** Premium, consent, and offline are checked once in the core, not in each screen.
- **The registry.** `AdCore.instance.handle(format, placement: 'home_banner')` returns the handle for that placement, so a screen never constructs an ad.
- **The queue and the reason.** A request that cannot go out yet is held with the reason it waits, and replayed when the reason is gone. `no-show.md` lists every cause, and `scripts/preflight.py` checks the code side of it.
