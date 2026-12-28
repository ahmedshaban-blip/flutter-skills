// gesture.custom-simulation - a Simulation of your own, driven by
// AnimationController.unbounded. Use one when the motion has to follow a
// physical rule (decay, attraction, spring) rather than a curve.
import 'dart:math' as math;

import 'package:material_ui/material_ui.dart';
import 'package:flutter/physics.dart';

/// Exponential decay from an initial velocity: x(t) = v0 * (1 - e^(-k t)) / k.
class DecaySimulation extends Simulation {
  DecaySimulation({required this.start, required this.velocity, this.k = 4});

  final double start;
  final double velocity;
  final double k;

  @override
  double x(double time) => start + velocity * (1 - math.exp(-k * time)) / k;

  @override
  double dx(double time) => velocity * math.exp(-k * time);

  @override
  bool isDone(double time) => dx(time).abs() < 1;
}

class DecaySlider extends StatefulWidget {
  const DecaySlider({super.key});

  @override
  State<DecaySlider> createState() => _DecaySliderState();
}

class _DecaySliderState extends State<DecaySlider> with SingleTickerProviderStateMixin {
  late final AnimationController _controller = AnimationController.unbounded(vsync: this);

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      onTap: () => _controller.animateWith(DecaySimulation(start: 0, velocity: 600)),
      child: AnimatedBuilder(
        animation: _controller,
        builder: (context, child) => Transform.translate(offset: Offset(_controller.value, 0), child: child),
        child: const SizedBox(height: 48, width: 48, child: Card()),
      ),
    );
  }
}
