// MAX banner. A MAX banner loads when its widget mounts, so ready means
// requested and the widget reports the real outcome in the log.
import 'package:flutter/widgets.dart';
import 'package:applovin_max/applovin_max.dart' as max;
import '../ad_core.dart';
import 'applovin_adapter.dart';

class MaxBanner implements AdHandle {
  MaxBanner(this.placement);
  final String placement;
  bool _requested = false;

  @override
  AdFormat get format => AdFormat.banner;

  @override
  bool get isReady => _requested;

  @override
  Future<void> load() async => _requested = true;

  @override
  Future<bool> show({void Function(int, String)? onReward}) async => _requested;

  @override
  Widget build(BuildContext context) => max.MaxAdView(
        adUnitId: maxUnitId(AdFormat.banner, placement),
        adFormat: max.AdFormat.banner,
        listener: max.AdViewAdListener(
          onAdLoadedCallback: (ad) => debugPrint('[max] banner ${ad.adUnitId}'),
          onAdLoadFailedCallback: (id, error) {
            debugPrint('[max] banner $id failed: ${error.message}');
            AdCore.instance.scheduleRetry(AdFormat.banner, placement);
          },
          onAdClickedCallback: maxNoop,
          onAdExpandedCallback: maxNoop,
          onAdCollapsedCallback: maxNoop,
        ),
      );

  @override
  void dispose() => _requested = false;
}
