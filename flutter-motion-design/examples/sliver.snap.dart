// sliver.snap - a floating header that snaps when the drag ends. animationStyle
// overrides the header's own snap timing; the default is already sane, so
// override only when the project's tokens say otherwise.
import 'package:material_ui/material_ui.dart';

class SnapHeaderList extends StatelessWidget {
  const SnapHeaderList({super.key});

  @override
  Widget build(BuildContext context) {
    return CustomScrollView(
      slivers: [
        SliverFloatingHeader(
          snapMode: FloatingHeaderSnapMode.overlay,
          animationStyle: const AnimationStyle(
            duration: Duration(milliseconds: 200),
            curve: Curves.easeOutCubic,
          ),
          child: const _SectionHeader('Pinned search'),
        ),
        SliverList.builder(
          itemCount: 60,
          itemBuilder: (context, i) => SizedBox(height: 64, child: Center(child: Text('Row $i'))),
        ),
      ],
    );
  }
}

class _SectionHeader extends StatelessWidget {
  const _SectionHeader(this.title);

  final String title;

  @override
  Widget build(BuildContext context) => ColoredBox(
        color: Theme.of(context).colorScheme.surface,
        child: Padding(padding: const EdgeInsets.all(16), child: Text(title)),
      );
}
