// drawer.nav-drawer - NavigationDrawer, the Material 3 drawer. The selection
// indicator morphs to the chosen destination; that morph is the whole motion.
import 'package:material_ui/material_ui.dart';

class AppDrawer extends StatefulWidget {
  const AppDrawer({super.key, required this.onSelect});

  final ValueChanged<int> onSelect;

  @override
  State<AppDrawer> createState() => _AppDrawerState();
}

class _AppDrawerState extends State<AppDrawer> {
  int _selected = 0;

  @override
  Widget build(BuildContext context) {
    return NavigationDrawer(
      selectedIndex: _selected,
      onDestinationSelected: (index) {
        setState(() => _selected = index);
        widget.onSelect(index);
        Navigator.of(context).maybePop();
      },
      children: const [
        Padding(
          padding: EdgeInsets.fromLTRB(28, 16, 16, 10),
          child: Text('Workspace'),
        ),
        NavigationDrawerDestination(icon: Icon(Icons.dashboard_outlined), label: Text('Overview')),
        NavigationDrawerDestination(icon: Icon(Icons.inbox_outlined), label: Text('Inbox')),
        NavigationDrawerDestination(icon: Icon(Icons.settings_outlined), label: Text('Settings')),
      ],
    );
  }
}
