// list.multi-dismiss - Dismissible on more than one row. Each row owns its key
// and its own exit animation; the list state is the only shared thing.
import 'package:material_ui/material_ui.dart';

class InboxList extends StatefulWidget {
  const InboxList({super.key});

  @override
  State<InboxList> createState() => _InboxListState();
}

class _InboxListState extends State<InboxList> {
  final List<String> _mail = List<String>.generate(8, (i) => 'Message $i');

  @override
  Widget build(BuildContext context) {
    return ListView.builder(
      itemCount: _mail.length,
      itemBuilder: (context, index) {
        final item = _mail[index];
        return Dismissible(
          key: ValueKey(item),
          // One row at a time keeps the layout change readable; confirmDismiss
          // is where an undo offer belongs.
          confirmDismiss: (_) async => true,
          background: const ColoredBox(
            color: Color(0xFFB3261E),
            child: Align(alignment: Alignment.centerLeft, child: Padding(padding: EdgeInsets.all(16), child: Icon(Icons.archive))),
          ),
          onDismissed: (_) => setState(() => _mail.remove(item)),
          child: ListTile(title: Text(item), subtitle: const Text('Tap and swipe to archive')),
        );
      },
    );
  }
}
