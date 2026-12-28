// list.insert, list.remove - AnimatedList. One key per item, and the same
// duration for the insert and the size change, or the list jumps.
import 'package:material_ui/material_ui.dart';

class TaskList extends StatefulWidget {
  const TaskList({super.key});

  @override
  State<TaskList> createState() => _TaskListState();
}

class _TaskListState extends State<TaskList> {
  final _key = GlobalKey<AnimatedListState>();
  final List<String> _items = ['Write the spec', 'Cut the build'];

  void _add() {
    const index = 0;
    _items.insert(index, 'New task ${_items.length + 1}');
    _key.currentState?.insertItem(index, duration: const Duration(milliseconds: 250));
  }

  void _remove(int index) {
    final removed = _items.removeAt(index);
    _key.currentState?.removeItem(
      index,
      duration: const Duration(milliseconds: 350),
      (context, animation) => SizeTransition(
        sizeFactor: animation,
        child: FadeTransition(opacity: animation, child: ListTile(title: Text(removed))),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      floatingActionButton: FloatingActionButton(onPressed: _add, child: const Icon(Icons.add)),
      body: AnimatedList(
        key: _key,
        initialItemCount: _items.length,
        itemBuilder: (context, index, animation) => SizeTransition(
          sizeFactor: animation,
          child: ListTile(
            title: Text(_items[index]),
            trailing: IconButton(icon: const Icon(Icons.close), onPressed: () => _remove(index)),
          ),
        ),
      ),
    );
  }
}
