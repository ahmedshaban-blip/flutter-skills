// MAX native: a platform view over asset views, loaded from the view itself
// once it exists. The screen decides the height it gives the box.
import 'package:flutter/widgets.dart';
import 'package:applovin_max/applovin_max.dart' as max;
import '../ad_core.dart';
import 'applovin_adapter.dart';

class MaxNative implements AdHandle {
  MaxNative(this.placement);
  final String placement;
  final max.MaxNativeAdViewController _controller =
      max.MaxNativeAdViewController();
  bool _requested = false;
  bool _ready = false;

  @override
  AdFormat get format => AdFormat.native;

  @override
  bool get isReady => _ready;

  @override
  Future<void> load() async {
    _ready = false;
    _requested = true;
  }

  @override
  Future<bool> show({void Function(int, String)? onReward}) async => _ready;

  @override
  Widget build(BuildContext context) {
    if (_requested) {
      _requested = false;
      WidgetsBinding.instance.addPostFrameCallback((_) => _controller.loadAd());
    }
    return max.MaxNativeAdView(
      adUnitId: maxUnitId(AdFormat.native, placement),
      controller: _controller,
      height: 250,
      listener: max.NativeAdListener(
        onAdLoadedCallback: (ad) => _ready = true,
        onAdLoadFailedCallback: (id, error) {
          debugPrint('[max] native $id failed: ${error.message}');
          AdCore.instance.scheduleRetry(AdFormat.native, placement);
        },
        onAdClickedCallback: maxNoop,
      ),
      child: const Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          max.MaxNativeAdTitleView(),
          max.MaxNativeAdBodyView(),
          max.MaxNativeAdCallToActionView(),
        ],
      ),
    );
  }

  @override
  void dispose() => _ready = false;
}
