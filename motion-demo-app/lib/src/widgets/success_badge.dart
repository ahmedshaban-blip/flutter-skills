import 'package:material_ui/material_ui.dart';

import '../motion/motion_scope.dart';

/// `state.success`: the check scales in, once, and says what happened.
///
/// The scale starts at the mode's `scaleFrom` and the curve is the catalogue's
/// `outBack`, so the overshoot belongs to the row rather than to this widget.
class SuccessBadge extends StatelessWidget {
  const SuccessBadge({
    super.key,
    required this.visible,
    required this.message,
    this.color,
  });

  final bool visible;
  final String message;
  final Color? color;

  @override
  Widget build(BuildContext context) {
    final Duration duration = context.rowDuration('state.success');
    final Curve curve = context.rowCurve('state.success');
    final Color background = color ?? Theme.of(context).colorScheme.primary;
    final Color foreground = Theme.of(context).colorScheme.onPrimary;

    return IgnorePointer(
      child: AnimatedScale(
        scale: visible ? 1 : context.pace.scaleFrom,
        duration: duration,
        curve: curve,
        child: AnimatedOpacity(
          opacity: visible ? 1 : 0,
          duration: duration,
          curve: curve,
          child: DecoratedBox(
            decoration: BoxDecoration(
              color: background,
              borderRadius: const BorderRadius.all(Radius.circular(999)),
            ),
            child: Padding(
              padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 10),
              child: Row(
                mainAxisSize: MainAxisSize.min,
                children: <Widget>[
                  Icon(Icons.check_circle_outline, size: 18, color: foreground),
                  const SizedBox(width: 8),
                  Text(
                    message,
                    style: TextStyle(color: foreground, fontWeight: FontWeight.w600),
                  ),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }
}
