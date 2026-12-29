// Start.io interstitial and rewarded video share one lifecycle: an instance
// shows once, so the handle is emptied after it hides and a fresh one loads.
// The reward is granted on the video completing, never on a dismissal.
import 'package:flutter/foundation.dart';
import 'package:startapp_sdk/startapp.dart';
import '../ad_core.dart';

class StartIoFullScreen with NonWidgetAd implements AdHandle {
  StartIoFullScreen(this.sdk, this.placement, this.format);
  final StartAppSdk sdk;
  final String placement;
  @override
  final AdFormat format;
  StartAppInterstitialAd? _i;
  StartAppRewardedVideoAd? _r;
  void Function(int, String)? _onReward;

  @override
  bool get isReady => _i != null || _r != null;

  void _clear() {
    _i?.dispose();
    _r?.dispose();
    _i = null;
    _r = null;
    _onReward = null;
  }

  @override
  Future<void> load() async {
    if (isReady) return;
    try {
      if (format == AdFormat.rewarded) {
        _r = await sdk.loadRewardedVideoAd(
          onVideoCompleted: () => _onReward?.call(1, 'startio'),
          onAdHidden: () {
            _clear();
            load();
          },
          onAdNotDisplayed: () {
            _clear();
            AdCore.instance.scheduleRetry(format, placement);
          },
        );
      } else {
        _i = await sdk.loadInterstitialAd();
      }
    } on StartAppException catch (e) {
      debugPrint('[startio] $format failed: ${e.message}');
      AdCore.instance.scheduleRetry(format, placement);
    }
  }

  @override
  Future<bool> show({void Function(int, String)? onReward}) async {
    if (!isReady) return false;
    _onReward = onReward;
    final bool shown;
    if (_r != null) {
      shown = await _r!.show();
    } else {
      final ad = _i!;
      _i = null;
      shown = await ad.show();
      ad.dispose();
      load();
    }
    return shown;
  }

  @override
  void dispose() => _clear();
}
