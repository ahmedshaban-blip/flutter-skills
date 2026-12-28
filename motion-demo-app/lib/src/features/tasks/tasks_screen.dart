import 'dart:async';

import 'package:material_ui/material_ui.dart';

import '../../design/design_tokens.dart';
import '../../motion/motion_rows.dart';
import '../../motion/motion_scope.dart';
import '../../widgets/motion_bar.dart';
import '../../widgets/motion_page_route.dart';
import '../../widgets/press_scale.dart';
import '../../widgets/primary_button.dart';
import '../../widgets/staggered_enter.dart';
import '../../widgets/success_badge.dart';
import 'about_dialog.dart';
import 'new_task_sheet.dart';
import 'task.dart';
import 'task_detail_screen.dart';
import 'task_tile.dart';
import 'tasks_header.dart';
import 'tasks_menu.dart';

/// The one screen: a list that staggers in, rows that open a detail route, a
/// sheet for a new task, a dialog for a delete, a menu, and one primary action.
class TasksScreen extends StatefulWidget {
  const TasksScreen({super.key});

  @override
  State<TasksScreen> createState() => _TasksScreenState();
}

class _TasksScreenState extends State<TasksScreen> {
  final List<Task> _tasks = List<Task>.of(sampleTasks);
  Timer? _successTimer;
  String? _success;

  @override
  void dispose() {
    _successTimer?.cancel();
    super.dispose();
  }

  int get _doneCount => _tasks.where((Task task) => task.done).length;

  void _flash(String message) {
    _successTimer?.cancel();
    setState(() => _success = message);
    _successTimer = Timer(confirmationHold, () {
      if (mounted) {
        setState(() => _success = null);
      }
    });
  }

  void _toggle(Task task) {
    setState(() {
      final int index = _tasks.indexWhere((Task item) => item.id == task.id);
      if (index >= 0) {
        _tasks[index] = _tasks[index].copyWith(done: !_tasks[index].done);
      }
    });
  }

  void _delete(Task task) {
    setState(() => _tasks.removeWhere((Task item) => item.id == task.id));
    _flash('Task deleted');
  }

  Future<void> _newTask() async {
    final String? title = await showNewTaskSheet(context);
    if (title == null || !mounted) {
      return;
    }
    setState(() {
      _tasks.insert(
        0,
        Task(id: 't${DateTime.now().microsecondsSinceEpoch}', title: title, meta: 'New · today'),
      );
    });
    _flash('Task added');
  }

  void _open(Task task) {
    Navigator.of(context).push<void>(
      motionRoute<void>(
        context: context,
        builder: (BuildContext context) => TaskDetailScreen(
          task: task,
          onToggleDone: () => _toggle(task),
          onDelete: () => _delete(task),
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final String? success = _success;
    return Scaffold(
      appBar: AppBar(
        title: const Text('Today'),
        actions: <Widget>[TasksMenu(onNewTask: _newTask, onAbout: () => showNumbersDialog(context))],
      ),
      body: Stack(
        children: <Widget>[
          ListView(
            padding: DesignTokens.pagePadding,
            children: <Widget>[
              TasksHeader(doneCount: _doneCount, total: _tasks.length),
              const SizedBox(height: 18),
              StaggeredEnter(
                count: _tasks.length,
                builder: (BuildContext context, int index) {
                  final Task task = _tasks[index];
                  return TaskTile(
                    task: task,
                    onOpen: () => _open(task),
                    onToggle: () => _toggle(task),
                  );
                },
              ),
            ],
          ),
          Positioned(
            left: 0,
            right: 0,
            bottom: 16,
            child: Center(
              child: SuccessBadge(visible: success != null, message: success ?? ''),
            ),
          ),
        ],
      ),
      bottomNavigationBar: Column(
        mainAxisSize: MainAxisSize.min,
        children: <Widget>[
          Padding(
            padding: const EdgeInsets.fromLTRB(16, 8, 16, 12),
            child: PressScale(
              onTap: _newTask,
              child: const PrimaryButton(label: 'New task', icon: Icons.add),
            ),
          ),
          MotionBar(controller: MotionScope.of(context)),
        ],
      ),
    );
  }
}
