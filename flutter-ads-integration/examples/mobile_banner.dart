// AdMob banner. Only the mobile_*.dart files import the SDK.
import 'package:flutter/widgets.dart';
import 'package:google_mobile_ads/google_mobile_ads.dart';
import '../ad_core.dart';
import 'mobile_ads.dart';

class MobileBanner implements AdHandle {
  MobileBanner(this.placement);
  final String placement;
  BannerAd? _ad;
  bool _ready = false;

  @override
  AdFormat get format => AdFormat.banner;

  @override
  bool get isReady => _ready;

  @override
  Future<void> load() async {
    _ad?.dispose();
    final ad = BannerAd(
      adUnitId: mobileUnitId(AdFormat.banner, placement),
      size: AdSize.banner,
      request: const AdRequest(),
      listener: BannerAdListener(
        onAdLoaded: (_) => _ready = true,
        onAdFailedToLoad: (ad, e) =>
            AdCore.instance.scheduleRetry(AdFormat.banner, placement, e),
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
    final h = ad.size.height.toDouble(); // a zero-height box draws nothing
    return SizedBox(height: h > 0 ? h : kAdMinBoxHeight, child: AdWidget(ad: ad));
  }

  @override
  void dispose() {
    _ad?.dispose();
    _ad = null;
    _ready = false;
  }
}
