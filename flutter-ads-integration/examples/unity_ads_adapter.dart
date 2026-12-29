// Unity Ads behind the core. Only this file imports the plugin.
import 'dart:async';
import 'package:flutter/foundation.dart';
import 'package:flutter/widgets.dart';
import 'package:unity_ads_plugin/unity_ads_plugin.dart';
import '../ad_core.dart';

/// The Game ID from the Unity Ads dashboard, one per platform, passed at build
/// time. A missing value stops the plan; it is never defaulted here.
const String unityGameId = String.fromEnvironment('UNITY_GAME_ID');

class UnityAdsAdapter implements AdNetworkAdapter {
  @override
  String get id => 'unity';

  @override
  Set<AdFormat> get supportedFormats =>
      const {AdFormat.banner, AdFormat.interstitial, AdFormat.rewarded};

  @override
  Future<void> initialize() async {
    final done = Completer<void>();
    UnityAds.init(
      gameId: unityGameId,
      testMode: kDebugMode,
      onComplete: () => done.complete(),
      onFailed: (error, message) {
        debugPrint('[unity] init failed: $error $message');
        done.complete();
      },
    );
    await done.future;
  }

  @override
  AdHandle create(AdFormat format, {required String placement}) =>
      format == AdFormat.banner
          ? _UnityBanner(placement)
          : _UnityVideo(placement, format);
}

/// Unity placement IDs, keyed `<format>:<placement>` in the core's map.
String _placementId(AdFormat format, String placement) =>
    PRODUCTION_IDS['${format.name}:$placement']!;

/// Unity keeps its own consent flag per regulation. Call this from the consent
/// step, before initialize, with the value UMP settled on.
Future<void> applyUnityConsent(bool hasConsent) async {
  await UnityAds.setPrivacyConsent(PrivacyConsentType.gdpr, hasConsent);
  await UnityAds.setPrivacyConsent(PrivacyConsentType.ccpa, hasConsent);
}

/// A Unity banner loads when its widget mounts, so this handle reports ready
/// once the core has asked for it and the widget reports the real outcome in
/// the log. It is the one place isReady means "requested", and the walkthrough
/// says so.
class _UnityBanner implements AdHandle {
  _UnityBanner(this.placement);

  final String placement;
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
  Widget build(BuildContext context) {
    final id = _placementId(AdFormat.banner, placement);
    return UnityBannerAd(
      placementId: id,
      onLoad: (p) => debugPrint('[unity] banner loaded $p'),
      onFailed: (p, error, message) {
        debugPrint('[unity] banner $p failed: $error $message');
        AdCore.instance.scheduleRetry(AdFormat.banner, placement, message);
      },
    );
  }

  @override
  void dispose() => _requested = false;
}

/// Interstitial and rewarded video share Unity's one video call. The reward is
/// granted on completion, never on a skip, and only for the rewarded format.
class _UnityVideo with NonWidgetAd implements AdHandle {
  _UnityVideo(this.placement, this.format);

  final String placement;
  @override
  final AdFormat format;
  bool _ready = false;
  bool _showing = false;

  @override
  bool get isReady => _ready && !_showing;

  @override
  Future<void> load() async {
    final id = _placementId(format, placement);
    UnityAds.load(
      placementId: id,
      onComplete: (p) {
        _ready = true;
        debugPrint('[unity] $format loaded $p');
      },
      onFailed: (p, error, message) {
        _ready = false;
        debugPrint('[unity] $format $p failed: $error $message');
        AdCore.instance.scheduleRetry(format, placement, message);
      },
    );
  }

  @override
  Future<bool> show({void Function(int, String)? onReward}) async {
    if (!isReady) return false;
    _showing = true;
    _ready = false;
    final id = _placementId(format, placement);
    var completed = false;
    UnityAds.showVideoAd(
      placementId: id,
      onComplete: (p) {
        completed = true;
        if (format == AdFormat.rewarded) onReward?.call(1, 'unity');
        debugPrint('[unity] $format $p completed');
      },
      onSkipped: (p) => debugPrint('[unity] $format $p skipped, no reward'),
      onFailed: (p, error, message) {
        debugPrint('[unity] $format $p show failed: $error $message');
        AdCore.instance.scheduleRetry(format, placement, message);
      },
    );
    _showing = false;
    if (!completed) AdCore.instance.scheduleRetry(format, placement);
    return true;
  }

  @override
  void dispose() => _ready = false;
}
