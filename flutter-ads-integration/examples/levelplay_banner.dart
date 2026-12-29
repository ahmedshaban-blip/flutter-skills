// LevelPlay banner. A LevelPlay banner loads when its platform view is created,
// so ready means requested and the view reports the real outcome in the log.
import 'package:flutter/foundation.dart';
import 'package:flutter/widgets.dart';
import 'package:unity_levelplay_mediation/unity_levelplay_mediation.dart';
import '../ad_core.dart';
import 'levelplay_adapter.dart';

class LevelPlayBanner implements AdHandle, LevelPlayBannerAdViewListener {
  LevelPlayBanner(this.placement);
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
        adUnitId: levelPlayUnitId(AdFormat.banner, placement),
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
