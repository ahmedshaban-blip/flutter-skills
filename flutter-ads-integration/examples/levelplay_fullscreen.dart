// LevelPlay interstitial and rewarded are separate ad objects with one shape.
// The reward is granted on the rewarded callback, never on a close.
import 'package:flutter/foundation.dart';
import 'package:unity_levelplay_mediation/unity_levelplay_mediation.dart';
import '../ad_core.dart';
import 'levelplay_adapter.dart';

class LevelPlayFullScreen with NonWidgetAd
    implements AdHandle, LevelPlayInterstitialAdListener, LevelPlayRewardedAdListener {
  LevelPlayFullScreen(this.placement, this.format) {
    if (format == AdFormat.rewarded) {
      _r = LevelPlayRewardedAd(adUnitId: levelPlayUnitId(format, placement))
        ..setListener(this);
    } else {
      _i = LevelPlayInterstitialAd(adUnitId: levelPlayUnitId(format, placement))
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
  void onAdClicked(LevelPlayAdInfo adInfo) {}

  @override
  void onAdDisplayFailed(LevelPlayAdError error, LevelPlayAdInfo adInfo) {
    _ready = false;
  }

  @override
  void onAdClosed(LevelPlayAdInfo adInfo) {
    _ready = false;
    load();
  }

  @override
  void onAdRewarded(LevelPlayReward reward, LevelPlayAdInfo adInfo) =>
      _onReward?.call(reward.amount, reward.name);
}
