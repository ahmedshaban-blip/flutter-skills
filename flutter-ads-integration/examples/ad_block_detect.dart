// ad_block_detect.dart - three signals, two of them must agree, and a verdict
// that is never a guess.
//
// Copy to lib/ads/ad_block_detect.dart. Nothing here imports Flutter, so it
// runs under `dart test` in the app. Every probe is injected, which is what
// makes the four cases in references/ad-block-detection.md provable: one
// signal does not gate, two do, the cache stops a second probe, and a probe
// that throws does not gate.
//
// This file decides only. The policy, the wording and the call site live in the
// plan, and references/ad-block-detection.md is the source for every fact here.
import 'dart:async';

/// One thing the app can observe. A hint on its own never gates.
enum AdBlockSignal { sdkNetworkFailure, dnsBlocked, vpnOrPrivateDns }
/// What the gate may do with the evidence it has.
enum AdBlockVerdict {
  /// Fewer than two signals agree. Carry on, whatever the policy is.
  clear,

  /// Two signals agree. The policy decides what happens next.
  blocked,
}

/// The evidence for one check. Null means the probe did not answer, which is
/// not the same as "nothing wrong".
class AdBlockEvidence {
  const AdBlockEvidence({
    this.sdkNetworkFailure,
    this.dnsBlocked,
    this.vpnOrPrivateDns,
  });

  final bool? sdkNetworkFailure;
  final bool? dnsBlocked;
  final bool? vpnOrPrivateDns;

  /// The signals that say "something is in the way".
  int get agreed {
    var count = 0;
    for (final value in [sdkNetworkFailure, dnsBlocked, vpnOrPrivateDns]) {
      if (value == true) count++;
    }
    return count;
  }

  /// The signals that answered and said the path is clear.
  int get cleared {
    var count = 0;
    for (final value in [sdkNetworkFailure, dnsBlocked, vpnOrPrivateDns]) {
      if (value == false) count++;
    }
    return count;
  }

  @override
  String toString() =>
      'sdk=$sdkNetworkFailure dns=$dnsBlocked vpn=$vpnOrPrivateDns';
}

/// Two agreeing signals decide. One is a hint, and a hint never gates.
AdBlockVerdict decide(AdBlockEvidence evidence) =>
    evidence.agreed >= 2 ? AdBlockVerdict.blocked : AdBlockVerdict.clear;

/// The four policies, asked once at setup. Never chosen silently.
enum AdBlockPolicy { logOnly, notice, gateAction, gateApp }

/// The default on mobile, with the reason in the reference: the action that is
/// gated is the one whose result is saved or sent, not one that opens a screen.
const AdBlockPolicy defaultAdBlockPolicy = AdBlockPolicy.gateAction;

/// The detector. It probes at most once per TTL, never on the main thread's
/// critical path, and never turns a thrown probe into a block.
class AdBlockDetector {  AdBlockDetector({
    required this.sdkProbe,
    required this.dnsProbe,
    required this.vpnProbe,
    this.policy = defaultAdBlockPolicy,
    this.cacheTtl = const Duration(seconds: 45),
    this.probeTimeout = const Duration(seconds: 3),
    DateTime Function()? clock,
  }) : _clock = clock ?? DateTime.now;

  /// Network and timeout codes only. No fill answers false: the server replied.
  final Future<bool?> Function() sdkProbe;

  /// True when that SDK's ad hosts fail to resolve or resolve to a sinkhole.
  final Future<bool?> Function() dnsProbe;

  /// Android only: VPN transport or strict Private DNS. A hint, never proof.
  final Future<bool?> Function() vpnProbe;

  final AdBlockPolicy policy;
  final Duration cacheTtl;
  final Duration probeTimeout;
  final DateTime Function() _clock;

  AdBlockVerdict? _cached;
  DateTime? _at;
  AdBlockEvidence? _last;

  /// The evidence behind the last verdict, for the debug log only.
  AdBlockEvidence? get lastEvidence => _last;

  /// One probe per TTL. `force` is the retry button, and nothing else.
  Future<AdBlockVerdict> check({bool force = false}) async {
    final cached = _cached;
    final at = _at;
    if (!force && cached != null && at != null) {
      if (_clock().difference(at) < cacheTtl) return cached;
    }
    final evidence = await _gather();
    _last = evidence;
    final verdict = decide(evidence);
    _cached = verdict;
    _at = _clock();
    return verdict;
  }

  /// True when the caller may proceed. A clear verdict always proceeds; a
  /// blocked one proceeds only under a policy that does not gate.
  Future<bool> allows({bool force = false}) async {
    final verdict = await check(force: force);
    if (verdict == AdBlockVerdict.clear) return true;
    return policy == AdBlockPolicy.logOnly || policy == AdBlockPolicy.notice;
  }

  Future<AdBlockEvidence> _gather() async {
    return AdBlockEvidence(
      sdkNetworkFailure: await _ask(sdkProbe),
      dnsBlocked: await _ask(dnsProbe),
      vpnOrPrivateDns: await _ask(vpnProbe),
    );
  }

  /// A probe that throws or times out is unobserved, not blocked.
  Future<bool?> _ask(Future<bool?> Function() probe) async {
    try {
      return await probe().timeout(probeTimeout);
    } catch (_) {
      return null;
    }
  }

  void reset() {
    _cached = null;
    _at = null;
    _last = null;
  }
}
