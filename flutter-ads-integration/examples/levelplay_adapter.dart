// Unity LevelPlay behind the core. Only this file imports the plugin. LevelPlay
// is Unity's mediator: one SDK, the networks it aggregates are configured in
// its dashboard. It is the only route here that carries Unity's own native
// format: AdMob's adapter for Unity Ads does not expose native, and
// unity_ads_plugin does not either.
import 'dart:async';
import 'package:flutter/foundation.dart';
import 'package:flutter/widgets.dart';
import 'package:unity_levelplay_mediation/unity_levelplay_mediation.dart';
import '../ad_core.dart';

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
        AdFormat.banner => _LevelPlayBanner(placement),
        AdFormat.native => _LevelPlayNative(placement),
        _ => _LevelPlayFullScreen(placement, format),
      };
}

/// An ad unit per format, and for native the LevelPlay placement name, which is
/// what a native request carries: LevelPlay native has no ad unit id.
String _id(AdFormat f, String p) => PRODUCTION_IDS['${f.name}:$p']!;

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

/// A LevelPlay banner loads when its platform view is created, so ready means
/// requested and the view reports the real outcome in the log.
class _LevelPlayBanner implements AdHandle, LevelPlayBannerAdViewListener {
  _LevelPlayBanner(this.placement);
  final String placement;
  final GlobalKey<LevelPlayBannerAdViewState> _key = GlobalKey();
  bool _requested = false;

  @override
  AdFormat get format => AdFormat.banner;

  @override
  bool get isReady => _requested;

  @override
  Future<void> load() async => _requested = true;

  @override
  Future<bool> show({void Function(int, String)? onReward}) async => _requested;

  @override
  Widget build(BuildContext context) => LevelPlayBannerAdView(
        key: _key,
        adUnitId: _id(AdFormat.banner, placement),
        adSize: LevelPlayAdSize.BANNER,
        placementName: placement,
        listener: this,
        onPlatformViewCreated: () => _key.currentState?.loadAd(),
      );

  @override
  void dispose() => _requested = false;

  @override
  void onAdLoaded(LevelPlayAdInfo adInfo) =>
      debugPrint('[levelplay] banner loaded');

  @override
  void onAdLoadFailed(LevelPlayAdError error) {
    debugPrint('[levelplay] banner failed: $error');
    AdCore.instance.scheduleRetry(AdFormat.banner, placement);
  }

  @override
  void onAdDisplayed(LevelPlayAdInfo adInfo) {}
  @override
  void onAdDisplayFailed(LevelPlayAdInfo adInfo, LevelPlayAdError error) {}
  @override
  void onAdClicked(LevelPlayAdInfo adInfo) {}
  @override
  void onAdExpanded(LevelPlayAdInfo adInfo) {}
  @override
  void onAdCollapsed(LevelPlayAdInfo adInfo) {}
  @override
  void onAdLeftApplication(LevelPlayAdInfo adInfo) {}
}

/// Interstitial and rewarded are separate ad objects with one shape. The reward
/// is granted on the rewarded callback, never on a close.
class _LevelPlayFullScreen with NonWidgetAd
    implements AdHandle, LevelPlayInterstitialAdListener, LevelPlayRewardedAdListener {
  _LevelPlayFullScreen(this.placement, this.format) {
    if (format == AdFormat.rewarded) {
      _r = LevelPlayRewardedAd(adUnitId: _id(format, placement))..setListener(this);
    } else {
      _i = LevelPlayInterstitialAd(adUnitId: _id(format, placement))
        ..setListener(this);
    }
  }

  final String placement;
  @override
  final AdFormat format;
  LevelPlayInterstitialAd? _i;
  LevelPlayRewardedAd? _r;
  bool _ready = false;
  bool _showing = false;
  void Function(int, String)? _onReward;

  @override
  bool get isReady => _ready && !_showing;

  @override
  Future<void> load() async {
    if (format == AdFormat.rewarded) {
      await _r?.loadAd();
    } else {
      await _i?.loadAd();
    }
  }

  @override
  Future<bool> show({void Function(int, String)? onReward}) async {
    final r = _r;
    final i = _i;
    final ready = r != null ? await r.isAdReady() : await i!.isAdReady();
    if (!ready) return false;
    _showing = true;
    _ready = false;
    _onReward = onReward;
    if (r != null) {
      await r.showAd(placementName: placement);
    } else {
      await i!.showAd(placementName: placement);
    }
    _showing = false;
    return true;
  }

  @override
  void dispose() {
    _ready = false;
    _i?.dispose();
    _r?.dispose();
  }

  @override
  void onAdLoaded(LevelPlayAdInfo adInfo) {
    _ready = true;
  }

  @override
  void onAdLoadFailed(LevelPlayAdError error) {
    debugPrint('[levelplay] $format failed: $error');
    _ready = false;
    AdCore.instance.scheduleRetry(format, placement);
  }

  @override
  void onAdInfoChanged(LevelPlayAdInfo adInfo) {}
  @override
  void onAdDisplayed(LevelPlayAdInfo adInfo) {}
  @override
  void onAdDisplayFailed(LevelPlayAdError error, LevelPlayAdInfo adInfo) {
    _ready = false;
  }

  @override
  void onAdClicked(LevelPlayAdInfo adInfo) {}
  @override
  void onAdClosed(LevelPlayAdInfo adInfo) {
    _ready = false;
    load();
  }

  @override
  void onAdRewarded(LevelPlayReward reward, LevelPlayAdInfo adInfo) =>
      _onReward?.call(reward.amount, reward.name);
}

/// Native loads from its view, by placement name, and the template paints the
/// assets. The box the screen gives it decides the height.
class _LevelPlayNative implements AdHandle, LevelPlayNativeAdListener {
  _LevelPlayNative(this.placement) {
    _ad = LevelPlayNativeAd.builder()
        .withPlacementName(_id(AdFormat.native, placement))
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
