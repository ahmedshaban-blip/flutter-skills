// sliver.persistent-delegate - SliverPersistentHeader with a delegate, for the
// case the narrow slivers cannot cover: a header whose content depends on how
// far it has collapsed.
import 'package:material_ui/material_ui.dart';

class CollapsingHeaderDelegate extends SliverPersistentHeaderDelegate {
  CollapsingHeaderDelegate({required this.title, required this.expandedHeight});

  final String title;
  final double expandedHeight;

  @override
  double get minExtent => kToolbarHeight;

  @override
  double get maxExtent => expandedHeight;

  @override
  Widget build(BuildContext context, double shrinkOffset, bool overlapsContent) {
    final t = (shrinkOffset / (maxExtent - minExtent)).clamp(0.0, 1.0);
    return Material(
      color: Theme.of(context).colorScheme.surface,
      child: Padding(
        padding: const EdgeInsets.symmetric(horizontal: 16),
        child: Align(
          alignment: Alignment.bottomLeft,
          // Scale, never font size: the delegate already reports the height, and
          // animating text size would relayout every frame.
          child: Transform.scale(
            scale: 1 - 0.35 * t,
            alignment: Alignment.bottomLeft,
            child: Text(title, style: Theme.of(context).textTheme.headlineSmall),
          ),
        ),
      ),
    );
  }

  // False rebuilds only on layout changes. A delegate that returns true here
  // rebuilds on every frame of the scroll.
  @override
  bool shouldRebuild(covariant CollapsingHeaderDelegate old) =>
      old.title != title || old.expandedHeight != expandedHeight;
}
