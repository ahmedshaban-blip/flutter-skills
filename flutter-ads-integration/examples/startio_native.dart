// Start.io native: a loaded asset set painted by StartAppNative, which owns the
// click handling. The layout is ours, so the box has a fixed height.
import 'package:flutter/foundation.dart';
import 'package:flutter/widgets.dart';
import 'package:startapp_sdk/startapp.dart';
import '../ad_core.dart';

class StartIoNative implements AdHandle {
  StartIoNative(this.sdk, this.placement);
  final StartAppSdk sdk;
  final String placement;
  StartAppNativeAd? _ad;

  @override
  AdFormat get format => AdFormat.native;

  @override
  bool get isReady => _ad != null;

  @override
  Future<void> load() async {
    if (_ad != null) return;
    try {
      _ad = await sdk.loadNativeAd(
        onAdImpression: () => debugPrint('[startio] native impression'),
        onAdClicked: () => debugPrint('[startio] native clicked'),
      );
    } on StartAppException catch (e) {
      debugPrint('[startio] native failed: ${e.message}');
      AdCore.instance.scheduleRetry(AdFormat.native, placement);
    }
  }

  @override
  Future<bool> show({void Function(int, String)? onReward}) async => isReady;

  @override
  Widget build(BuildContext context) {
    final ad = _ad;
    if (ad == null) return const SizedBox.shrink();
    return StartAppNative(
      ad,
      (context, setState, nativeAd) => Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(nativeAd.title ?? ''),
          Text(nativeAd.description ?? ''),
          Text(nativeAd.callToAction ?? ''),
        ],
      ),
      height: 280,
    );
  }

  @override
  void dispose() {
    _ad?.dispose();
    _ad = null;
  }
}
