// drawer.end - the end drawer, mirrored in RTL by the framework. Nothing here
// needs a direction check: Scaffold reads Directionality for both drawers.
import 'package:material_ui/material_ui.dart';

class ReaderScreen extends StatelessWidget {
  const ReaderScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Article'),
        actions: [
          Builder(
            builder: (context) => IconButton(
              icon: const Icon(Icons.tune),
              tooltip: 'Reading options',
              onPressed: () => Scaffold.of(context).openEndDrawer(),
            ),
          ),
        ],
      ),
      endDrawer: const _ReadingOptions(),
      body: const SingleChildScrollView(child: SizedBox(height: 2000)),
    );
  }
}

class _ReadingOptions extends StatelessWidget {
  const _ReadingOptions();

  @override
  Widget build(BuildContext context) {
    return Drawer(
      child: SafeArea(
        child: ListView(
          children: const [
            ListTile(title: Text('Text size')),
            ListTile(title: Text('Theme')),
            ListTile(title: Text('Line spacing')),
          ],
        ),
      ),
    );
  }
}
