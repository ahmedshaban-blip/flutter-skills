// The AppLovin MAX adapter: routing, the SDK key, and the unit lookup. MAX is a
// mediator, so the networks it aggregates are adapters in the MAX dashboard,
// not Dart code. The format files beside this one hold the per-format code, and
// they are the only ones that import the plugin. The import is prefixed: the
// package exports its own AdFormat.
import 'package:applovin_max/applovin_max.dart' as max;
import '../ad_core.dart';
import 'applovin_banner.dart';
import 'applovin_fullscreen.dart';
import 'applovin_native.dart';

const String appLovinSdkKey = String.fromEnvironment('APPLOVIN_SDK_KEY');

class AppLovinAdapter implements AdNetworkAdapter {
  @override
  String get id => 'applovin';

  /// MREC is a banner size here, not a format of its own. MAX has the other
  /// four: native through MaxNativeAdView, app open through its own ad object.
  @override
  Set<AdFormat> get supportedFormats => const {
        AdFormat.banner,
        AdFormat.interstitial,
        AdFormat.rewarded,
        AdFormat.native,
        AdFormat.appOpen,
      };

  @override
  Future<void> initialize() async {
    await max.AppLovinMAX.initialize(appLovinSdkKey);
    MaxFullScreen.listeners();
  }

  @override
  AdHandle create(AdFormat format, {required String placement}) =>
      switch (format) {
        AdFormat.banner => MaxBanner(placement),
        AdFormat.native => MaxNative(placement),
        _ => MaxFullScreen(placement, format),
      };
}

/// MAX takes one ad unit id per format, and a missing one throws here rather
/// than sending a request with an empty string.
String maxUnitId(AdFormat format, String placement) =>
    PRODUCTION_IDS['${format.name}:$placement']!;

/// Every callback on a MAX listener is required, so the unused ones get this.
void maxNoop(max.MaxAd ad) {}
