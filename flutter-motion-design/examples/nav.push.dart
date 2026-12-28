// nav.push - a route that fades and rises, and gets out of the way when the
// user has reduced motion on. A custom route does not honour the flag itself.
import 'package:material_ui/material_ui.dart';

import 'motion-spec.dart';

class RisePageRoute<T> extends PageRouteBuilder<T> {
  RisePageRoute({required this.child, required MotionSpec motion, super.settings})
      : _motion = motion,
        super(
          transitionDuration: motion.enter,
          reverseTransitionDuration: motion.exit,
          pageBuilder: (context, animation, secondaryAnimation) => child,
          transitionsBuilder: (context, animation, secondaryAnimation, child) {
            final reduce = MediaQuery.maybeOf(context)?.disableAnimations ?? false;
            if (reduce) return child;
            final curved = CurvedAnimation(
              parent: animation,
              curve: motion.curveIn,
              reverseCurve: motion.curveOut,
            );
            return FadeTransition(
              opacity: curved,
              child: SlideTransition(
                position: Tween<Offset>(
                  begin: Offset(0, motion.distance / 100),
                  end: Offset.zero,
                ).animate(curved),
                child: child,
              ),
            );
          },
        );

  final Widget child;
  final MotionSpec _motion;
}

void openDetails(BuildContext context) {
  final motion = Theme.of(context).extension<MotionSpec>() ?? MotionSpec.medium;
  Navigator.of(context).push(RisePageRoute<void>(child: const DetailsScreen(), motion: motion));
}

class DetailsScreen extends StatelessWidget {
  const DetailsScreen({super.key});

  @override
  Widget build(BuildContext context) => const Scaffold(body: SizedBox.expand());
}
