// AdMob interstitial, rewarded and app open. Each shows its own object, and the
// reward callback exists only on the rewarded path.
import 'package:flutter/widgets.dart';
import 'package:google_mobile_ads/google_mobile_ads.dart';
import '../ad_core.dart';
import 'mobile_ads.dart';

class MobileFullScreen with NonWidgetAd implements AdHandle {
  MobileFullScreen(this.placement, this.format);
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
    final id = mobileUnitId(format, placement);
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
