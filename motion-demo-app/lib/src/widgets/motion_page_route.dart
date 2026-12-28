import 'package:material_ui/material_ui.dart';

import '../motion/motion_scope.dart';

/// `nav.push`, as a route: the incoming screen fades and rises by the mode's
/// travel, over the row's own duration, and pops with `nav.pop`'s timing.
///
/// Under reduced motion the row is `instant`, so the transition duration is
/// zero and the child is returned untouched: the screen is simply there. A
/// custom route does not honour the flag on its own, which is why the check
/// lives inside the builder.
Route<T> motionRoute<T>({
  required BuildContext context,
  required WidgetBuilder builder,
}) {
  final Duration enter = context.rowDuration('nav.push');
  final Duration exit = context.rowDuration('nav.pop');
  final Curve curve = context.rowCurve('nav.push');
  final double travel = context.rowTravels('nav.push') ? context.pace.travelOffset : 0;

  return PageRouteBuilder<T>(
    transitionDuration: enter,
    reverseTransitionDuration: exit,
    pageBuilder: (BuildContext context, Animation<double> animation,
            Animation<double> secondaryAnimation) =>
        builder(context),
    transitionsBuilder: (BuildContext context, Animation<double> animation,
        Animation<double> secondaryAnimation, Widget child) {
      if (enter == Duration.zero) {
        return child;
      }
      final Animation<double> curved = animation.drive(CurveTween(curve: curve));
      return AnimatedBuilder(
        animation: curved,
        child: child,
        builder: (BuildContext context, Widget? child) {
          final double value = curved.value.clamp(0.0, 1.0);
          return Opacity(
            opacity: value,
            child: Transform.translate(
              offset: Offset(0, travel * (1 - value)),
              child: child,
            ),
          );
        },
      );
    },
  );
}
