// MAX interstitial, rewarded and app open. MAX keeps one listener per format,
// so a callback is routed to the handle that owns that ad unit.
import 'package:flutter/widgets.dart';
import 'package:applovin_max/applovin_max.dart' as max;
import '../ad_core.dart';
import 'applovin_adapter.dart';

class MaxFullScreen with NonWidgetAd implements AdHandle {
  MaxFullScreen(this.placement, this.format) {
    _byUnit[maxUnitId(format, placement)] = this;
  }

  static final Map<String, MaxFullScreen> _byUnit = {};
  final String placement;
  @override
  final AdFormat format;
  bool _ready = false;
  void Function(int, String)? _onReward;

  static void listeners() {
    max.AppLovinMAX.setInterstitialListener(max.InterstitialListener(
      onAdLoadedCallback: (ad) => _of(ad).markReady(),
      onAdLoadFailedCallback: (id, error) => _ofUnit(id)?.failed(error.message),
      onAdDisplayedCallback: maxNoop,
      onAdDisplayFailedCallback: (ad, error) => _of(ad).failed(error.message),
      onAdClickedCallback: maxNoop,
      onAdHiddenCallback: (ad) => _of(ad).closed(),
    ));
    max.AppLovinMAX.setRewardedAdListener(max.RewardedAdListener(
      onAdLoadedCallback: (ad) => _of(ad).markReady(),
      onAdLoadFailedCallback: (id, error) => _ofUnit(id)?.failed(error.message),
      onAdDisplayedCallback: maxNoop,
      onAdDisplayFailedCallback: (ad, error) => _of(ad).failed(error.message),
      onAdClickedCallback: maxNoop,
      onAdHiddenCallback: (ad) => _of(ad).closed(),
      onAdReceivedRewardCallback: (ad, reward) => _of(ad).reward(),
    ));
    max.AppLovinMAX.setAppOpenAdListener(max.AppOpenAdListener(
      onAdLoadedCallback: (ad) => _of(ad).markReady(),
      onAdLoadFailedCallback: (id, error) => _ofUnit(id)?.failed(error.message),
      onAdDisplayedCallback: maxNoop,
      onAdDisplayFailedCallback: (ad, error) => _of(ad).failed(error.message),
      onAdClickedCallback: maxNoop,
      onAdHiddenCallback: (ad) => _of(ad).closed(),
    ));
  }

  static MaxFullScreen _of(max.MaxAd ad) => _ofUnit(ad.adUnitId)!;

  static MaxFullScreen? _ofUnit(String id) => _byUnit[id];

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
    final id = maxUnitId(format, placement);
    if (format == AdFormat.rewarded) {
      max.AppLovinMAX.loadRewardedAd(id);
    } else if (format == AdFormat.appOpen) {
      max.AppLovinMAX.loadAppOpenAd(id);
    } else {
      max.AppLovinMAX.loadInterstitial(id);
    }
  }

  @override
  Future<bool> show({void Function(int, String)? onReward}) async {
    final id = maxUnitId(format, placement);
    final ready = format == AdFormat.rewarded
        ? await max.AppLovinMAX.isRewardedAdReady(id)
        : format == AdFormat.appOpen
            ? await max.AppLovinMAX.isAppOpenAdReady(id)
            : await max.AppLovinMAX.isInterstitialReady(id);
    if (ready != true) return false;
    _onReward = onReward;
    if (format == AdFormat.rewarded) {
      max.AppLovinMAX.showRewardedAd(id);
    } else if (format == AdFormat.appOpen) {
      max.AppLovinMAX.showAppOpenAd(id);
    } else {
      max.AppLovinMAX.showInterstitial(id);
    }
    return true;
  }

  @override
  void dispose() => _ready = false;
}
