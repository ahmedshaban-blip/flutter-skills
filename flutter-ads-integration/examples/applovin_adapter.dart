// AppLovin MAX behind the core. Only this file imports the plugin.
// MAX is a mediator: the app integrates MAX, and the networks MAX aggregates are
// adapters in the MAX dashboard, not Dart code. It needs no AdMob account.
// Prefixed: this package exports its own AdFormat, which collides with the core's.
import 'package:applovin_max/applovin_max.dart' as max;
import 'package:flutter/foundation.dart';
import 'package:flutter/widgets.dart';
import '../ad_core.dart';

/// The SDK key from Account, General, Keys in the MAX dashboard.
const String appLovinSdkKey = String.fromEnvironment('APPLOVIN_SDK_KEY');

class AppLovinAdapter implements AdNetworkAdapter {
  @override
  String get id => 'applovin';

  /// MREC is a banner variant, not a native format, and this plugin has no app
  /// open format.
  @override
  Set<AdFormat> get supportedFormats =>
      const {AdFormat.banner, AdFormat.interstitial, AdFormat.rewarded};
  @override
  Future<void> initialize() async {
    await max.AppLovinMAX.initialize(appLovinSdkKey);
    _MaxFullScreen.listeners();
  }
  @override
  AdHandle create(AdFormat format, {required String placement}) =>
      format == AdFormat.banner
          ? _MaxBanner(placement)
          : _MaxFullScreen(placement, format);
}

/// MAX ad unit IDs, keyed '<format>:<placement>' in the core's map.
String _unitId(AdFormat format, String placement) =>
    PRODUCTION_IDS['${format.name}:$placement']!;
/// A MAX banner is a platform view that loads when it mounts, so ready means
/// requested, exactly as the Unity banner does.
class _MaxBanner implements AdHandle {
  _MaxBanner(this.placement);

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
  Widget build(BuildContext context) => max.MaxAdView(
        adUnitId: _unitId(AdFormat.banner, placement),
        adFormat: max.AdFormat.banner,
        listener: max.AdViewAdListener(
          onAdLoadFailedCallback: (id, error) {
            debugPrint('[max] banner $id failed: ${error.message}');
            AdCore.instance.scheduleRetry(AdFormat.banner, placement);
          },
        ),
      );
  @override
  void dispose() => _requested = false;
}

/// MAX keeps one listener per format for the whole app, so the adapter routes a
/// callback to the handle whose ad unit it names.
class _MaxFullScreen with NonWidgetAd implements AdHandle {
  _MaxFullScreen(this.placement, this.format) {
    _byUnit[_unitId(format, placement)] = this;
  }

  static final Map<String, _MaxFullScreen> _byUnit = {};

  final String placement;
  @override
  final AdFormat format;
  bool _ready = false;
  void Function(int, String)? _onReward;

  static void listeners() {
    max.AppLovinMAX.setInterstitialListener(max.InterstitialListener(
      onAdLoadedCallback: (ad) => _of(ad).markReady(),
      onAdLoadFailedCallback: (id, error) => _ofUnit(id)?.failed(error.message),
      onAdHiddenCallback: (ad) => _of(ad).closed(),
      onAdDisplayFailedCallback: (ad, error) => _of(ad).failed(error.message),
    ));
    max.AppLovinMAX.setRewardedAdListener(max.RewardedAdListener(
      onAdLoadedCallback: (ad) => _of(ad).markReady(),
      onAdLoadFailedCallback: (id, error) => _ofUnit(id)?.failed(error.message),
      onAdHiddenCallback: (ad) => _of(ad).closed(),
      onAdDisplayFailedCallback: (ad, error) => _of(ad).failed(error.message),
      onAdReceivedRewardCallback: (ad, reward) => _of(ad).reward(),
    ));
  }

  static _MaxFullScreen _of(dynamic ad) => _ofUnit(ad.adUnitId)!;

  static _MaxFullScreen? _ofUnit(String id) => _byUnit[id];

  void markReady() => _ready = true;

  void failed(String message) {
    debugPrint('[max] $format $placement: $message');
    _ready = false;
    AdCore.instance.scheduleRetry(format, placement);
  }

  void closed() {
    _ready = false;
    load();
  }

  void reward() {
    _onReward?.call(1, 'applovin');
    _onReward = null;
  }
  @override
  bool get isReady => _ready;
  @override
  Future<void> load() async {
    final id = _unitId(format, placement);
    if (format == AdFormat.rewarded) {
      max.AppLovinMAX.loadRewardedAd(id);
    } else {
      max.AppLovinMAX.loadInterstitial(id);
    }
  }
  @override
  Future<bool> show({void Function(int, String)? onReward}) async {
    final id = _unitId(format, placement);
    final ready = format == AdFormat.rewarded
        ? await max.AppLovinMAX.isRewardedAdReady(id)
        : await max.AppLovinMAX.isInterstitialReady(id);
    if (ready != true) return false;
    _onReward = onReward;
    if (format == AdFormat.rewarded) {
      max.AppLovinMAX.showRewardedAd(id);
    } else {
      max.AppLovinMAX.showInterstitial(id);
    }
    return true;
  }
  @override
  void dispose() {
    _ready = false;
    _byUnit.remove(_unitId(format, placement));
  }
}
