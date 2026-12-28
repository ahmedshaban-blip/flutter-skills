// The mode, as a theme extension. Register one and every screen follows it.
//
//   ThemeData(extensions: const [MotionSpec.medium])
//   final motion = Theme.of(context).extension<MotionSpec>() ?? MotionSpec.medium;
//
// `lerp` blends every continuous field, so a theme change animates instead of
// jumping. Curves and counts step at the halfway point: a Curve is a function,
// not a number, and there is no honest way to blend two of them.
import 'package:material_ui/material_ui.dart';

@immutable
class MotionSpec extends ThemeExtension<MotionSpec> {
  const MotionSpec({
    required this.enter,
    required this.exit,
    required this.move,
    required this.curveIn,
    required this.curveOut,
    required this.distance,
    required this.scaleFrom,
    required this.stagger,
    required this.maxStaggered,
    required this.zoomMax,
    required this.parallaxFactor,
  });

  final Duration enter;
  final Duration exit;
  final Duration move;
  final Curve curveIn;
  final Curve curveOut;
  final double distance;
  final double scaleFrom;
  final Duration stagger;
  final int maxStaggered;
  final double zoomMax;
  final double parallaxFactor;

  static const calm = MotionSpec(
    enter: Duration(milliseconds: 250),
    exit: Duration(milliseconds: 200),
    move: Duration(milliseconds: 220),
    curveIn: Curves.easeOutCubic,
    curveOut: Curves.easeInCubic,
    distance: 8,
    scaleFrom: 0.96,
    stagger: Duration.zero,
    maxStaggered: 1,
    zoomMax: 2.5,
    parallaxFactor: 0,
  );

  static const medium = MotionSpec(
    enter: Duration(milliseconds: 600),
    exit: Duration(milliseconds: 400),
    move: Duration(milliseconds: 320),
    curveIn: Curves.easeOutCubic,
    curveOut: Curves.easeInCubic,
    distance: 16,
    scaleFrom: 0.92,
    stagger: Duration(milliseconds: 35),
    maxStaggered: 5,
    zoomMax: 3,
    parallaxFactor: 0.15,
  );

  static const bold = MotionSpec(
    enter: Duration(milliseconds: 950),
    exit: Duration(milliseconds: 500),
    move: Duration(milliseconds: 450),
    curveIn: Curves.easeOutQuint,
    curveOut: Curves.easeInCubic,
    distance: 26,
    scaleFrom: 0.85,
    stagger: Duration(milliseconds: 55),
    maxStaggered: 6,
    zoomMax: 4,
    parallaxFactor: 0.3,
  );

  @override
  MotionSpec copyWith({
    Duration? enter,
    Duration? exit,
    Duration? move,
    Curve? curveIn,
    Curve? curveOut,
    double? distance,
    double? scaleFrom,
    Duration? stagger,
    int? maxStaggered,
    double? zoomMax,
    double? parallaxFactor,
  }) {
    return MotionSpec(
      enter: enter ?? this.enter,
      exit: exit ?? this.exit,
      move: move ?? this.move,
      curveIn: curveIn ?? this.curveIn,
      curveOut: curveOut ?? this.curveOut,
      distance: distance ?? this.distance,
      scaleFrom: scaleFrom ?? this.scaleFrom,
      stagger: stagger ?? this.stagger,
      maxStaggered: maxStaggered ?? this.maxStaggered,
      zoomMax: zoomMax ?? this.zoomMax,
      parallaxFactor: parallaxFactor ?? this.parallaxFactor,
    );
  }

  @override
  MotionSpec lerp(ThemeExtension<MotionSpec>? other, double t) {
    if (other is! MotionSpec) return this;
    return MotionSpec(
      enter: _lerpDuration(enter, other.enter, t),
      exit: _lerpDuration(exit, other.exit, t),
      move: _lerpDuration(move, other.move, t),
      curveIn: t < 0.5 ? curveIn : other.curveIn,
      curveOut: t < 0.5 ? curveOut : other.curveOut,
      distance: _lerpDouble(distance, other.distance, t),
      scaleFrom: _lerpDouble(scaleFrom, other.scaleFrom, t),
      stagger: _lerpDuration(stagger, other.stagger, t),
      maxStaggered: t < 0.5 ? maxStaggered : other.maxStaggered,
      zoomMax: _lerpDouble(zoomMax, other.zoomMax, t),
      parallaxFactor: _lerpDouble(parallaxFactor, other.parallaxFactor, t),
    );
  }
}

Duration _lerpDuration(Duration a, Duration b, double t) => Duration(
      microseconds: (a.inMicroseconds + (b.inMicroseconds - a.inMicroseconds) * t).round(),
    );

double _lerpDouble(double a, double b, double t) => a + (b - a) * t;
