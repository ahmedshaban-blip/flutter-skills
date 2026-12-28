import 'package:material_ui/material_ui.dart';

import '../../design/design_tokens.dart';
import '../../motion/motion_scope.dart';
import '../../widgets/press_scale.dart';
import 'delete_dialog.dart';
import 'task.dart';

/// The screen a row opens, through `nav.push`. It keeps its own copy of the
/// done state so the change it just made is the one on screen, and reports the
/// change back to the list.
class TaskDetailScreen extends StatefulWidget {
  const TaskDetailScreen({
    super.key,
    required this.task,
    required this.onToggleDone,
    required this.onDelete,
  });

  final Task task;
  final VoidCallback onToggleDone;
  final VoidCallback onDelete;

  @override
  State<TaskDetailScreen> createState() => _TaskDetailScreenState();
}

class _TaskDetailScreenState extends State<TaskDetailScreen> {
  late bool _done = widget.task.done;

  Future<void> _delete() async {
    final bool confirmed = await showDeleteDialog(context, widget.task.title);
    if (!confirmed || !mounted) {
      return;
    }
    widget.onDelete();
    Navigator.of(context).pop();
  }

  void _toggle() {
    setState(() => _done = !_done);
    widget.onToggleDone();
  }

  @override
  Widget build(BuildContext context) {
    final ThemeData theme = Theme.of(context);
    final ColorScheme scheme = theme.colorScheme;

    return Scaffold(
      appBar: AppBar(title: const Text('Task')),
      body: ListView(
        padding: DesignTokens.pagePadding,
        children: <Widget>[
          AnimatedSwitcher(
            duration: context.pace.move,
            child: Container(
              key: ValueKey<bool>(_done),
              padding: DesignTokens.cardPadding,
              decoration: BoxDecoration(
                color: scheme.surfaceContainerHigh,
                borderRadius: const BorderRadius.all(Radius.circular(DesignTokens.radiusCard)),
              ),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: <Widget>[
                  Text(widget.task.title, style: theme.textTheme.headlineSmall),
                  const SizedBox(height: 8),
                  Text(widget.task.meta, style: theme.textTheme.bodyMedium),
                  const SizedBox(height: 16),
                  Text(
                    _done ? 'Done' : 'Still to do',
                    style: theme.textTheme.labelLarge?.copyWith(
                      color: _done ? scheme.primary : scheme.onSurfaceVariant,
                    ),
                  ),
                ],
              ),
            ),
          ),
          const SizedBox(height: 20),
          PressScale(
            onTap: _toggle,
            child: DecoratedBox(
              decoration: BoxDecoration(
                color: scheme.secondaryContainer,
                borderRadius: const BorderRadius.all(Radius.circular(DesignTokens.radiusButton)),
              ),
              child: Padding(
                padding: const EdgeInsets.symmetric(horizontal: 18, vertical: 16),
                child: Row(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: <Widget>[
                    Icon(
                      _done ? Icons.undo : Icons.check,
                      size: 20,
                      color: scheme.onSecondaryContainer,
                    ),
                    const SizedBox(width: 10),
                    Text(
                      _done ? 'Mark as not done' : 'Mark as done',
                      style: TextStyle(
                        color: scheme.onSecondaryContainer,
                        fontWeight: FontWeight.w600,
                      ),
                    ),
                  ],
                ),
              ),
            ),
          ),
          const SizedBox(height: 10),
          TextButton.icon(
            onPressed: _delete,
            icon: const Icon(Icons.delete_outline),
            label: const Text('Delete task'),
          ),
        ],
      ),
    );
  }
}
