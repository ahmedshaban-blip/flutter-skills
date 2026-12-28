// list.long-press-drag, list.drag-feedback - LongPressDraggable and DragTarget.
// The source becomes a placeholder, the feedback lifts, and the drop settles.
import 'package:material_ui/material_ui.dart';

class KanbanBoard extends StatefulWidget {
  const KanbanBoard({super.key});

  @override
  State<KanbanBoard> createState() => _KanbanBoardState();
}

class _KanbanBoardState extends State<KanbanBoard> {
  final List<String> _todo = ['Design', 'Build'];
  final List<String> _done = ['Spec'];

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Row(
        children: [
          Expanded(child: _Column(title: 'To do', items: _todo, onAccept: (item) => setState(() {
            _todo.remove(item);
            _done.add(item);
          }))),
          Expanded(child: _Column(title: 'Done', items: _done, onAccept: (item) => setState(() {
            _done.remove(item);
            _todo.add(item);
          }))),
        ],
      ),
    );
  }
}

class _Column extends StatelessWidget {
  const _Column({required this.title, required this.items, required this.onAccept});

  final String title;
  final List<String> items;
  final ValueChanged<String> onAccept;

  @override
  Widget build(BuildContext context) {
    return DragTarget<String>(
      onAcceptWithDetails: (details) => onAccept(details.data),
      builder: (context, candidate, rejected) => Container(
        color: candidate.isEmpty ? null : Theme.of(context).colorScheme.primaryContainer,
        child: Column(
          children: [
            Padding(padding: const EdgeInsets.all(12), child: Text(title)),
            ...items.map(
              (item) => LongPressDraggable<String>(
                data: item,
                // The lifted copy is slightly larger, which is the whole
                // feedback: no shadow, no outline.
                feedback: Material(
                  elevation: 6,
                  child: SizedBox(width: 160, child: ListTile(title: Text(item))),
                ),
                childWhenDragging: Opacity(opacity: 0.4, child: ListTile(title: Text(item))),
                child: ListTile(title: Text(item)),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
