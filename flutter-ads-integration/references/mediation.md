# AdMob mediation: several networks, one SDK

Read this when: Step 2 chose AdMob with mediation, or Step 7 wires the partner adapters.

## What ships

- `google_mobile_ads` stays the only ad SDK in `pubspec.yaml`.
- Each partner is one official Google adapter package: `gma_mediation_unity`, `gma_mediation_applovin`, `gma_mediation_meta`. Read each one's page today for its current version, and its publisher (they are Google's own).
- **No Dart code per partner.** The adapters register themselves during `MobileAds.instance.initialize()`, so the app keeps one initialization and one adapter file. The work is the dependency, the console, and the consent lists.
- Formats: each partner carries its own set, in the table below. The format has to be integrated in the app before mediation can fill it.

## Which formats each partner carries

Read the three pages at `https://developers.google.com/admob/flutter/mediation` on the day, one per partner. Their capability tables are the only source, and this is what they said when the skill was written:

| Partner | Through the AdMob adapter | Not carried |
|---|---|---|
| Unity Ads | banner, interstitial, rewarded | native, app open, rewarded interstitial |
| AppLovin | banner, interstitial, rewarded, app open (its waterfall side in closed beta) | native, rewarded interstitial |
| Meta Audience Network | banner, interstitial, rewarded, rewarded interstitial, native | app open |

- **App open is not an AdMob mediation format for every partner.** AppLovin carries it, Unity Ads and Meta do not. Asking a group for a format its partner does not carry returns no fill, not an error.
- **Native through mediation exists** for Meta and for AdMob's own network. Unity's and AppLovin's AdMob adapters do not carry it, and that is a limit of those adapters, not of the networks: `networks.md` says where each network's native does run.
- **A partner that carries a format the core has no type for** (rewarded interstitial, today) is used only when the app itself requests that format through the AdMob SDK directly.

## Order of work

1. **The format in the app.** The core and the AdMob adapter are already there from Step 7; a format mediation will fill must be one the app actually requests.
2. **The partner account and its own app record.** Unity Ads project and Game ID, AppLovin SDK key, Meta property. The walkthrough in `prerequisites.md` covers each.
3. **The adapter dependency.** Add the partner package. Nothing else in the code changes.
4. **A mediation group per AdMob ad unit per format**, in the AdMob console, with the partner ad source added to it and the partner's placement or zone attached. One group per format keeps the reporting readable.
5. **The consent partner lists.** Add the partner to the GDPR ad partners list and the US state regulations list in AdMob's Privacy and messaging settings, or consent does not reach it.
6. **app-ads.txt per network.** Each partner has its own authorized seller line; a missing line loses that partner's demand.
7. **Test mode per partner.** Turn it on in the partner's dashboard. A mediated ad carries no "Test Ad" label, so the label cannot tell you whether a partner is in test mode.
8. **Verify.** Log the adapter statuses, then read which network filled a served ad.

## The one snippet

```dart
Future<void> initializeAds() async {
  final status = await MobileAds.instance.initialize();
  status.adapterStatuses.forEach((key, value) {
    debugPrint('adapter $key: ${value.description}');
  });
}
```

Every partner that is wired appears in that map with its initialization state. A partner that is missing from it is not in the build, whatever the console says.

## Bidding and waterfall

- A bidding ad source bids on each request; a waterfall source is called in the order the group lists it, with its own zone or placement.
- Bidding adapters require an explicit initialization call, which the single `initialize()` above is. Skipping it is why a bidding partner never fills.
- Google states that a version mismatch between an adapter and the SDK leads to build issues. Read both pages, and take the versions the adapter's own page asks for.

## What can go wrong

- **Adapter not initialized**: it is absent from the status map. Fix the dependency before touching the code.
- **Partner configured, no fill**: check the mediation group, the placement or zone, and the partner's own test mode.
- **Consent does not reach the partner**: the partner is missing from the GDPR or US state lists.
- **A partner appears in the app's ads but not in AdMob's reporting**: the group exists but the ad unit is not the one the app requests.
- **Attribution**: a mediated install needs that partner's SKAdNetwork identifiers in `Info.plist` too. `platform-setup.md`.
