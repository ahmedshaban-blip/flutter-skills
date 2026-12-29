# Ad blockers, VPNs and Private DNS

Read this when a load fails, when a user says no ad ever shows, or when he asks whether the app may gate on a blocker. It answers three questions in order: what the SDK can prove, what the platform lets an app observe, and which policies allow acting on it. Every fact here carries its source, so a later step cites this file instead of re-deriving it.

## What a failed load reports

The AdMob SDK reports a code, a domain, a message and response info, and nothing else: [Flutter ad load errors](https://developers.google.com/admob/flutter/ad-load-errors).

| Code | Android constant | iOS constant | What it means |
|---|---|---|---|
| 0 | `ERROR_CODE_INTERNAL_ERROR` | server error | an invalid response came back from the ad server |
| 1 | `ERROR_CODE_INVALID_REQUEST` | invalid request | the request itself is wrong, usually an ad unit ID |
| 2 | `ERROR_CODE_NETWORK_ERROR` | network error | the request could not be made or answered over the network |
| 3 | `ERROR_CODE_NO_FILL` | no fill | the request succeeded and no ad was returned |

Android constants: [AdRequest](https://developers.google.com/admob/android/reference/com/google/android/gms/ads/AdRequest). iOS codes: [GADErrorCode](https://developers.google.com/admob/ios/api/reference/Enums/GADErrorCode).

Two consequences decide the whole design:

- **No fill can never indicate blocking.** The server answered, so the path to it worked. A gate that fires on no fill is a gate that fires on normal demand.
- **A network error cannot prove blocking either.** Google's own error guide says a network error can come from a phone changing networks, from network disturbance, and that "some telecom providers may also limit specific traffic due to policy": [common SDK error codes](https://support.google.com/admob/answer/15090849). A blocker, an offline device, a captive portal and a carrier filter produce the same code.

There is no error code, field or callback that names a blocker. Anything that claims otherwise is inferring.

## What the platform lets an app observe

Android, no entitlement needed:

- `NetworkCapabilities.hasTransport(TRANSPORT_VPN)`, and `NET_CAPABILITY_NOT_VPN` cleared, say that some VPN is carrying traffic: [NetworkCapabilities](https://developer.android.com/reference/android/net/NetworkCapabilities). It cannot say whether that VPN filters anything, and a corporate VPN looks identical to a blocker.
- `LinkProperties.isPrivateDnsActive()` and `getPrivateDnsServerName()` say that strict Private DNS is on and to which host: [LinkProperties](https://developer.android.com/reference/android/net/LinkProperties). A blocking resolver and a plain one look the same; only the hostname hints at which.
- Connectivity callbacks need no permission; querying `ConnectivityManager` needs `ACCESS_NETWORK_STATE`.

iOS, an ordinary app:

- `NEVPNManager` is the class for a Personal VPN, and Apple ties it to the Personal VPN entitlement: [NEVPNManager](https://developer.apple.com/documentation/networkextension/nevpnmanager), [Personal VPN Entitlement](https://developer.apple.com/documentation/bundleresources/entitlements/com.apple.developer.networking.vpn.api). Without it an app cannot read another app's VPN state.
- `NWPathMonitor` reports reachability and interface type, with no VPN flag: [NWPathMonitor](https://developer.apple.com/documentation/network/nwpathmonitor).
- DNS filtering on iOS runs as a network extension, so the app sees only a failed request.

So iOS has two signals and Android has three.

## The rule

- **Two agreeing signals decide. One is a hint, and a hint never gates.** A VPN that is up is a hint, never proof.
- **A thrown detector is not a verdict.** If a probe throws or times out, that signal is unobserved, and the app carries on.
- **No fill is not evidence**, on any platform, at any policy level.
- Probes carry a timeout of about three seconds each, the verdict is cached for about forty five seconds, and on mobile the probing runs off the main thread.

The three signals: the SDK's failure code (network or timeout only), DNS resolution of that SDK's own ad hosts, and on Android the VPN transport plus the Private DNS state. A DNS answer that is an all-zero or loopback address is a sinkhole; a resolution failure is weaker, because a timeout looks the same.

## The four policies, asked once at setup

Ask which policy he wants, state the default and its reason, and record the answer in the plan. Never choose one silently.

1. **Log and continue.** Debug-only logging, no user-visible change.
2. **Non-blocking notice.** A line in the app's own voice, dismissible, the action always completes.
3. **Gate the exact action the ad appears after.** The default on mobile.
4. **Block the app at a gate screen with retry.** The strongest, and the one to argue against.

Default 3 on mobile, 2 on web, and say why: a web blocker can return a fake successful response, so the web signal is weaker.

Ask three more, each with a default:

- **Which action is gated**: the one whose result is saved or sent, never one that only opens a screen.
- **Notice frequency**: every time, once per session, or once per day. Default every time.
- **Retry**: two automatic attempts after the blocker clears, plus a manual button. Default yes.

## What the policy says

- Play, Ads policy: "Your app cannot force a user to click an ad or submit personal information for advertising purposes before they can fully use an app": [Play Ads](https://support.google.com/googleplay/android-developer/answer/9857753). The same page carves out rewarded ads that a user opts into, and that carve-out is the sanctioned shape for gating: an opt-in reward, not a blocked core action.
- AdMob forbids rewarding clicks, not views: "Any compensation or other incentives to click ads are strictly prohibited": [implementation guidance](https://support.google.com/admob/answer/2936217). Rewards for viewing are a supported format: [rewarded policies](https://support.google.com/admob/answer/7313578).
- Google's own answer to blockers on the web is a message that asks and offers an alternative, and it is desktop web only, not apps: [ad blocking recovery messages](https://support.google.com/admanager/answer/10954990).

State this before delivery: gating a core action reads against the Play line above, and the shape Google sanctions is gating an opt-in rewarded ad.

## Where the evidence is thin

- No Google page describes what the SDK returns when ad hosts are blocked. The mapping to a network error is inference plus field reports.
- No Play or AdMob text addresses app-level blocking of ad-blocker users either way. The reading above is an argument from adjacent clauses, and the skill says so rather than quoting a rule that does not exist.
- iOS entitlement approval for detection purposes is undocumented, and the entitlement's stated purpose is creating a VPN, not observing one.

## Sources

- [AdRequest constants](https://developers.google.com/admob/android/reference/com/google/android/gms/ads/AdRequest)
- [GADErrorCode](https://developers.google.com/admob/ios/api/reference/Enums/GADErrorCode)
- [Common SDK error codes](https://support.google.com/admob/answer/15090849)
- [Flutter ad load errors](https://developers.google.com/admob/flutter/ad-load-errors)
- [NetworkCapabilities](https://developer.android.com/reference/android/net/NetworkCapabilities)
- [LinkProperties](https://developer.android.com/reference/android/net/LinkProperties)
- [NEVPNManager](https://developer.apple.com/documentation/networkextension/nevpnmanager)
- [Play Ads policy](https://support.google.com/googleplay/android-developer/answer/9857753)
- [AdMob implementation guidance](https://support.google.com/admob/answer/2936217)
- [Rewarded ad policies](https://support.google.com/admob/answer/7313578)
- [Ad blocking recovery messages](https://support.google.com/admanager/answer/10954990)
