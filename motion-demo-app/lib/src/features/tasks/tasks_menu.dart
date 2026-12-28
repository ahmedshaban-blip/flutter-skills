import 'package:material_ui/material_ui.dart';

import '../../motion/motion_scope.dart';

/// The app bar menu. `overlay.menu` says the menu grows from its anchor with a
/// fade, so the popup's own animation style is given the row's duration and
/// curve rather than the platform default.
class TasksMenu extends StatelessWidget {
  const TasksMenu({
    super.key,
    required this.onNewTask,
    required this.onAbout,
  });

  final VoidCallback onNewTask;
  final VoidCallback onAbout;

  @override
  Widget build(BuildContext context) {
    return PopupMenuButton<String>(
      icon: const Icon(Icons.more_vert),
      tooltip: 'More',
      popUpAnimationStyle: AnimationStyle(
        duration: context.rowDuration('overlay.menu'),
        curve: context.rowCurve('overlay.menu'),
      ),
      onSelected: (String value) {
        if (value == 'new') {
          onNewTask();
        } else if (value == 'about') {
          onAbout();
        }
      },
      itemBuilder: (BuildContext context) => const <PopupMenuEntry<String>>[
        PopupMenuItem<String>(value: 'new', child: Text('New task')),
        PopupMenuItem<String>(value: 'about', child: Text('About these numbers')),
      ],
    );
  }
}
