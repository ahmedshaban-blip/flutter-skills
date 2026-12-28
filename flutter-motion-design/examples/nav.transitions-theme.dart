// nav.transitions-theme - one table, one builder per platform. Do not set a
// builder per route on top of this: the theme is the only place it belongs.
import 'package:cupertino_ui/cupertino_ui.dart';
import 'package:material_ui/material_ui.dart';

PageTransitionsTheme pageTransitionsTheme() {
  return const PageTransitionsTheme(
    builders: <TargetPlatform, PageTransitionsBuilder>{
      // Android's own default since 3.38, and it supports the predictive back gesture.
      TargetPlatform.android: PredictiveBackPageTransitionsBuilder(),
      // iOS and macOS keep the horizontal slide with the edge swipe.
      TargetPlatform.iOS: CupertinoPageTransitionsBuilder(),
      TargetPlatform.macOS: CupertinoPageTransitionsBuilder(),
      // Desktop and web have no platform idiom to follow: fade forwards is the
      // least surprising, and it costs the compositor nothing.
      TargetPlatform.windows: FadeForwardsPageTransitionsBuilder(),
      TargetPlatform.linux: FadeForwardsPageTransitionsBuilder(),
      TargetPlatform.fuchsia: FadeForwardsPageTransitionsBuilder(),
    },
  );
}

// Web is not a TargetPlatform, so a web build uses whichever platform the app
// reports. If the app is web-only, set the default:
//   ThemeData(pageTransitionsTheme: pageTransitionsTheme())
// and keep android/iOS entries so a later mobile build is not forgotten.
//
// The alternatives, if a project wants a different feel:
//   FadeUpwardsPageTransitionsBuilder - pre-Material 3 default
//   OpenUpwardsPageTransitionsBuilder - vertical slide
//   ZoomPageTransitionsBuilder       - Material 3 zoom
//   FadeForwardsPageTransitionsBuilder - Android U style, horizontal
// CupertinoPageTransitionsBuilder lives in cupertino_ui since Flutter 3.44.
