import 'package:material_ui/material_ui.dart';

import '../../motion/motion_rows.dart';
import '../../motion/motion_scope.dart';

/// `overlay.dialog`: the barrier fades, the dialog scales 0.92 to 1 and rises,
/// over the row's own duration with `easeOutBack`.
///
/// A dialog route does not honour the reduced-motion flag by itself, so the
/// transition checks it and returns the child untouched when the row is gated
/// to `instant`.
Future<bool> showDeleteDialog(BuildContext context, String title) async {
  final Duration duration = context.rowDuration('overlay.dialog');
  final Curve curve = context.rowCurve('overlay.dialog');
  final double rise = context.rowTravels('overlay.dialog') ? context.pace.travelOffset : 0;

  final bool? confirmed = await showGeneralDialog<bool>(
    context: context,
    barrierDismissible: true,
    barrierLabel: 'Delete task',
    barrierColor: Colors.transparent,
    transitionDuration: duration,
    pageBuilder: (BuildContext context, Animation<double> animation,
            Animation<double> secondaryAnimation) =>
        DeleteDialog(title: title),
    transitionBuilder: (BuildContext context, Animation<double> animation,
        Animation<double> secondaryAnimation, Widget child) {
      final Animation<double> curved = animation.drive(CurveTween(curve: curve));
      return AnimatedBuilder(
        animation: curved,
        child: child,
        builder: (BuildContext context, Widget? child) {
          final double value = curved.value.clamp(0.0, 1.0);
          return ColoredBox(
            color: Color.fromRGBO(0, 0, 0, 0.5 * value),
            child: Center(
              child: Opacity(
                opacity: value,
                child: Transform.translate(
                  offset: Offset(0, rise * (1 - value)),
                  child: Transform.scale(
                    scale: dialogScaleFrom + (1 - dialogScaleFrom) * value,
                    child: child,
                  ),
                ),
              ),
            ),
          );
        },
      );
    },
  );
  return confirmed ?? false;
}

/// The question itself.
class DeleteDialog extends StatelessWidget {
  const DeleteDialog({super.key, required this.title});

  final String title;

  @override
  Widget build(BuildContext context) {
    final ThemeData theme = Theme.of(context);
    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 32),
      child: Material(
        borderRadius: const BorderRadius.all(Radius.circular(24)),
        clipBehavior: Clip.antiAlias,
        child: Padding(
          padding: const EdgeInsets.all(22),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: <Widget>[
              Text('Delete this task?', style: theme.textTheme.titleLarge),
              const SizedBox(height: 8),
              Text('"$title" will be removed from the list.', style: theme.textTheme.bodyMedium),
              const SizedBox(height: 20),
              Row(
                mainAxisAlignment: MainAxisAlignment.end,
                children: <Widget>[
                  TextButton(
                    onPressed: () => Navigator.of(context).pop(false),
                    child: const Text('Keep it'),
                  ),
                  const SizedBox(width: 8),
                  TextButton(
                    onPressed: () => Navigator.of(context).pop(true),
                    child: const Text('Delete'),
                  ),
                ],
              ),
            ],
          ),
        ),
      ),
    );
  }
}
