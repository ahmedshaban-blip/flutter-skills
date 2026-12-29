// The Start.io adapter: routing and the SDK handle. The format files beside it
// hold the per-format code, and they are the only ones that import the plugin.
//
// startapp_sdk is a third-party package published by start.io, and its last
// release was two years ago. The skill labels it that way everywhere. The app ID
// is the whole integration: Start.io has no per-placement IDs, and the format is
// chosen in code.
import 'package:flutter/foundation.dart';
import 'package:startapp_sdk/startapp.dart';
import '../ad_core.dart';
import 'startio_banner.dart';
import 'startio_fullscreen.dart';
import 'startio_native.dart';

class StartIoAdapter implements AdNetworkAdapter {
  final StartAppSdk sdk = StartAppSdk();

  @override
  String get id => 'startio';

  /// All four formats the plugin exposes. Start.io has no app open: a start is
  /// covered by its splash ad, which is a manifest flag, not a request.
  @override
  Set<AdFormat> get supportedFormats => const {
        AdFormat.banner,
        AdFormat.interstitial,
        AdFormat.rewarded,
        AdFormat.native,
      };

  @override
  Future<void> initialize() async => sdk.setTestAdsEnabled(kDebugMode);

  @override
  AdHandle create(AdFormat format, {required String placement}) =>
      switch (format) {
        AdFormat.banner => StartIoBanner(sdk, placement),
        AdFormat.native => StartIoNative(sdk, placement),
        _ => StartIoFullScreen(sdk, placement, format),
      };
}
