// overlay.dialog-style, overlay.dialog - a dialog with the mode's timing. The
// barrier is the route's; the content scales and rises inside it.
import 'package:material_ui/material_ui.dart';

import 'motion-spec.dart';

Future<bool?> confirmDelete(BuildContext context) {
  final motion = Theme.of(context).extension<MotionSpec>() ?? MotionSpec.medium;
  final reduce = MediaQuery.maybeOf(context)?.disableAnimations ?? false;
  return showDialog<bool>(
    context: context,
    animationStyle: reduce
        ? AnimationStyle.noAnimation
        : AnimationStyle(
            duration: motion.enter,
            reverseDuration: motion.exit,
            curve: motion.curveIn,
            reverseCurve: motion.curveOut,
          ),
    builder: (context) => AlertDialog(
      title: const Text('Delete this item?'),
      content: const Text('This cannot be undone.'),
      actions: [
        TextButton(onPressed: () => Navigator.of(context).pop(false), child: const Text('Cancel')),
        FilledButton(onPressed: () => Navigator.of(context).pop(true), child: const Text('Delete')),
      ],
    ),
  );
}
