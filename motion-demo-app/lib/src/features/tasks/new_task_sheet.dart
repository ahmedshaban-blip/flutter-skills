import 'package:material_ui/material_ui.dart';

import '../../motion/motion_scope.dart';
import '../../widgets/press_scale.dart';
import '../../widgets/primary_button.dart';

/// `overlay.sheet`: the sheet slides up from 24 px below, and the barrier fades.
/// The row's duration and curve go into the sheet's own animation style; under
/// reduced motion the row is `instant`, so the sheet is simply there.
Future<String?> showNewTaskSheet(BuildContext context) {
  final Duration duration = context.rowDuration('overlay.sheet');
  return showModalBottomSheet<String>(
    context: context,
    isScrollControlled: true,
    sheetAnimationStyle: AnimationStyle(
      duration: duration,
      curve: context.rowCurve('overlay.sheet'),
    ),
    builder: (BuildContext context) => const NewTaskSheet(),
  );
}

/// What the sheet holds: one field and the action that closes it.
class NewTaskSheet extends StatefulWidget {
  const NewTaskSheet({super.key});

  @override
  State<NewTaskSheet> createState() => _NewTaskSheetState();
}

class _NewTaskSheetState extends State<NewTaskSheet> {
  final TextEditingController _controller = TextEditingController();

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  void _submit() {
    final String title = _controller.text.trim();
    if (title.isEmpty) {
      return;
    }
    Navigator.of(context).pop(title);
  }

  @override
  Widget build(BuildContext context) {
    final ThemeData theme = Theme.of(context);
    return Padding(
      padding: EdgeInsets.fromLTRB(20, 20, 20, 20 + MediaQuery.of(context).viewInsets.bottom),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: <Widget>[
          Text('New task', style: theme.textTheme.titleLarge),
          const SizedBox(height: 14),
          TextField(
            controller: _controller,
            autofocus: true,
            textInputAction: TextInputAction.done,
            onSubmitted: (_) => _submit(),
            decoration: const InputDecoration(
              labelText: 'What needs doing?',
              border: OutlineInputBorder(),
            ),
          ),
          const SizedBox(height: 16),
          PressScale(
            onTap: _submit,
            child: const PrimaryButton(label: 'Add task', icon: Icons.add),
          ),
        ],
      ),
    );
  }
}
