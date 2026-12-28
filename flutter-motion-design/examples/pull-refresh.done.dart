// pull-refresh.spin, pull-refresh.done - the refresh indicator, then a check
// before it retracts. The completion is what tells the user it worked.
import 'package:material_ui/material_ui.dart';

class RefreshableFeed extends StatefulWidget {
  const RefreshableFeed({super.key});

  @override
  State<RefreshableFeed> createState() => _RefreshableFeedState();
}

class _RefreshableFeedState extends State<RefreshableFeed> {
  bool _done = false;

  Future<void> _refresh() async {
    setState(() => _done = false);
    await Future<void>.delayed(const Duration(seconds: 1));
    if (mounted) setState(() => _done = true);
  }

  @override
  Widget build(BuildContext context) {
    return RefreshIndicator(
      onRefresh: _refresh,
      child: Stack(
        children: [
          ListView.builder(
            physics: const AlwaysScrollableScrollPhysics(),
            itemCount: 20,
            itemBuilder: (context, i) => ListTile(title: Text('Entry $i')),
          ),
          if (_done)
            Positioned(
              top: 8,
              left: 0,
              right: 0,
              child: Center(
                child: Chip(
                  avatar: const Icon(Icons.check, size: 18),
                  label: const Text('Up to date'),
                  onDeleted: () => setState(() => _done = false),
                ),
              ),
            ),
        ],
      ),
    );
  }
}
