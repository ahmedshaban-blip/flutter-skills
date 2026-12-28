import 'package:flutter/widgets.dart';

import 'mode_tokens.dart';
import 'motion_controller.dart';
import 'motion_curves.dart';
import 'motion_rows.dart';
import 'reduced_gate.dart';

/// Puts the live [MotionController] above the app, routes included, and
/// rebuilds whatever reads it when the mode or the reduced switch changes.
class MotionScope extends InheritedNotifier<MotionController> {
  const MotionScope({
    super.key,
    required MotionController controller,
    required super.child,
  }) : super(notifier: controller);

  static MotionController of(BuildContext context) {
    final MotionScope? scope = context.dependOnInheritedWidgetOfExactType<MotionScope>();
    assert(scope != null, 'MotionScope is missing above this widget');
    return scope!.notifier!;
  }
}

/// How a widget asks for a duration: by catalogue row, gated for reduced
/// motion. There is no second way, and no literal at the call site.
extension MotionLookup on BuildContext {
  MotionController get motion => MotionScope.of(this);

  ModeTokens get pace => MotionScope.of(this).tokens;

  String get modeName => MotionScope.of(this).mode;

  /// The skill's one gate: `MediaQuery.disableAnimations`. The app's own switch
  /// feeds the same value, so a widget never has to know which of the two
  /// turned it on, and the system setting keeps working on its own.
  bool get reduceMotion => MediaQuery.maybeOf(this)?.disableAnimations ?? false;

  /// The duration of [rowId] in the current mode, after the reduced-motion gate.
  Duration rowDuration(String rowId) {
    final MotionRowTokens row = rowTokens(rowId);
    return gatedDuration(
      full: Duration(milliseconds: row.msFor(modeName)),
      policy: row.reduced,
      reduced: reduceMotion,
    );
  }

  /// The curve the catalogue names for [rowId].
  Curve rowCurve(String rowId) => curveFor(rowTokens(rowId).curve);

  /// Whether [rowId] keeps its travel and scale under the current setting.
  bool rowTravels(String rowId) =>
      travelSurvives(policy: rowTokens(rowId).reduced, reduced: reduceMotion);
}
