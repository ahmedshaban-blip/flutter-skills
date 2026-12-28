// gesture.scroll-spring - ScrollSpringSimulation inside a custom ScrollPhysics.
// This is where a spring belongs: the ballistic settle after a fling, not a
// curve wrapped around a list.
import 'package:material_ui/material_ui.dart';
import 'package:flutter/physics.dart';

class SpringyScrollPhysics extends ScrollPhysics {
  const SpringyScrollPhysics({super.parent});

  @override
  SpringyScrollPhysics applyTo(ScrollPhysics? ancestor) => SpringyScrollPhysics(parent: buildParent(ancestor));

  @override
  Simulation? createBallisticSimulation(ScrollMetrics position, double velocity) {
    if (velocity.abs() < tolerance.velocity) return null;
    // withDurationAndBounce survives changes to the spring formula; stiffness
    // and damping constants do not.
    return ScrollSpringSimulation(
      const SpringDescription.withDurationAndBounce(
        duration: Duration(milliseconds: 500),
        bounce: 0.2,
      ),
      position.pixels,
      position.pixels + velocity * 0.2,
      velocity,
    );
  }
}

class SpringyList extends StatelessWidget {
  const SpringyList({super.key});

  @override
  Widget build(BuildContext context) {
    return ListView.builder(
      physics: const SpringyScrollPhysics(parent: BouncingScrollPhysics()),
      itemCount: 40,
      itemBuilder: (context, i) => ListTile(title: Text('Row $i')),
    );
  }
}
