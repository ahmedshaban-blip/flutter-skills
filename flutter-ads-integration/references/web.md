# Web: AdSense and Ad Manager

Read this when: the platform choice included Web.

## Web is its own path

- Flutter web is not a variant of the mobile integration. The mobile ad SDKs do not run in a browser, so nothing from the mobile adapter carries over except the core interface.
- Desktop stays out of scope. A Windows, macOS or Linux build gets no ad code.
- There is no official Flutter plugin that serves ads to an ordinary Flutter web app. Say that before the plan, not after.

## What actually exists

- **The `google_adsense` package** is published by labs.flutter.dev and its own page is explicit: it is only intended for use by web games, the H5 Games Ads product is in beta and needs an application, and the Ad Unit Widget is experimental and invitation-only and not accepting applications now. So it is not the general route, and planning an ordinary app on it would be a promise the package does not make.
- **For an ordinary Flutter web app**, serve AdSense or Ad Manager through the page itself. Two routes:
  1. **A page-level script.** Add the network's own snippet to `web/index.html` (or a small bootstrap script) and address slots by element id. Simple and fast; the ad lives outside the widget tree.
  2. **A platform view.** Host a `div` with `HtmlElementView` and let AdSense or the Google Publisher Tag fill it. The ad sits in the layout, and the platform view has its own compositing cost.
- **Label each as what it is**: a page-level script or a platform view over the network's own tag, not an official Flutter plugin. Never describe either as an SDK integration.

## Prerequisites, before any code

- An AdSense account, and the site approved for it. A new site is reviewed before it serves.
- The site's domain, and an `ads.txt` file at its root carrying the publisher ID. Google states ads.txt is not mandatory and is highly recommended, and that a change can take days to appear.
- A consent approach for the regions served. The mobile consent tool is part of the mobile SDK; on web use a Google-certified consent platform or the network's own consent message.
- Ad Manager instead of AdSense means an ad unit, a network code, and the Publisher Tag.

## The adapter

- The core interface is unchanged. The web adapter implements the formats its route can actually serve, and declares the rest as absent instead of faking them.
- Realistic on web: banner and native-style units. Interstitial, rewarded and app open are not part of an ordinary AdSense page; say so.
- No mobile SDK call appears in the web adapter. If you find one, the platform choice was wrong.

## Web-specific behaviour

- **Layout shift**: reserve the slot's height before the ad fills, or the page jumps under the reader.
- **Refresh**: the network refreshes its own slots. Do not add a timer.
- **Blocked ads**: an ad blocker leaves an empty box. Collapse it rather than leaving a gap.
- **Policy**: the publisher policies apply, including placement, content and accidental-click rules.
- **Verification**: a web ad is proven in the browser, with the network's own preview or a test unit, and the console open for the tag's errors. An empty box is not proof either way.
