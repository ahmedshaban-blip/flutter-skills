// skeleton.shimmer, skeleton.to-content - a skeleton built from the real layout
// with skeletonizer, so the shape is right by construction. With reduced motion
// there is no shimmer at all: a static block, then the content.
import 'package:material_ui/material_ui.dart';
import 'package:skeletonizer/skeletonizer.dart';

class FeedSkeleton extends StatelessWidget {
  const FeedSkeleton({super.key, required this.loading, required this.children});

  final bool loading;
  final Widget children;

  @override
  Widget build(BuildContext context) {
    final reduce = MediaQuery.maybeOf(context)?.disableAnimations ?? false;
    if (loading && reduce) return const _StaticSkeleton();
    return Skeletonizer(
      enabled: loading,
      // The package cross-fades skeleton into content itself; do not stack an
      // AnimatedSwitcher on top of it.
      enableSwitchAnimation: true,
      effect: const ShimmerEffect(),
      child: children,
    );
  }
}

class _StaticSkeleton extends StatelessWidget {
  const _StaticSkeleton();

  @override
  Widget build(BuildContext context) {
    final base = Theme.of(context).colorScheme.surfaceContainerHighest;
    return ListView.builder(
      itemCount: 8,
      itemBuilder: (context, i) => ListTile(
        leading: CircleAvatar(backgroundColor: base),
        title: Container(height: 14, color: base),
        subtitle: Container(height: 10, width: 120, color: base),
      ),
    );
  }
}
