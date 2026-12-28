// appbar.large-collapse - SliverAppBar.large. The large title shrinks into the
// small one as the list scrolls; the framework drives it from the scroll
// position, so there is no controller to write and nothing to dispose.
import 'package:material_ui/material_ui.dart';

class SettingsPage extends StatelessWidget {
  const SettingsPage({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: CustomScrollView(
        slivers: [
          const SliverAppBar.large(
            title: Text('Settings'),
            // pinned keeps the small bar after the title collapses; remove it
            // and the bar leaves with the content.
            pinned: true,
          ),
          SliverList.builder(
            itemCount: 40,
            itemBuilder: (context, i) => ListTile(title: Text('Setting $i')),
          ),
        ],
      ),
    );
  }
}
