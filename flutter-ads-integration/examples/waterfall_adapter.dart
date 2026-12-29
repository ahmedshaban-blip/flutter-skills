// A code-level waterfall: several direct SDKs, no mediator.
//
// Use it when he wants two networks that are not mediators (Unity Ads and
// Start.io, for example). Neither can aggregate the other, so the app's own code
// decides: try the first network, and when it has nothing, try the next.
//
// What he owns with this shape, stated in the plan: each SDK's initialization,
// each SDK's disposal, the fallback order, and both SDKs' size in the build.
// This is sequential fallback, not an auction. Real arbitration between networks
// needs a mediator, where the same networks become ad sources in AdMob or MAX.
import 'package:flutter/foundation.dart';
import 'package:flutter/widgets.dart';
import '../ad_core.dart';

class WaterfallAdapter implements AdNetworkAdapter {
  WaterfallAdapter(this.adapters);

  /// In the order he chose. The first network that has an ad wins.
  final List<AdNetworkAdapter> adapters;

  @override
  String get id => 'waterfall(${adapters.map((a) => a.id).join('>')})';

  @override
  Set<AdFormat> get supportedFormats =>
      adapters.map((a) => a.supportedFormats).reduce((a, b) => a.intersection(b));

  /// One init per network, in order, and one failure does not stop the rest.
  @override
  Future<void> initialize() async {
    for (final adapter in adapters) {
      try {
        await adapter.initialize();
      } catch (error) {
        debugPrint('[waterfall] ${adapter.id} init failed: $error');
      }
    }
  }

  @override
  AdHandle create(AdFormat format, {required String placement}) {
    final candidates = [
      for (final adapter in adapters)
        if (adapter.supportedFormats.contains(format))
          adapter.create(format, placement: placement),
    ];
    if (candidates.isEmpty) {
      throw ArgumentError('no network in this waterfall has $format');
    }
    return _WaterfallHandle(format, placement, candidates);
  }
}

/// Tries each network's handle in order: load, and when it does not fill, the
/// next one. Disposal goes to all of them, because any of them may be holding an
/// ad.
class _WaterfallHandle implements AdHandle {
  _WaterfallHandle(this.format, this.placement, this.handles);

  @override
  final AdFormat format;
  final String placement;
  final List<AdHandle> handles;
  int _current = 0;

  AdHandle? get _active => _current < handles.length ? handles[_current] : null;

  @override
  bool get isReady => _active?.isReady ?? false;

  @override
  Future<void> load() async {
    for (_current = 0; _current < handles.length; _current++) {
      final handle = handles[_current];
      try {
        await handle.load();
      } catch (error) {
        debugPrint('[waterfall] $format ${handle.runtimeType} failed: $error');
      }
      if (handle.isReady) return;
    }
    debugPrint('[waterfall] $format $placement: no network filled');
  }

  @override
  Future<bool> show({void Function(int, String)? onReward}) async {
    final handle = _active;
    if (handle == null || !handle.isReady) {
      await load();
      return false;
    }
    final shown = await handle.show(onReward: onReward);
    if (!shown) {
      _current++;
      await load();
    }
    return shown;
  }

  @override
  Widget build(BuildContext context) {
    final handle = _active;
    return handle == null ? const SizedBox.shrink() : handle.build(context);
  }

  @override
  void dispose() {
    for (final handle in handles) {
      handle.dispose();
    }
  }
}
