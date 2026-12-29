// The Unity LevelPlay adapter: routing, init, and the unit lookup. LevelPlay is
// Unity's mediator: one SDK, and the networks it aggregates are configured in
// its dashboard. The format files beside it hold the per-format code, and they
// are the only ones that import the plugin.
//
// It is the route here that carries Unity's own native format: AdMob's adapter
// for Unity Ads does not expose native, and unity_ads_plugin does not either.
import 'dart:async';
import 'package:flutter/foundation.dart';
import 'package:unity_levelplay_mediation/unity_levelplay_mediation.dart';
import '../ad_core.dart';
import 'levelplay_banner.dart';
import 'levelplay_fullscreen.dart';
import 'levelplay_native.dart';

const String levelPlayAppKey = String.fromEnvironment('LEVELPLAY_APP_KEY');

class LevelPlayAdapter implements AdNetworkAdapter {
  @override
  String get id => 'levelplay';

  /// MREC is a banner size here, not a format of its own, and the Flutter
  /// plugin has no app open format.
  @override
  Set<AdFormat> get supportedFormats => const {
        AdFormat.banner,
        AdFormat.interstitial,
        AdFormat.rewarded,
        AdFormat.native,
      };

  @override
  Future<void> initialize() async {
    final done = Completer<void>();
    await LevelPlay.init(
      initRequest: LevelPlayInitRequest.builder(levelPlayAppKey).build(),
      initListener: _Init(done),
    );
    await done.future;
  }

  @override
  AdHandle create(AdFormat format, {required String placement}) =>
      switch (format) {
        AdFormat.banner => LevelPlayBanner(placement),
        AdFormat.native => LevelPlayNative(placement),
        _ => LevelPlayFullScreen(placement, format),
      };
}

/// An ad unit per format, and for native the LevelPlay placement name, which is
/// what a native request carries: LevelPlay native has no ad unit id.
String levelPlayUnitId(AdFormat format, String placement) =>
    PRODUCTION_IDS['${format.name}:$placement']!;

class _Init implements LevelPlayInitListener {
  _Init(this._done);
  final Completer<void> _done;

  @override
  void onInitSuccess(LevelPlayConfiguration configuration) => _done.complete();

  @override
  void onInitFailed(LevelPlayInitError error) {
    debugPrint('[levelplay] init failed: ${error.errorMessage}');
    _done.complete();
  }
}
