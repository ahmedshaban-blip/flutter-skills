// drawer.open, drawer.close, drawer.edge-swipe - the platform drawer, with the
// edge drag kept on and the body left alone. The panel animates itself; do not
// wrap it in another transition.
import 'package:material_ui/material_ui.dart';

class InboxScaffold extends StatefulWidget {
  const InboxScaffold({super.key});

  @override
  State<InboxScaffold> createState() => _InboxScaffoldState();
}

class _InboxScaffoldState extends State<InboxScaffold> {
  final _scaffoldKey = GlobalKey<ScaffoldState>();

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      key: _scaffoldKey,
      appBar: AppBar(
        title: const Text('Inbox'),
        leading: IconButton(
          icon: const Icon(Icons.menu),
          tooltip: 'Open navigation',
          onPressed: () => _scaffoldKey.currentState?.openDrawer(),
        ),
      ),
      // Edge swipe stays on: it is the gesture users already know, and the
      // drawer's own controller drives it.
      drawerEnableOpenDragGesture: true,
      drawer: const NavigationDrawerExample(),
      endDrawer: const _Filters(),
      body: ListView.builder(itemCount: 20, itemBuilder: (_, i) => ListTile(title: Text('Item $i'))),
    );
  }
}

class NavigationDrawerExample extends StatelessWidget {
  const NavigationDrawerExample({super.key});

  @override
  Widget build(BuildContext context) {
    return Drawer(
      child: ListView(
        padding: EdgeInsets.zero,
        children: const [
          DrawerHeader(child: Text('Mail')),
          ListTile(leading: Icon(Icons.inbox), title: Text('Inbox')),
          ListTile(leading: Icon(Icons.send), title: Text('Sent')),
        ],
      ),
    );
  }
}

class _Filters extends StatelessWidget {
  const _Filters();

  @override
  Widget build(BuildContext context) {
    return Drawer(child: ListView(children: const [ListTile(title: Text('Unread only'))]));
  }
}
