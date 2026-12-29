# Prerequisites: every value, where it comes from

Read this when: Step 5d, before any code is planned.

## How to use it

- Print the checklist for the platforms and the route he chose, in this order, and walk it with him one item at a time.
- For each item: say what the value is, the exact page to open, and exactly what to paste back.
- **A missing value stops the step.** Ask for it and wait. Do not continue with a guess.
- **Never invent an ID and never leave a placeholder that looks real.** No `ca-app-pub-XXXXXXXXXXXXXXXX`, no `YOUR_ID`, no zero-filled slot. If he has not supplied it, the plan is not ready.
- Record each value in the plan, with the page it came from. These IDs are not secrets; a password or a code is, and is never collected in chat.

## Mobile: AdMob, Android and iOS

1. **The AdMob account and the app.** `https://apps.admob.com`. Apps, then Add app, then the platform. This creates the app record every ad unit hangs off.
2. **The AdMob app ID.** The app's App settings. It looks like `ca-app-pub-<digits>~<digits>`, with a tilde. **Paste back**: the app ID for each platform. The tilde version, never an ad unit ID.
3. **One ad unit per format per platform.** Apps, Ad units, Add ad unit, then the format, then a name he will recognise. The unit ID looks like `ca-app-pub-<digits>/<digits>`, with a slash. **Paste back**: one line per format and platform, with the placement each one belongs to.
4. **The payment profile.** AdMob, Payments. It has to exist before he is paid, not before ads serve. **Paste back**: confirmation it is complete, or that he wants to do it later.
5. **The test ad unit IDs Google publishes.** `https://developers.google.com/admob/flutter/test-ads`, and each format's page for its own test unit. Read them there today; they are Google's constants, not his, and this skill does not print them.
6. **app-ads.txt, if iOS and Android are both in scope.** The developer website on his store listing, with the publisher line at its root. **Paste back**: the URL where it is live, or a decision to skip it.

## Mobile: Unity Ads, standalone

1. **The account and the project.** Sign in to Unity Ads, open Monetization, and create the project for this app, on the platform he ships. **Paste back**: the project name.
2. **The Game ID.** The project's own Game ID, one per platform. It is not a store ID and not a package name. **Paste back**: the Game ID for each platform.
3. **One placement per format per platform.** Monetization, Placements, Add ad unit, then the format and the platform, with the non-bidding setup for a standalone integration. **Paste back**: one placement ID per format and platform, with its placement.
4. **Test mode.** Monetization, Testing: force test mode on for the devices he tests with, or add a test device. **Paste back**: that it is on.
5. **app-ads.txt.** Unity's authorized seller line at the developer website root. **Paste back**: the URL where it is live, or a decision to skip it.
6. **The payment and tax profile.** Needed before payout, not before serving. **Paste back**: done, or later.

## Mobile: Unity LevelPlay, standalone or as the controller

This is the route that carries Unity's native format, so it is the one to walk when he wants native from Unity.

1. **The account and the app.** `https://unity.com/products/levelplay`, then the LevelPlay dashboard. Add the app with its real package or bundle ID, one entry per platform. **Paste back**: the app name and its package or bundle ID.
2. **The app key.** The app's own App key in the dashboard. It is not the Unity Ads Game ID and not a store ID. **Paste back**: the app key for each platform.
3. **One ad unit per format per platform.** Ad units, then Create ad unit, then the format. **Paste back**: one ad unit ID per format and platform, with the placement each one belongs to.
4. **A placement for native.** A LevelPlay native request carries a placement name, not an ad unit ID: `LevelPlayNativeAd` has no ad unit field. **Paste back**: the placement name he created for native.
5. **The networks LevelPlay will mediate.** Each one is an adapter added to the Android and iOS projects, with its own account and keys. Ask which ones he wants, and walk each one's own page from LevelPlay's mediation networks list. **Paste back**: the networks he enabled, by name.
6. **The build requirements the plugin states.** Read the plugin's page for its Kotlin, Xcode and deployment-target requirements, and the Play services dependencies it asks for on Android. **Paste back**: nothing, it is build work, but a mismatch here is a failed build rather than a failed ad.
7. **iOS specifics.** The App Transport Security setting the plugin asks for, and the SKAdNetwork identifier it lists. **Paste back**: that both are in `Info.plist`.
8. **Test mode.** LevelPlay's own test suite for the device, and `LevelPlay.validateIntegration()` in the log. **Paste back**: that it is on.
9. **app-ads.txt.** Unity's authorized seller line, plus one per network he enabled. **Paste back**: the URL and the lines as published.
10. **The payment profile.** **Paste back**: done, or later.

## Mobile: AppLovin MAX, standalone

1. **The account and the app.** `https://dash.applovin.com`, Applications under Monetization, with the real package or bundle ID. **Paste back**: the app name and its package or bundle ID.
2. **The SDK key.** Account, General, Keys. It is a public key, safe to paste. **Paste back**: the SDK key.
3. **One ad unit per format per platform.** `https://dash.applovin.com/o/mediation/ad_units`. **Paste back**: one ad unit ID per format and placement.
4. **The networks MAX will aggregate.** Each one is an adapter in the MAX dashboard and has its own account, its own app and its own keys. Ask which ones he wants, and walk each one's own dashboard. **Paste back**: the networks he enabled, by name.
5. **Test mode.** MAX's own test mode guide, and the device list. **Paste back**: that it is on.
6. **app-ads.txt.** AppLovin's authorized seller line, plus one per network he enabled. **Paste back**: the URL and the lines as published.
7. **The payment profile.** **Paste back**: done, or later.

