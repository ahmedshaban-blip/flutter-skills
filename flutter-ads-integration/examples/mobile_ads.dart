// The AdMob adapter: routing, the unit lookup, and the app open hook. The
// format code lives in the mobile_*.dart files beside this one, one per format,
// and only those files import the SDK. Screens and the core never do.
import 'package:flutter/foundation.dart';
import 'package:flutter/widgets.dart';
import 'package:google_mobile_ads/google_mobile_ads.dart';
import '../ad_core.dart';
import 'mobile_banner.dart';
import 'mobile_fullscreen.dart';
import 'mobile_native.dart';

class AdMobAdapter implements AdNetworkAdapter {
  @override
  String get id => 'admob';

  @override
  Set<AdFormat> get supportedFormats => AdFormat.values.toSet();

  @override
  Future<void> initialize() => MobileAds.instance.initialize();

  @override
  AdHandle create(AdFormat format, {required String placement}) =>
      switch (format) {
        AdFormat.banner => MobileBanner(placement),
        AdFormat.native => MobileNative(placement),
        _ => MobileFullScreen(placement, format),
      };
}

const Map<AdFormat, String> _testIds = {
  AdFormat.banner: 'ca-app-pub-3940256099942544/9214589741',
  AdFormat.interstitial: 'ca-app-pub-3940256099942544/1033173712',
  AdFormat.rewarded: 'ca-app-pub-3940256099942544/5224354917',
  AdFormat.native: 'ca-app-pub-3940256099942544/2247696110',
  AdFormat.appOpen: 'ca-app-pub-3940256099942544/9257395921',
};

/// The unit a handle loads: Google's sample in debug, his own otherwise. A
/// missing production key throws here, before a request goes out.
String mobileUnitId(AdFormat format, String placement) =>
    (kDebugMode ? _testIds[format] : null) ??
    PRODUCTION_IDS['${format.name}:$placement']!;

/// Call once, after the first frame. The mode itself lives in the core, so this
/// only forwards the event.
void startAppOpen() {
  AppStateEventNotifier.startListening();
  AppStateEventNotifier.appStateStream.listen((state) {
    if (state == AppLifecycleState.resumed) AdCore.instance.onForeground();
  });
}
