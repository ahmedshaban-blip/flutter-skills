// sliver.pinned-header - PinnedHeaderSliver keeps a header at the top without a
// SliverPersistentHeaderDelegate and without knowing its height in advance.
import 'package:material_ui/material_ui.dart';

class ContactList extends StatefulWidget {
  const ContactList({super.key});

  @override
  State<ContactList> createState() => _ContactListState();
}

class _ContactListState extends State<ContactList> {
  double _opacity = 0;

  @override
  Widget build(BuildContext context) {
    final reduce = MediaQuery.maybeOf(context)?.disableAnimations ?? false;
    return NotificationListener<ScrollNotification>(
      onNotification: (n) {
        final next = (n.metrics.pixels / 40).clamp(0.0, 1.0);
        if ((next - _opacity).abs() > 0.02) setState(() => _opacity = next);
        return false;
      },
      child: CustomScrollView(
        slivers: [
          SliverToBoxAdapter(
            child: SizedBox(
              height: 140,
              child: Center(child: Text('Contacts', style: Theme.of(context).textTheme.displaySmall)),
            ),
          ),
          PinnedHeaderSliver(
            child: ColoredBox(
              color: Theme.of(context).colorScheme.surface,
              child: Padding(
                padding: const EdgeInsets.all(16),
                child: Text(
                  'Contacts',
                  style: TextStyle(color: Theme.of(context).colorScheme.onSurface.withValues(alpha: reduce ? 1 : _opacity)),
                ),
              ),
            ),
          ),
          SliverList.builder(
            itemCount: 80,
            itemBuilder: (context, i) => ListTile(title: Text('Person $i')),
          ),
        ],
      ),
    );
  }
}
