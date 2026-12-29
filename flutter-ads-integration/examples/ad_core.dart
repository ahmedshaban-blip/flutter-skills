// ad_core.dart - the registry, the gate, the one initialization. Copy to
// lib/ads/ad_core.dart. Screens talk to AdCore only and import no SDK.
import 'dart:async';
import 'package:flutter/foundation.dart';
import 'ad_gate.dart';
import 'ad_types.dart';

export 'ad_types.dart';

class AdCore {
  AdCore._();
  static final AdCore instance = AdCore._();

  /// Why a request is waiting, and the requests that are waiting.
  final AdGate gate = AdGate();

  AdNetworkAdapter? _adapter;
  bool _initialized = false;
  bool _consentAllowsAds = false;
  bool _premium = false;
  bool _shownThisLaunch = false;
  final Map<String, AdHandle> _handles = {};
  final Map<String, Timer> _retries = {};
  final Map<String, int> _attempts = {};

  /// What a slot listens to, so a load that lands after the first build shows.
  ValueListenable<int> get revision => gate.revision;

  bool get adsAllowed => _consentAllowsAds && !_premium && _adapter != null;

  void use(AdNetworkAdapter adapter) {
    _adapter = adapter;
    _sync();
  }

  /// Called once by the consent step, after UMP says ads may be requested.
  void allowAds(bool allowed) {
    _consentAllowsAds = allowed;
    _sync();
  }

  void setPremium(bool value) {
    _premium = value;
    if (value) disposeAll();
    _sync();
  }

  /// The gate learns the reason in one place, and opens only when all is ready.
  void _sync() => gate.shutFor(
      consent: _consentAllowsAds, premium: _premium, ready: _initialized);

  /// The single place the SDK is initialized. Never called twice.
  Future<void> initializeAds() async {
    if (_initialized || !adsAllowed) { _sync(); return; }
    await _adapter!.initialize();
    _initialized = true;
    _sync(); // opens the gate and replays every held request
    await load(AdFormat.interstitial, 'default');
    await load(AdFormat.rewarded, 'default');
  }

  String _key(AdFormat format, String placement) => '${format.name}:$placement';

  AdHandle? handle(AdFormat format, String placement) =>
      _handles[_key(format, placement)];

  Future<void> load(AdFormat format, String placement) async {
    if (!adsAllowed) {
      // Held, not dropped: this is the request a screen makes in initState.
      _sync();
      gate.hold(() => load(format, placement));
      return;
    }
    final key = _key(format, placement);
    final existing = _handles[key];
    if (existing != null && existing.isReady) return;
    final handle = _adapter!.create(format, placement: placement);
    _handles[key] = handle;
    await handle.load();
    gate.bump();
  }

  bool isReady(AdFormat format, String placement) =>
      _handles[_key(format, placement)]?.isReady ?? false;

  Future<bool> show(AdFormat format, String placement,
      {void Function(int amount, String type)? onReward}) async {
    if (!adsAllowed) {
      _sync();
      return false;
    }
    final handle = _handles[_key(format, placement)];
    if (handle == null || !handle.isReady) {
      await load(format, placement);
      return false;
    }
    final shown = await handle.show(onReward: onReward);
    if (!shown) scheduleRetry(format, placement);
    // A full-screen ad shows once, so the next trigger needs a fresh load and
    // gets one here rather than from the screen. An inline ad keeps its object.
    if (format != AdFormat.banner && format != AdFormat.native) {
      await load(format, placement);
    }
    gate.bump();
    return shown;
  }

  /// The core owns retry and backoff, so every adapter gets the same policy.
  /// 1s, then 2, then 4, then stop for this placement in this session.
  void scheduleRetry(AdFormat format, String placement, [Object? error]) {
    final key = _key(format, placement);
    if (kDebugMode && error != null) debugPrint('[ads] $key failed: $error');
    final count = _attempts[key] ?? 0;
    if (count >= 3) return;
    _attempts[key] = count + 1;
    _retries[key]?.cancel();
    _retries[key] = Timer(Duration(seconds: 1 << count), () {
      _retries.remove(key);
      load(format, placement);
    });
  }

  /// Called from the platform's foreground listener. The mode decides here, so
  /// a resume listener that always shows cannot happen by accident.
  Future<void> onForeground() async {
    if (appOpenMode == AppOpenMode.coldStartOnly && _shownThisLaunch) return;
    final shown = await show(AdFormat.appOpen, 'app');
    if (shown) _shownThisLaunch = true;
    if (!shown) load(AdFormat.appOpen, 'app');
  }

  /// Disposes every handle and cancels every pending retry, so a screen that
  /// goes away leaves no timer holding a dead handle.
  void disposeAll() {
    for (final timer in _retries.values) {
      timer.cancel();
    }
    for (final handle in _handles.values) {
      handle.dispose();
    }
    _retries.clear();
    _handles.clear();
    _attempts.clear();
    gate.clear();
    if (kDebugMode) debugPrint('[AdCore] all handles disposed');
  }
}
