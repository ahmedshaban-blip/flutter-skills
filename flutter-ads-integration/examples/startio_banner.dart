// Start.io banner. One instance per app is the documented shape, so the handle
// keeps it and loads only once.
import 'package:flutter/foundation.dart';
import 'package:flutter/widgets.dart';
import 'package:startapp_sdk/startapp.dart';
import '../ad_core.dart';

class StartIoBanner implements AdHandle {
  StartIoBanner(this.sdk, this.placement);
  final StartAppSdk sdk;
  final String placement;
  StartAppBannerAd? _ad;

  @override
  AdFormat get format => AdFormat.banner;

  @override
  bool get isReady => _ad != null;

  @override
  Future<void> load() async {
    if (_ad != null) return;
    try {
      _ad = await sdk.loadBannerAd(StartAppBannerType.BANNER);
    } on StartAppException catch (e) {
      debugPrint('[startio] banner failed: ${e.message}');
      AdCore.instance.scheduleRetry(AdFormat.banner, placement);
    }
  }

  @override
  Future<bool> show({void Function(int, String)? onReward}) async => isReady;

  @override
  Widget build(BuildContext context) {
    final ad = _ad;
    return ad == null ? const SizedBox.shrink() : StartAppBanner(ad);
  }

  @override
  void dispose() {
    _ad?.dispose();
    _ad = null;
  }
}
