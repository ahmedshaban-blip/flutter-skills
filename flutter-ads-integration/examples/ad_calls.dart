// ad_calls.dart - one method per format, on top of AdCore. Copy to
// lib/ads/ad_calls.dart. The call site never guesses which one to use.
import 'ad_core.dart';

extension AdFormats on AdCore {
  Future<void> loadBanner(String p) => load(AdFormat.banner, p);
  bool isBannerReady(String p) => isReady(AdFormat.banner, p);

  Future<void> loadInterstitial(String p) => load(AdFormat.interstitial, p);
  bool isInterstitialReady(String p) => isReady(AdFormat.interstitial, p);
  Future<bool> showInterstitial(String p) => show(AdFormat.interstitial, p);

  Future<void> loadRewarded(String p) => load(AdFormat.rewarded, p);
  bool isRewardedReady(String p) => isReady(AdFormat.rewarded, p);
  Future<bool> showRewarded(String p,
          {void Function(int amount, String type)? onReward}) =>
      show(AdFormat.rewarded, p, onReward: onReward);

  Future<void> loadNative(String p) => load(AdFormat.native, p);
  bool isNativeReady(String p) => isReady(AdFormat.native, p);

  Future<void> loadAppOpen() => load(AdFormat.appOpen, 'app');
  bool isAppOpenReady() => isReady(AdFormat.appOpen, 'app');
  Future<bool> showAppOpen() => show(AdFormat.appOpen, 'app');
}
