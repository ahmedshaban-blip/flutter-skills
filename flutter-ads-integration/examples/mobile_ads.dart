// The one mobile example: AdMob behind the core. Only this file imports the SDK.
import 'package:flutter/foundation.dart';
import 'package:flutter/widgets.dart';
import 'package:google_mobile_ads/google_mobile_ads.dart';
import '../ad_core.dart';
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
        AdFormat.banner => _BannerHandle(placement),
        AdFormat.native => _NativeHandle(placement),
        _ => _FullScreenHandle(placement, format),
      };
}
const Map<AdFormat, String> _testIds = {
  AdFormat.banner: 'ca-app-pub-3940256099942544/9214589741',
  AdFormat.interstitial: 'ca-app-pub-3940256099942544/1033173712',
  AdFormat.rewarded: 'ca-app-pub-3940256099942544/5224354917',
  AdFormat.native: 'ca-app-pub-3940256099942544/2247696110',
  AdFormat.appOpen: 'ca-app-pub-3940256099942544/9257395921',
};
String _unitId(AdFormat format, String placement) =>
    (kDebugMode ? _testIds[format] : null) ??
    PRODUCTION_IDS['${format.name}:$placement']!;

/// The factory registered natively for native ads, in MainActivity on Android
/// and in AppDelegate on iOS. `platform-setup.md` has both registrations.
const String nativeAdFactoryId = 'adCoreNative';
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
  void dispose() { _ad?.dispose(); _ad = null; _ready = false; }
}

/// Native is a platform view: the factory paints the assets, and the box the
/// screen gives it decides the height. No show call, like the banner.
class _NativeHandle implements AdHandle {
  _NativeHandle(this.placement);
  final String placement;
  NativeAd? _ad;
  bool _ready = false;
  @override
  AdFormat get format => AdFormat.native;
  @override
  bool get isReady => _ready;
  @override
  Future<void> load() async {
    _ad?.dispose();
    _ready = false;
    final ad = NativeAd(
      adUnitId: _unitId(AdFormat.native, placement),
      factoryId: nativeAdFactoryId,
      request: const AdRequest(),
      listener: NativeAdListener(
        onAdLoaded: (_) => _ready = true,
        onAdFailedToLoad: (ad, e) =>
            AdCore.instance.scheduleRetry(AdFormat.native, placement, e),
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
    return AdWidget(ad: ad);
  }
  @override
  void dispose() { _ad?.dispose(); _ad = null; _ready = false; }
}
/// The three full-screen formats share a lifecycle; each shows its own object.
class _FullScreenHandle with NonWidgetAd implements AdHandle {
  _FullScreenHandle(this.placement, this.format);
  final String placement;
  @override
  final AdFormat format;
  InterstitialAd? _i;
  RewardedAd? _r;
  AppOpenAd? _o;
  DateTime? _loadedAt;
  bool _showing = false;
  @override
  bool get isReady {
    if (_showing) return false;
    if (format != AdFormat.appOpen) return _i != null || _r != null;
    final at = _loadedAt;
    return _o != null && at != null && DateTime.now().difference(at).inHours < 4;
  }
  @override
  Future<void> load() async {
    final id = _unitId(format, placement);
    void retry(Object e) => AdCore.instance.scheduleRetry(format, placement, e);
    if (format == AdFormat.interstitial) {
      await InterstitialAd.load(adUnitId: id, request: const AdRequest(),
          adLoadCallback: InterstitialAdLoadCallback(
              onAdLoaded: (ad) => _i = ad, onAdFailedToLoad: retry));
    } else if (format == AdFormat.rewarded) {
      await RewardedAd.load(adUnitId: id, request: const AdRequest(),
          rewardedAdLoadCallback: RewardedAdLoadCallback(
              onAdLoaded: (ad) => _r = ad, onAdFailedToLoad: retry));
    } else {
      await AppOpenAd.load(adUnitId: id, request: const AdRequest(),
          adLoadCallback: AppOpenAdLoadCallback(onAdLoaded: (ad) {
        _o = ad;
        _loadedAt = DateTime.now();
      }, onAdFailedToLoad: retry));
    }
  }
  @override
  Future<bool> show({void Function(int, String)? onReward}) async {
    if (!isReady) return false;
    _showing = true;
    final i = _i, r = _r, o = _o;
    if (i != null) {
      i.fullScreenContentCallback = _onClose(i);
      await i.show();
    } else if (r != null) {
      r.fullScreenContentCallback = _onClose(r);
      await r.show(
          onUserEarnedReward: (_, reward) =>
              onReward?.call(reward.amount.toInt(), reward.type));
    } else if (o != null) {
      o.fullScreenContentCallback = _onClose(o);
      await o.show();
    }
    return true;
  }
  FullScreenContentCallback<T> _onClose<T extends Ad>(T ad) =>
      FullScreenContentCallback<T>(
        onAdDismissedFullScreenContent: (_) => _closed(),
        onAdFailedToShowFullScreenContent: (_, __) => _closed(),
      );
  void _closed() {
    _showing = false;
    dispose();
  }
  @override
  void dispose() {
    _i?.dispose();
    _r?.dispose();
    _o?.dispose();
    _i = null;
    _r = null;
    _o = null;
    _loadedAt = null;
  }
}
/// Call once, after the first frame. The mode itself lives in the core.
void startAppOpen() {
  AppStateEventNotifier.startListening();
  AppStateEventNotifier.appStateStream.listen((state) {
    if (state == AppLifecycleState.resumed) AdCore.instance.onForeground();
  });
}
