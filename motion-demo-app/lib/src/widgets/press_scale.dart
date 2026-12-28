import 'package:material_ui/material_ui.dart';

import '../motion/motion_rows.dart';
import '../motion/motion_scope.dart';

/// `button.press`: the control scales to 0.97 and tints while a pointer is
/// down, over the row's own duration.
///
/// This is the one motion that survives reduced motion (`none` in the
/// catalogue): pointer feedback is not a vestibular trigger, so the gate leaves
/// its duration alone.
class PressScale extends StatefulWidget {
  const PressScale({
    super.key,
    required this.child,
    this.onTap,
    this.borderRadius = const BorderRadius.all(Radius.circular(16)),
    this.semanticLabel,
  });

  final Widget child;
  final VoidCallback? onTap;
  final BorderRadius borderRadius;
  final String? semanticLabel;

  @override
  State<PressScale> createState() => _PressScaleState();
}

class _PressScaleState extends State<PressScale> {
  bool _down = false;

  void _setDown(bool value) {
    if (_down == value) {
      return;
    }
    setState(() => _down = value);
  }

  @override
  Widget build(BuildContext context) {
    final Duration duration = context.rowDuration('button.press');
    final Curve curve = context.rowCurve('button.press');
    return Semantics(
      button: true,
      label: widget.semanticLabel,
      child: GestureDetector(
        behavior: HitTestBehavior.opaque,
        onTapDown: (_) => _setDown(true),
        onTapUp: (_) => _setDown(false),
        onTapCancel: () => _setDown(false),
        onTap: widget.onTap,
        child: AnimatedScale(
          scale: _down ? pressScale : 1.0,
          duration: duration,
          curve: curve,
          child: Stack(
            children: <Widget>[
              widget.child,
              Positioned.fill(
                child: IgnorePointer(
                  child: AnimatedOpacity(
                    opacity: _down ? 1 : 0,
                    duration: duration,
                    curve: curve,
                    child: DecoratedBox(
                      decoration: BoxDecoration(
                        color: const Color.fromRGBO(0, 0, 0, 0.06),
                        borderRadius: widget.borderRadius,
                      ),
                    ),
                  ),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
