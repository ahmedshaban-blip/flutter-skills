// The AdMob adapter. Copy to lib/ads/adapters/admob_adapter.dart.
// Only this file and admob_app_open.dart import google_mobile_ads.

import 'package:flutter/foundation.dart';
import 'package:google_mobile_ads/google_mobile_ads.dart';
import '../ad_core.dart';
import 'admob_app_open.dart';

class AdMobAdapter implements AdNetworkAdapter {
  @override
  String get id => 'admob';
  @override
  Set<AdFormat> get supportedFormats => AdFormat.values.toSet();
  @override
  Future<void> initialize() => MobileAds.instance.initialize();
  @override
  AdHandle create(AdFormat format, {required String placement}) =>
      format == AdFormat.banner
          ? _BannerHandle(placement)
          : format == AdFormat.appOpen
              ? AppOpenAdHandle()
              : _FullScreenHandle(placement, format);
}

/// App open has its own handle; its unit ID lives in admob_app_open.dart.
const Map<AdFormat, String> _testIds = {
  AdFormat.banner: 'ca-app-pub-3940256099942544/9214589741',
  AdFormat.interstitial: 'ca-app-pub-3940256099942544/1033173712',
  AdFormat.rewarded: 'ca-app-pub-3940256099942544/5224354917',
};

String _unitId(AdFormat format, String placement) =>
    (kDebugMode ? _testIds[format] : null) ??
    PRODUCTION_IDS['${format.name}:$placement']!;

class _BannerHandle implements AdHandle {
  _BannerHandle(this.placement);
  final String placement;
  BannerAd? _ad;
  bool _ready = false;

  @override
  AdFormat get format => AdFormat.banner;
  @override
  bool get isReady => _ready;

  @override
  Future<void> load() async {
    _ad?.dispose();
    final ad = BannerAd(
      adUnitId: _unitId(AdFormat.banner, placement),
      size: AdSize.banner,
      request: const AdRequest(),
      listener: BannerAdListener(
        onAdLoaded: (_) => _ready = true,
        onAdFailedToLoad: (ad, e) =>
            AdCore.instance.scheduleRetry(AdFormat.banner, placement, e),
      ),
    );
    _ad = ad;
    await ad.load();
  }

  @override
  Future<bool> show({void Function(int, String)? onReward}) async => _ready;

  @override
  Widget build(BuildContext context) {
    final ad = _ad;
    if (!_ready || ad == null) return const SizedBox.shrink();
    return SizedBox(height: ad.size.height.toDouble(), child: AdWidget(ad: ad));
  }

  @override
  void dispose() {
    _ad?.dispose();
    _ad = null;
    _ready = false;
  }
}

class _FullScreenHandle with NonWidgetAd implements AdHandle {
  _FullScreenHandle(this.placement, this.format);
  final String placement;
  @override
  final AdFormat format;
  InterstitialAd? _i;
  RewardedAd? _r;
  bool _showing = false;

  @override
  bool get isReady => !_showing && (_i != null || _r != null);

  @override
  Future<void> load() async {
    final id = _unitId(format, placement);
    if (format == AdFormat.interstitial) {
      await InterstitialAd.load(
          adUnitId: id,
          request: const AdRequest(),
          adLoadCallback: InterstitialAdLoadCallback(
              onAdLoaded: (ad) => _i = ad,
              onAdFailedToLoad: (e) => AdCore.instance.scheduleRetry(format, placement, e)));
    } else if (format == AdFormat.rewarded) {
      await RewardedAd.load(
          adUnitId: id,
          request: const AdRequest(),
          rewardedAdLoadCallback: RewardedAdLoadCallback(
              onAdLoaded: (ad) => _r = ad,
              onAdFailedToLoad: (e) => AdCore.instance.scheduleRetry(format, placement, e)));
    }
  }

  @override
  Future<bool> show({void Function(int, String)? onReward}) async {
    if (!isReady) return false;
    _showing = true;
    final i = _i, r = _r;
    if (i != null) {
      i.fullScreenContentCallback = _onClose(i);
      await i.show();
    } else if (r != null) {
      r.fullScreenContentCallback = _onClose(r);
      await r.show(
          onUserEarnedReward: (_, reward) =>
              onReward?.call(reward.amount.toInt(), reward.type));
    }
    return true;
  }

  FullScreenContentCallback<T> _onClose<T extends Ad>(T ad) =>
      FullScreenContentCallback<T>(
        onAdDismissedFullScreenContent: (_) {
          _showing = false;
          dispose();
        },
        onAdFailedToShowFullScreenContent: (_, __) {
          _showing = false;
          dispose();
        },
      );

  @override
  void dispose() {
    _i?.dispose();
    _r?.dispose();
    _i = null;
    _r = null;
  }
}
