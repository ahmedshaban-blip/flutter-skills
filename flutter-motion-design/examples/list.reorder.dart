// list.reorder - ReorderableListView. The framework lifts the row and closes the
// gap; the spring settle on release is its own, so do not add a second
// animation on top.
import 'package:material_ui/material_ui.dart';

class QueueScreen extends StatefulWidget {
  const QueueScreen({super.key});

  @override
  State<QueueScreen> createState() => _QueueScreenState();
}

class _QueueScreenState extends State<QueueScreen> {
  final List<String> _queue = ['First', 'Second', 'Third', 'Fourth'];

  @override
  Widget build(BuildContext context) {
    final reduce = MediaQuery.maybeOf(context)?.disableAnimations ?? false;
    return ReorderableListView.builder(
      itemCount: _queue.length,
      // Flutter 3.44 deprecated `onReorder`; if the SDK warns, follow the
      // migration notice for the replacement callback.
      onReorder: (oldIndex, newIndex) {
        setState(() {
          if (newIndex > oldIndex) newIndex -= 1;
          _queue.insert(newIndex, _queue.removeAt(oldIndex));
        });
      },
      // With reduced motion the rows still reorder, they just do not lift.
      buildDefaultDragHandles: !reduce,
      itemBuilder: (context, index) => ListTile(
        key: ValueKey(_queue[index]),
        leading: reduce ? const SizedBox.shrink() : ReorderableDragStartListener(index: index, child: const Icon(Icons.drag_handle)),
        title: Text(_queue[index]),
      ),
    );
  }
}
