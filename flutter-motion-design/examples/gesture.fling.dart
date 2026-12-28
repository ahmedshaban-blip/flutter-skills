// gesture.fling - VelocityTracker turns a pointer path into a velocity, and the
// release hands that velocity to a simulation so the movement continues instead
// of restarting. A bounded controller cannot do this: unbounded is required.
import 'package:material_ui/material_ui.dart';
import 'package:flutter/physics.dart';
import 'package:flutter/gestures.dart';

class FlingCard extends StatefulWidget {
  const FlingCard({super.key});

  @override
  State<FlingCard> createState() => _FlingCardState();
}

class _FlingCardState extends State<FlingCard> with SingleTickerProviderStateMixin {
  late final AnimationController _controller = AnimationController.unbounded(vsync: this);
  final VelocityTracker _tracker = VelocityTracker.withKind(PointerDeviceKind.touch);
  double _offset = 0;

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      onPanStart: (details) {
        _controller.stop();
        _tracker.addPosition(details.sourceTimeStamp ?? Duration.zero, details.globalPosition);
      },
      onPanUpdate: (details) {
        _tracker.addPosition(details.sourceTimeStamp ?? Duration.zero, details.globalPosition);
        setState(() => _offset += details.delta.dy);
      },
      onPanEnd: (details) {
        final velocity = _tracker.getVelocity().pixelsPerSecond.dy;
        // FrictionSimulation decays the velocity; the drag coefficient is the
        // framework's own default for a free fling.
        _controller
          ..value = _offset
          ..animateWith(FrictionSimulation(0.135, _offset, velocity));
        _offset = 0;
      },
      child: AnimatedBuilder(
        animation: _controller,
        builder: (context, child) => Transform.translate(
          offset: Offset(0, _controller.isAnimating ? _controller.value : _offset),
          child: child,
        ),
        child: const Card(child: SizedBox(height: 120, width: 220, child: Center(child: Text('Fling me')))),
      ),
    );
  }
}
