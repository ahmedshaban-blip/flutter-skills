// AppLovin MAX behind the core. Only this file imports the plugin. MAX is a
// mediator: the networks it aggregates are adapters in the MAX dashboard, not
// Dart code. The import is prefixed: this package exports its own AdFormat.
import 'package:applovin_max/applovin_max.dart' as max;
import 'package:flutter/widgets.dart';
import '../ad_core.dart';

const String appLovinSdkKey = String.fromEnvironment('APPLOVIN_SDK_KEY');

class AppLovinAdapter implements AdNetworkAdapter {
  @override
  String get id => 'applovin';

  /// MREC is a banner variant, not a native format. No app open here.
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

String _unitId(AdFormat f, String p) => PRODUCTION_IDS['${f.name}:$p']!;

/// Every callback on a MAX listener is required, so the unused ones get this.
void _noop(max.MaxAd ad) {}

/// A MAX banner loads when its widget mounts, so ready means requested.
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
          onAdLoadedCallback: (ad) => debugPrint('[max] banner ${ad.adUnitId}'),
          onAdLoadFailedCallback: (id, error) {
            debugPrint('[max] banner $id failed: ${error.message}');
            AdCore.instance.scheduleRetry(AdFormat.banner, placement);
          },
          onAdClickedCallback: _noop,
          onAdExpandedCallback: _noop,
          onAdCollapsedCallback: _noop,
        ),
      );

  @override
  void dispose() => _requested = false;
}

/// MAX keeps one listener per format, so a callback is routed by ad unit.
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
      onAdDisplayedCallback: _noop,
      onAdDisplayFailedCallback: (ad, error) => _of(ad).failed(error.message),
      onAdClickedCallback: _noop,
      onAdHiddenCallback: (ad) => _of(ad).closed(),
    ));
    max.AppLovinMAX.setRewardedAdListener(max.RewardedAdListener(
      onAdLoadedCallback: (ad) => _of(ad).markReady(),
      onAdLoadFailedCallback: (id, error) => _ofUnit(id)?.failed(error.message),
      onAdDisplayedCallback: _noop,
      onAdDisplayFailedCallback: (ad, error) => _of(ad).failed(error.message),
      onAdClickedCallback: _noop,
      onAdHiddenCallback: (ad) => _of(ad).closed(),
      onAdReceivedRewardCallback: (ad, reward) => _of(ad).reward(),
    ));
  }

  static _MaxFullScreen _of(max.MaxAd ad) => _ofUnit(ad.adUnitId)!;

  static _MaxFullScreen? _ofUnit(String id) => _byUnit[id];

  void markReady() => _ready = true;
  void failed(String message) {
    debugPrint('[max] $format $placement: $message');
    _ready = false;
    AdCore.instance.scheduleRetry(format, placement);
  }

  void closed() { _ready = false; load(); }

  void reward() { _onReward?.call(1, 'applovin'); _onReward = null; }

  @override
  bool get isReady => _ready;

  @override
  Future<void> load() async {
    final id = _unitId(format, placement);
    format == AdFormat.rewarded
        ? max.AppLovinMAX.loadRewardedAd(id)
        : max.AppLovinMAX.loadInterstitial(id);
  }

  @override
  Future<bool> show({void Function(int, String)? onReward}) async {
    final id = _unitId(format, placement);
    final ready = format == AdFormat.rewarded
        ? await max.AppLovinMAX.isRewardedAdReady(id)
        : await max.AppLovinMAX.isInterstitialReady(id);
    if (ready != true) return false;
    _onReward = onReward;
    format == AdFormat.rewarded
        ? max.AppLovinMAX.showRewardedAd(id)
        : max.AppLovinMAX.showInterstitial(id);
    return true;
  }

  @override
  void dispose() => _ready = false;
}
