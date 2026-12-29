// AdMob native. The factory that paints the assets is registered in native
// code, not here: platform-setup.md has both registrations.
import 'package:flutter/widgets.dart';
import 'package:google_mobile_ads/google_mobile_ads.dart';
import '../ad_core.dart';
import 'mobile_ads.dart';

/// The factory id registered in MainActivity on Android and in AppDelegate on
/// iOS. It must match the string those files register.
const String nativeAdFactoryId = 'adCoreNative';

class MobileNative implements AdHandle {
  MobileNative(this.placement);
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
      adUnitId: mobileUnitId(AdFormat.native, placement),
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
    return SizedBox(height: kAdMinBoxHeight * 5, child: AdWidget(ad: ad));
  }

  @override
  void dispose() {
    _ad?.dispose();
    _ad = null;
    _ready = false;
  }
}
