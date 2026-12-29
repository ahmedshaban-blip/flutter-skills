// ad_gate.dart - why a request waits, and what happens to it while it waits.
//
// Copy to lib/ads/ad_gate.dart. The core asks the gate before every request, so
// a request made before consent, before initialization or while offline is
// held and replayed, never dropped. Every open is announced on `revision`, so a
// banner that loaded can rebuild the screen that shows it.
import 'dart:async';
import 'package:flutter/foundation.dart';

/// Why ads may not be requested right now. Never null while the gate is shut.
enum AdBlock { consent, premium, notReady, offline, unsupported }

class AdGate {
  /// Bumped whenever the gate opens or a handle reports ready. A widget that
  /// listens to this rebuilds itself, which is the fix for a load that succeeds
  /// on a screen that was built before it.
  final ValueNotifier<int> revision = ValueNotifier<int>(0);

  final List<void Function()> _held = <void Function()>[];
  AdBlock? _block = AdBlock.notReady;
  bool _saidSo = false;

  bool get open => _block == null;

  AdBlock? get blockedBy => _block;

  /// One sentence for the log and for a debug-only note in the app. A block
  /// nobody can see is the defect this class exists to prevent.
  String get reason => switch (_block) {
        null => 'ads allowed',
        AdBlock.consent => 'consent has not allowed ad requests yet',
        AdBlock.premium => 'the ad-free tier is on',
        AdBlock.notReady => 'the SDK is not initialized yet',
        AdBlock.offline => 'no connection',
        AdBlock.unsupported => 'this adapter does not carry the format',
      };

  /// Shut the gate for a reason, and say the reason once in the log.
  void shut(AdBlock why) {
    if (_block == why) return;
    _block = why;
    if (!_saidSo) {
      _saidSo = true;
      debugPrint('[ads] requests held: $reason');
    }
    bump();
  }

  /// Shut for the first reason that applies, in precedence order, or open when
  /// none does. The core never decides a reason on its own.
  void shutFor(
      {required bool consent, required bool premium, required bool ready}) {
    if (premium) return shut(AdBlock.premium);
    if (!consent) return shut(AdBlock.consent);
    if (!ready) return shut(AdBlock.notReady);
    allow();
  }

  /// Open the gate and replay every held request, in the order it arrived.
  void allow() {
    _block = null;
    _saidSo = false;
    final held = List<void Function()>.from(_held);
    _held.clear();
    for (final request in held) {
      request();
    }
    bump();
  }

  /// A request that arrived while the gate was shut is kept here, not lost.
  void hold(void Function() request) => _held.add(request);

  void clear() {
    _held.clear();
    _block = AdBlock.notReady;
  }

  void bump() => revision.value++;

  /// True when the gate is open, false when it is still shut after [timeout].
  /// A timed-out wait returns false and the caller requests nothing: a wait is
  /// not a request.
  Future<bool> waitUntilReady(
      {Duration timeout = const Duration(seconds: 20)}) async {
    if (open) return true;
    final done = Completer<bool>();
    void onChange() {
      if (open && !done.isCompleted) done.complete(true);
    }

    revision.addListener(onChange);
    final timer = Timer(timeout, () {
      if (!done.isCompleted) done.complete(false);
    });
    try {
      return await done.future;
    } finally {
      timer.cancel();
      revision.removeListener(onChange);
    }
  }
}
