import 'package:flutter/animation.dart';

/// The catalogue names a curve; the app maps that name to Flutter's own curve.
///
/// No call site chooses a curve, and a name the catalogue has but this map does
/// not is a bug the tests catch rather than a silent fallback.
const Map<String, Curve> _curves = <String, Curve>{
  'outCubic': Curves.easeOutCubic,
  'inCubic': Curves.easeInCubic,
  'inOutCubic': Curves.easeInOutCubic,
  'outBack': Curves.easeOutBack,
  'fastOutSlowIn': Curves.fastOutSlowIn,
  'linear': Curves.linear,
};

/// The curve for a catalogue curve name.
Curve curveFor(String name) {
  final Curve? curve = _curves[name];
  if (curve == null) {
    throw ArgumentError.value(name, 'name', 'no Flutter curve for this catalogue name');
  }
  return curve;
}
