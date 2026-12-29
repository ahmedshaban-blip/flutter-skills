// ad_core.dart - the network-agnostic core. Copy to lib/ads/ad_core.dart.
//
// Screens talk to AdCore only. No screen imports an ad network package.
// One adapter is registered at startup: AdMobAdapter here, another network later.
import 'package:flutter/foundation.dart';
import 'package:flutter/widgets.dart';
enum AdFormat { banner, interstitial, rewarded, native, appOpen }

enum AppOpenMode { coldStartOnly, alsoOnResume }

/// Set from the interview. Cold start only unless he asked for resume too.
const AppOpenMode appOpenMode = AppOpenMode.coldStartOnly;

/// Production unit IDs from the interview, keyed '<format>:<placement>'.
/// A missing key throws in release, so a placeholder cannot ship by accident.
const Map<String, String> PRODUCTION_IDS = {};
/// One loaded ad, whatever network made it.
abstract class AdHandle {
  AdFormat get format;
  bool get isReady;
  Future<void> load();
  /// Returns true only when the ad actually showed. A false means the caller
  /// runs its action immediately.
  Future<bool> show({void Function(int amount, String type)? onReward});

  /// The widget for a format that renders inline, an empty box otherwise.
  Widget build(BuildContext context);
  void dispose();
}

/// For formats that are not widgets: interstitial, rewarded, app open.
mixin NonWidgetAd implements AdHandle {
  @override
  Widget build(BuildContext context) => const SizedBox.shrink();
}
/// One file per network implements this. Nothing else implements it.
abstract class AdNetworkAdapter {
  String get id;
  Set<AdFormat> get supportedFormats;
  Future<void> initialize();
  AdHandle create(AdFormat format, {required String placement});
}
class AdCore {
  AdCore._();
  static final AdCore instance = AdCore._();
  AdNetworkAdapter? _adapter;
  bool _initialized = false;
  bool _consentAllowsAds = false;
  bool _premium = false;
  final Map<String, AdHandle> _handles = {};
  void use(AdNetworkAdapter adapter) => _adapter = adapter;
  /// Called once by the consent step, after UMP says ads may be requested.
  void allowAds(bool allowed) => _consentAllowsAds = allowed;
  void setPremium(bool value) {
    _premium = value;
    if (value) disposeAll();
  }
  bool get adsAllowed =>
      _consentAllowsAds && !_premium && _adapter != null;
  /// The single place the SDK is initialized. Never called twice.
  Future<void> initializeAds() async {
    if (_initialized || !adsAllowed) return;
    await _adapter!.initialize();
    _initialized = true;
    for (final format in const [AdFormat.interstitial, AdFormat.rewarded]) {
      await load(format, 'default');
    }
  }
  AdHandle? handle(AdFormat format, String placement) =>
      _handles['${format.name}:$placement'];
  Future<void> load(AdFormat format, String placement) async {
    if (!adsAllowed) return;
    final key = '${format.name}:$placement';
    final existing = _handles[key];
    if (existing != null && existing.isReady) return;
    final handle = _adapter!.create(format, placement: placement);
    _handles[key] = handle;
    await handle.load();
  }
  bool isReady(AdFormat format, String placement) =>
      _handles['${format.name}:$placement']?.isReady ?? false;
  Future<bool> show(AdFormat format, String placement,
      {void Function(int amount, String type)? onReward}) async {
    if (!adsAllowed) return false;
    final handle = _handles['${format.name}:$placement'];
    if (handle == null || !handle.isReady) {
      load(format, placement);
      return false;
    }
    final shown = await handle.show(onReward: onReward);
    load(format, placement);
    return shown;
  }
  // One method per format. The call site never guesses which one to use.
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
  final Map<String, int> _attempts = {};
  /// The core owns retry and backoff, so every adapter gets the same policy.
  /// 1s, then 2, then 4, then stop for this placement in this session.
  void scheduleRetry(AdFormat format, String placement, [Object? error]) {
    final key = '${format.name}:$placement';
    if (kDebugMode && error != null) debugPrint('[ads] $key failed: $error');
    final count = _attempts[key] ?? 0;
    if (count >= 3) return;
    _attempts[key] = count + 1;
    Future<void>.delayed(Duration(seconds: 1 << count), () => load(format, placement));
  }
  bool _shownThisLaunch = false;

  /// Called from the platform's foreground listener. The mode decides here, so
  /// a resume listener that always shows cannot happen by accident.
  Future<void> onForeground() async {
    final mayShow =
        appOpenMode == AppOpenMode.alsoOnResume || !_shownThisLaunch;
    if (!mayShow) return;
    final shown = await showAppOpen();
    if (shown) _shownThisLaunch = true;
    if (!shown) loadAppOpen();
  }

  /// What a screen puts in its tree. No screen imports an ad package.
  Widget slot(BuildContext context, AdFormat format, String placement) {
    final handle = _handles['${format.name}:$placement'];
    if (handle == null || !handle.isReady) return const SizedBox.shrink();
    return handle.build(context);
  }

  void disposeAll() {
    for (final handle in _handles.values) {
      handle.dispose();
    }
    _handles.clear();
    _attempts.clear();
    if (kDebugMode) debugPrint('[AdCore] all handles disposed');
  }
}
