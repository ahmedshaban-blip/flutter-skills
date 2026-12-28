// nav.rail - NavigationRail for wide layouts. The selection indicator grows and
// the label fades in; the body cross-fades instead of sliding, so the rail does
// not fight the content for attention.
import 'package:material_ui/material_ui.dart';

class WideShell extends StatefulWidget {
  const WideShell({super.key});

  @override
  State<WideShell> createState() => _WideShellState();
}

class _WideShellState extends State<WideShell> {
  int _index = 0;

  @override
  Widget build(BuildContext context) {
    final reduce = MediaQuery.maybeOf(context)?.disableAnimations ?? false;
    return Scaffold(
      body: Row(
        children: [
          NavigationRail(
            selectedIndex: _index,
            onDestinationSelected: (i) => setState(() => _index = i),
            labelType: NavigationRailLabelType.all,
            destinations: const [
              NavigationRailDestination(icon: Icon(Icons.home_outlined), selectedIcon: Icon(Icons.home), label: Text('Home')),
              NavigationRailDestination(icon: Icon(Icons.search), label: Text('Search')),
              NavigationRailDestination(icon: Icon(Icons.person_outline), label: Text('Profile')),
            ],
          ),
          const VerticalDivider(width: 1),
          Expanded(
            child: AnimatedSwitcher(
              duration: reduce ? Duration.zero : const Duration(milliseconds: 200),
              child: KeyedSubtree(key: ValueKey(_index), child: Center(child: Text('Page $_index'))),
            ),
          ),
        ],
      ),
    );
  }
}
