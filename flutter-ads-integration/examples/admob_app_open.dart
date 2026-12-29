// App open ads. Copy to lib/ads/adapters/admob_app_open.dart.
//
// App open is the one format that reacts to the app lifecycle, so it has its own
// file. The mode is the interview answer: coldStartOnly, or also on resume.

import 'package:flutter/foundation.dart';
import 'package:google_mobile_ads/google_mobile_ads.dart';
import '../ad_core.dart';

enum AppOpenMode { coldStartOnly, alsoOnResume }

/// Set from the interview. Cold start only unless he asked for resume too.
const AppOpenMode appOpenMode = AppOpenMode.coldStartOnly;

class AppOpenAdHandle with NonWidgetAd implements AdHandle {
  AppOpenAd? _ad;
  DateTime? _loadedAt;
  bool _showing = false;

  @override
  AdFormat get format => AdFormat.appOpen;
  @override
  bool get isReady =>
      !_showing &&
      _ad != null &&
      _loadedAt != null &&
      DateTime.now().difference(_loadedAt!).inHours < 4;

  @override
  Future<void> load() async {
    await AppOpenAd.load(
      adUnitId: kDebugMode
          ? 'ca-app-pub-3940256099942544/9257395921'
          : PRODUCTION_IDS['appOpen:app']!,
      request: const AdRequest(),
      adLoadCallback: AppOpenAdLoadCallback(
        onAdLoaded: (ad) {
          _ad = ad;
          _loadedAt = DateTime.now();
        },
        onAdFailedToLoad: (e) =>
            AdCore.instance.scheduleRetry(AdFormat.appOpen, 'app', e),
      ),
    );
  }

  @override
  Future<bool> show({void Function(int, String)? onReward}) async {
    if (!isReady) return false;
    _showing = true;
    _ad!.fullScreenContentCallback = FullScreenContentCallback<AppOpenAd>(
      onAdDismissedFullScreenContent: (_) => _closed(),
      onAdFailedToShowFullScreenContent: (_, __) => _closed(),
    );
    await _ad!.show();
    return true;
  }

  void _closed() {
    _showing = false;
    dispose();
  }

  @override
  void dispose() {
    _ad?.dispose();
    _ad = null;
    _loadedAt = null;
  }
}

/// Call once, after the first frame, before the first resume can happen.
void startAppOpen() {
  final lifecycle = AppOpenLifecycle(isFirstLaunch: true);
  AppStateEventNotifier.startListening();
  AppStateEventNotifier.appStateStream.listen((state) {
    if (state == AppLifecycleState.resumed) lifecycle.onForeground();
  });
}

/// Register once, after the first frame. Cold start only means the first resume
/// of a process; a later resume shows nothing unless he chose alsoOnResume.
class AppOpenLifecycle {
  AppOpenLifecycle({required this.isFirstLaunch});
  final bool isFirstLaunch;
  bool _shownForThisLaunch = false;

  Future<void> onForeground() async {
    final mayShow = isFirstLaunch
        ? !_shownForThisLaunch
        : appOpenMode == AppOpenMode.alsoOnResume;
    if (!mayShow) return;
    final shown = await AdCore.instance.showAppOpen();
    if (shown) _shownForThisLaunch = true;
    if (!shown) AdCore.instance.loadAppOpen();
  }
}
