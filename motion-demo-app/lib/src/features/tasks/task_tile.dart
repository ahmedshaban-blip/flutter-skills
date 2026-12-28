import 'package:material_ui/material_ui.dart';

import '../../design/design_tokens.dart';
import '../../motion/motion_scope.dart';
import '../../widgets/press_scale.dart';
import 'task.dart';

/// One row of the list. Tapping the row opens the detail screen; tapping the
/// circle completes the task, and the circle's own press is `button.press`.
class TaskTile extends StatelessWidget {
  const TaskTile({
    super.key,
    required this.task,
    required this.onOpen,
    required this.onToggle,
  });

  final Task task;
  final VoidCallback onOpen;
  final VoidCallback onToggle;

  @override
  Widget build(BuildContext context) {
    final ThemeData theme = Theme.of(context);
    final ColorScheme scheme = theme.colorScheme;

    return Padding(
      padding: const EdgeInsets.only(bottom: 10),
      child: Material(
        color: scheme.surfaceContainerHigh,
        borderRadius: const BorderRadius.all(Radius.circular(DesignTokens.radiusButton)),
        clipBehavior: Clip.antiAlias,
        child: InkWell(
          onTap: onOpen,
          child: Padding(
            padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 12),
            child: Row(
              children: <Widget>[
                PressScale(
                  onTap: onToggle,
                  borderRadius: const BorderRadius.all(Radius.circular(999)),
                  semanticLabel: task.done ? 'Mark as not done' : 'Mark as done',
                  child: AnimatedContainer(
                    duration: context.pace.move,
                    width: 28,
                    height: 28,
                    decoration: BoxDecoration(
                      shape: BoxShape.circle,
                      color: task.done ? scheme.primary : Colors.transparent,
                      border: Border.all(
                        color: task.done ? scheme.primary : scheme.outlineVariant,
                        width: 1.5,
                      ),
                    ),
                    child: task.done
                        ? Icon(Icons.check, size: 16, color: scheme.onPrimary)
                        : const SizedBox.shrink(),
                  ),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: <Widget>[
                      Text(
                        task.title,
                        style: theme.textTheme.titleMedium?.copyWith(
                          decoration: task.done ? TextDecoration.lineThrough : null,
                          color: task.done ? scheme.onSurfaceVariant : scheme.onSurface,
                        ),
                      ),
                      const SizedBox(height: 2),
                      Text(task.meta, style: theme.textTheme.bodySmall),
                    ],
                  ),
                ),
                Icon(Icons.chevron_right, color: scheme.onSurfaceVariant),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