## Mobile: Start.io, standalone

1. **The account and the app.** The Start.io portal, with the real package or bundle ID. **Paste back**: the app name.
2. **The app ID.** The portal's app ID, one per platform. This is the whole integration: Start.io has no per-placement IDs. **Paste back**: the app ID for each platform.
3. **Where the app ID goes.** `com.startapp.sdk.APPLICATION_ID` as a `meta-data` entry in `AndroidManifest.xml`, and the same key in `Info.plist` on iOS. The package's own page shows both. **Paste back**: nothing, it is code work.
4. **Return ads and splash ads.** Both are on by default, and both are off here: a return ad is an ad outside the placement plan, and a splash ad is an ad on first run, which this skill never allows. **Paste back**: that he accepts them being off.
5. **Test mode.** The package's own switch, and it must be off in release. **Paste back**: nothing, it is code work.
6. **The payment profile.** **Paste back**: done, or later.
7. **Say it once**: this is a third-party package, last published two years ago. If he wants a network with a current SDK, the mediation route carries others.

## Mobile: mediation groups, when AdMob is the controller

One pass per partner he wants inside AdMob. The partner's own guide is Google's page for that network, read today.

1. **The partner account, app and placement.** Unity Ads project and placement IDs, AppLovin SDK key and zone IDs, or a Meta property and placement ID. **Paste back**: the IDs the partner console shows.
2. **The adapter package.** `gma_mediation_unity`, `gma_mediation_applovin` or `gma_mediation_meta`, read at its current version on pub.dev. **Paste back**: nothing, it is code work.
3. **One mediation group per AdMob ad unit per format**, with that partner's ad source added and its placement or zone attached. **Paste back**: the group name for each ad unit, and which partner is in it.
4. **The consent lists.** Add the partner to the GDPR ad partners list and the US state regulations list in AdMob's Privacy and messaging settings. **Paste back**: that it is added, or that those regions are out of scope.
5. **The partner's app-ads.txt line.** **Paste back**: the line as published.
6. **The partner's own test mode.** **Paste back**: that it is on for each partner.
7. **The verification page for that partner**, from `https://developers.google.com/admob/flutter/mediation`, read today. It is the page that says what the partner needs beyond the adapter.

## Web: AdSense

1. **The AdSense account.** `https://adsense.google.com`. Sign up or sign in; an existing Google account is fine. **Paste back**: that the account exists and is approved.
2. **Add the site.** Sites, then Add site, then the bare domain with no path and no `www` unless that is the canonical host. The steps are on `https://support.google.com/adsense/answer/12169212`. **Paste back**: the exact site he added.
3. **Verify ownership.** AdSense offers three methods and he picks one: the AdSense code snippet in the page's `<head>`, an ads.txt snippet at the root, or a meta tag in the head. All three are on `https://support.google.com/adsense/answer/7584263`. **Paste back**: which method he used, and the status AdSense shows.
4. **The review status.** Sites, and the status column, described on `https://support.google.com/adsense/answer/12131223`. While it is pending, the site does not serve and nothing in the code will change that. Say so, plan the integration, and do not promise a serving date.
5. **The publisher ID.** Account, Settings, Account information, on `https://support.google.com/adsense/answer/105516`. It looks like `pub-<16 digits>`. **Paste back**: the publisher ID.
6. **One ad unit per placement.** Ads, By ad unit, Display ads, then a name and a shape. The unit's `data-ad-slot` is a 10 digit number. **Paste back**: one slot ID per placement, with the placement named.
7. **The script tag.** The AdSense code snippet, which carries `client=ca-pub-<his publisher digits>`. It goes in the page's head, once.
8. **ads.txt.** At the site root, one line: `google.com, <publisher ID without pub->, DIRECT, f08c47fec0942fa0`. The guide is `https://support.google.com/adsense/answer/12171612`. **Paste back**: the URL where the file is live, and the line as published.
9. **A consent message for EEA and UK traffic.** Privacy and messaging, then a GDPR message, published before serving in those regions. **Paste back**: that it is published, or that those regions are out of scope.
10. **The policy centre.** Check it for violations before the plan. A violation can block serving for the site, and a serious one for the account. The policies are at `https://support.google.com/adsense/answer/10502938`.

## Web: Ad Manager instead of AdSense

1. **The network.** `https://admanager.google.com`, and either an existing network or a new one. **Paste back**: that it exists.
2. **The network code.** Shown at the top of the Ad Manager page and described on `https://support.google.com/admanager/answer/7674889`. It looks like `/12345678`. **Paste back**: the network code.
3. **One ad unit per placement.** Inventory, Ad units, New ad unit, described on `https://support.google.com/admanager/answer/10477477`. Its code path is the network code plus the unit name. **Paste back**: one line per placement.
4. **The GPT tag.** The ad unit's Tags tab, with the Publisher Tag for that unit. It goes in the page, or in the platform view.

## What stops the plan

Any value in the list above that he has not supplied. The plan waits for it, or leaves that placement out and says so. There is no third option, and a placeholder is not one.
