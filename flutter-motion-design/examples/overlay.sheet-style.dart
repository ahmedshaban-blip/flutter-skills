// overlay.sheet-style, overlay.sheet - a modal sheet whose duration comes from
// the mode. sheetAnimationStyle is the only supported way to change it; do not
// wrap the sheet in another transition.
import 'package:material_ui/material_ui.dart';

import 'motion-spec.dart';

Future<void> showEditSheet(BuildContext context, Widget child) {
  final motion = Theme.of(context).extension<MotionSpec>() ?? MotionSpec.medium;
  final reduce = MediaQuery.maybeOf(context)?.disableAnimations ?? false;
  return showModalBottomSheet<void>(
    context: context,
    showDragHandle: true,
    isScrollControlled: true,
    sheetAnimationStyle: reduce
        ? AnimationStyle.noAnimation
        : AnimationStyle(
            duration: motion.enter,
            reverseDuration: motion.exit,
            curve: motion.curveIn,
            reverseCurve: motion.curveOut,
          ),
    builder: (context) => Padding(
      padding: EdgeInsets.only(bottom: MediaQuery.viewInsetsOf(context).bottom),
      child: child,
    ),
  );
}
