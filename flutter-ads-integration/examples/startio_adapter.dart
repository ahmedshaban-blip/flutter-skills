// Start.io behind the core. Only this file imports the plugin.
//
// startapp_sdk is a third-party package published by start.io, and its last
// release was two years ago. The skill labels it that way everywhere. The app ID
// is the whole integration: Start.io has no per-placement IDs, and the format is
// chosen in code.
import 'package:flutter/foundation.dart';
import 'package:flutter/widgets.dart';
import 'package:startapp_sdk/startapp.dart';
import '../ad_core.dart';

class StartIoAdapter implements AdNetworkAdapter {
  final StartAppSdk _sdk = StartAppSdk();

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
  Future<void> initialize() async => _sdk.setTestAdsEnabled(kDebugMode);

  @override
  AdHandle create(AdFormat format, {required String placement}) =>
      switch (format) {
        AdFormat.banner => _StartIoBanner(_sdk, placement),
        AdFormat.native => _StartIoNative(_sdk, placement),
        _ => _StartIoFullScreen(_sdk, placement, format),
      };
}

/// One banner instance per app is the documented shape, so the handle keeps it
/// and loads only once.
class _StartIoBanner implements AdHandle {
  _StartIoBanner(this.sdk, this.placement);
  final StartAppSdk sdk;
  final String placement;
  StartAppBannerAd? _ad;

  @override
  AdFormat get format => AdFormat.banner;

  @override
  bool get isReady => _ad != null;

  @override
  Future<void> load() async {
    if (_ad != null) return;
    try {
      _ad = await sdk.loadBannerAd(StartAppBannerType.BANNER);
    } on StartAppException catch (e) {
      debugPrint('[startio] banner failed: ${e.message}');
      AdCore.instance.scheduleRetry(AdFormat.banner, placement);
    }
  }

  @override
  Future<bool> show({void Function(int, String)? onReward}) async => isReady;

  @override
  Widget build(BuildContext context) {
    final ad = _ad;
    return ad == null ? const SizedBox.shrink() : StartAppBanner(ad);
  }

  @override
  void dispose() {
    _ad?.dispose();
    _ad = null;
  }
}

/// Native is a loaded asset set painted by StartAppNative, which owns the
/// click handling. The layout is ours, so the box has a fixed height.
class _StartIoNative implements AdHandle {
  _StartIoNative(this.sdk, this.placement);
  final StartAppSdk sdk;
  final String placement;
  StartAppNativeAd? _ad;

  @override
  AdFormat get format => AdFormat.native;

  @override
  bool get isReady => _ad != null;

  @override
  Future<void> load() async {
    if (_ad != null) return;
    try {
      _ad = await sdk.loadNativeAd(
        onAdImpression: () => debugPrint('[startio] native impression'),
        onAdClicked: () => debugPrint('[startio] native clicked'),
      );
    } on StartAppException catch (e) {
      debugPrint('[startio] native failed: ${e.message}');
      AdCore.instance.scheduleRetry(AdFormat.native, placement);
    }
  }

  @override
  Future<bool> show({void Function(int, String)? onReward}) async => isReady;

  @override
  Widget build(BuildContext context) {
    final ad = _ad;
    if (ad == null) return const SizedBox.shrink();
    return StartAppNative(
      ad,
      (context, setState, nativeAd) => Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(nativeAd.title ?? ''),
          Text(nativeAd.description ?? ''),
          Text(nativeAd.callToAction ?? ''),
        ],
      ),
      height: 280,
    );
  }

  @override
  void dispose() {
    _ad?.dispose();
    _ad = null;
  }
}

/// Interstitial and rewarded video share one lifecycle: a Start.io instance
/// shows once, so the handle is emptied after it hides and a fresh one loads.
/// The reward is granted on the video completing, never on a dismissal.
class _StartIoFullScreen with NonWidgetAd implements AdHandle {
  _StartIoFullScreen(this.sdk, this.placement, this.format);
  final StartAppSdk sdk;
  final String placement;
  @override
  final AdFormat format;
  StartAppInterstitialAd? _i;
  StartAppRewardedVideoAd? _r;
  void Function(int, String)? _onReward;

  @override
  bool get isReady => _i != null || _r != null;

  void _clear() {
    _i?.dispose();
    _r?.dispose();
    _i = null;
    _r = null;
    _onReward = null;
  }

  @override
  Future<void> load() async {
    if (isReady) return;
    try {
      if (format == AdFormat.rewarded) {
        _r = await sdk.loadRewardedVideoAd(
          onVideoCompleted: () => _onReward?.call(1, 'startio'),
          onAdHidden: () {
            _clear();
            load();
          },
          onAdNotDisplayed: () {
            _clear();
            AdCore.instance.scheduleRetry(format, placement);
          },
        );
      } else {
        _i = await sdk.loadInterstitialAd();
      }
    } on StartAppException catch (e) {
      debugPrint('[startio] $format failed: ${e.message}');
      AdCore.instance.scheduleRetry(format, placement);
    }
  }

  @override
  Future<bool> show({void Function(int, String)? onReward}) async {
    if (!isReady) return false;
    _onReward = onReward;
    final bool shown;
    if (_r != null) {
      shown = await _r!.show();
    } else {
      final ad = _i!;
      _i = null;
      shown = await ad.show();
      ad.dispose();
      load();
    }
    return shown;
  }

  @override
  void dispose() => _clear();
}
