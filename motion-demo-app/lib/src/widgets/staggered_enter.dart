import 'dart:math' as math;

import 'package:material_ui/material_ui.dart';

import '../motion/motion_rows.dart';
import '../motion/motion_scope.dart';
import '../motion/reduced_gate.dart';

/// `list.stagger`: the first screenful enters with a staggered fade and rise.
///
/// One controller for the whole list, never one per row, and never more rows
/// than the mode's `maxStaggered`: the catalogue's own limit is what keeps the
/// list from becoming a performance problem.
class StaggeredEnter extends StatefulWidget {
  const StaggeredEnter({
    super.key,
    required this.count,
    required this.builder,
  });

  final int count;
  final Widget Function(BuildContext context, int index) builder;

  @override
  State<StaggeredEnter> createState() => _StaggeredEnterState();
}

class _StaggeredEnterState extends State<StaggeredEnter>
    with SingleTickerProviderStateMixin {
  static const String _row = 'list.stagger';

  AnimationController? _controller;
  List<Animation<double>> _steps = const <Animation<double>>[];
  double _travel = 0;
  String? _pace;

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    _maybeRebuild();
  }

  @override
  void didUpdateWidget(covariant StaggeredEnter oldWidget) {
    super.didUpdateWidget(oldWidget);
    _maybeRebuild();
  }

  /// Replays when the pace or the reduced setting changes - and only then, so
  /// opening the keyboard or adding a row does not replay the whole list.
  void _maybeRebuild() {
    final String pace = '${context.modeName}|${context.reduceMotion}';
    if (pace == _pace) {
      return;
    }
    _pace = pace;
    _rebuild();
  }

  void _rebuild() {
    final MotionRowTokens row = rowTokens(_row);
    final bool reduced = context.reduceMotion;
    final Duration full = Duration(milliseconds: row.msFor(context.modeName));
    final int enterMs = gatedDuration(full: full, policy: row.reduced, reduced: reduced).inMilliseconds;
    final int staggerMs = reduced ? 0 : context.pace.staggerMs;
    final int animated = math.min(widget.count, context.pace.maxStaggered);
    final int total = enterMs + staggerMs * math.max(0, animated - 1);

    _controller?.dispose();
    _controller = null;
    _steps = const <Animation<double>>[];
    _travel = travelSurvives(policy: row.reduced, reduced: reduced)
        ? context.pace.travelOffset
        : 0;

    if (total <= 0 || animated <= 0) {
      return;
    }
    final AnimationController controller =
        AnimationController(vsync: this, duration: Duration(milliseconds: total));
    final List<Animation<double>> steps = <Animation<double>>[];
    for (int i = 0; i < animated; i++) {
      final double start = (i * staggerMs) / total;
      final double end = math.min(1.0, start + enterMs / total);
      steps.add(controller.drive(CurveTween(
        curve: Interval(start, end, curve: context.rowCurve(_row)),
      )));
    }
    _controller = controller;
    _steps = steps;
    controller.forward();
  }

  @override
  void dispose() {
    _controller?.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: List<Widget>.generate(widget.count, (int index) {
        final Widget child = widget.builder(context, index);
        if (_controller == null || index >= _steps.length) {
          return child;
        }
        final Animation<double> step = _steps[index];
        return AnimatedBuilder(
          animation: step,
          child: child,
          builder: (BuildContext context, Widget? child) {
            final double value = step.value.clamp(0.0, 1.0);
            return Opacity(
              opacity: value,
              child: Transform.translate(
                offset: Offset(0, _travel * (1 - value)),
                child: child,
              ),
            );
          },
        );
      }),
    );
  }
}
