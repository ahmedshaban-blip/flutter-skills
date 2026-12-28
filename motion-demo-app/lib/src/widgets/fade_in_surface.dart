import 'dart:async';

import 'package:material_ui/material_ui.dart';

import '../motion/motion_scope.dart';

/// `media.image-fade`: the decoded surface fades in over its placeholder.
///
/// The delay stands in for decoding; it is not a motion number, which is why it
/// is the only duration this app names itself.
class FadeInSurface extends StatefulWidget {
  const FadeInSurface({
    super.key,
    required this.child,
    required this.placeholder,
    this.decodeDelayMs = 350,
  });

  final Widget child;
  final Widget placeholder;
  final int decodeDelayMs;

  @override
  State<FadeInSurface> createState() => _FadeInSurfaceState();
}

class _FadeInSurfaceState extends State<FadeInSurface>
    with SingleTickerProviderStateMixin {
  static const String _row = 'media.image-fade';

  AnimationController? _controller;
  Timer? _timer;

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    final Duration duration = context.rowDuration(_row);
    final AnimationController? existing = _controller;
    if (existing == null) {
      _controller = AnimationController(vsync: this, duration: duration);
      _timer = Timer(Duration(milliseconds: widget.decodeDelayMs), _reveal);
    } else if (existing.duration != duration) {
      existing.duration = duration;
    }
  }

  void _reveal() {
    if (!mounted) {
      return;
    }
    _controller?.forward();
  }

  @override
  void dispose() {
    _timer?.cancel();
    _controller?.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final AnimationController? controller = _controller;
    return Stack(
      fit: StackFit.expand,
      children: <Widget>[
        widget.placeholder,
        if (controller == null) widget.child else FadeTransition(opacity: controller, child: widget.child),
      ],
    );
  }
}
