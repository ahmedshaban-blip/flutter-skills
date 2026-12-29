// ad_slot.dart - what a screen puts in its tree. Copy to lib/ads/ad_slot.dart.
// It listens to the core, so an ad that loads after the first frame appears
// without the screen rebuilding itself, and an inline box is never zero high.
import 'package:flutter/widgets.dart';
import 'ad_core.dart';

class AdSlot extends StatelessWidget {
  const AdSlot({
    super.key,
    required this.format,
    required this.placement,
    this.height,
  });

  final AdFormat format;
  final String placement;

  /// The box the ad is drawn in. Never zero, and never clipped by this widget.
  final double? height;

  @override
  Widget build(BuildContext context) => ValueListenableBuilder<int>(
        valueListenable: AdCore.instance.revision,
        builder: (context, _, __) {
          final handle = AdCore.instance.handle(format, placement);
          if (handle == null || !handle.isReady) return const SizedBox.shrink();
          final child = handle.build(context);
          final inline = format == AdFormat.banner || format == AdFormat.native;
          if (!inline) return child;
          return SizedBox(
            width: double.infinity,
            child: ConstrainedBox(
              constraints: BoxConstraints(minHeight: height ?? kAdMinBoxHeight),
              child: child,
            ),
          );
        },
      );
}
