// LevelPlay native loads from its view, by placement name, and the template
// paints the assets. The box the screen gives it decides the height.
import 'package:flutter/foundation.dart';
import 'package:flutter/widgets.dart';
import 'package:unity_levelplay_mediation/unity_levelplay_mediation.dart';
import '../ad_core.dart';
import 'levelplay_adapter.dart';

class LevelPlayNative implements AdHandle, LevelPlayNativeAdListener {
  LevelPlayNative(this.placement) {
    _ad = LevelPlayNativeAd.builder()
        .withPlacementName(levelPlayUnitId(AdFormat.native, placement))
        .build()
      ..setListener(this);
  }

  final String placement;
  late final LevelPlayNativeAd _ad;
  bool _requested = false;
  bool _ready = false;

  @override
  AdFormat get format => AdFormat.native;

  @override
  bool get isReady => _ready;

  @override
  Future<void> load() async {
    _ready = false;
    _requested = true;
  }

  @override
  Future<bool> show({void Function(int, String)? onReward}) async => _ready;

  @override
  Widget build(BuildContext context) => LevelPlayNativeAdView(
        nativeAd: _ad,
        templateType: LevelPlayTemplateType.SMALL,
        width: double.infinity,
        height: 180,
        onPlatformViewCreated: () {
          if (_requested) _ad.loadAd();
        },
      );

  @override
  void dispose() {
    _ready = false;
    _ad.destroyAd();
  }

  @override
  void onAdLoaded(LevelPlayNativeAd nativeAd, AdInfo adInfo) {
    _ready = true;
  }

  @override
  void onAdLoadFailed(LevelPlayNativeAd nativeAd, IronSourceError error) {
    debugPrint('[levelplay] native failed: $error');
    _ready = false;
    AdCore.instance.scheduleRetry(AdFormat.native, placement);
  }

  @override
  void onAdImpression(LevelPlayNativeAd nativeAd, AdInfo adInfo) {}
  @override
  void onAdClicked(LevelPlayNativeAd nativeAd, AdInfo adInfo) {}
}
