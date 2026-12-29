// ad_types.dart - the contract every screen and every adapter shares.
// Copy to lib/ads/ad_types.dart.
import 'package:flutter/widgets.dart';

enum AdFormat { banner, interstitial, rewarded, native, appOpen }

enum AppOpenMode { coldStartOnly, alsoOnResume }

/// Set from the interview. Cold start only unless he asked for resume too.
const AppOpenMode appOpenMode = AppOpenMode.coldStartOnly;

/// Production unit IDs from the interview, keyed '<format>:<placement>'.
/// A missing key throws in release, so a placeholder cannot ship by accident.
const Map<String, String> PRODUCTION_IDS = {};

/// The height an inline ad box never goes under: a box at zero hides an ad
/// that loaded, which reads as a broken integration.
const double kAdMinBoxHeight = 50;

/// One loaded ad, whatever network made it.
abstract class AdHandle {
  AdFormat get format;
  bool get isReady;
  Future<void> load();

  /// True only when the ad actually showed. A false means the caller runs its
  /// action immediately.
  Future<bool> show({void Function(int amount, String type)? onReward});

  /// The widget for an inline format, an empty box otherwise.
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
