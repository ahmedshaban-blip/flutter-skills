import 'package:material_ui/material_ui.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:motion_demo/src/motion/motion_controller.dart';
import 'package:motion_demo/src/motion/motion_scope.dart';

void main() {
  testWidgets('the gate reads MediaQuery.disableAnimations, not a private flag',
      (WidgetTester tester) async {
    late Duration normal;
    late Duration gated;

    Widget probe() => Builder(
          builder: (BuildContext context) {
            final Duration duration = context.rowDuration('nav.push');
            if (context.reduceMotion) {
              gated = duration;
            } else {
              normal = duration;
            }
            return const SizedBox.shrink();
          },
        );

    await tester.pumpWidget(
      MotionScope(
        controller: MotionController(),
        child: MediaQuery(
          data: const MediaQueryData(),
          child: probe(),
        ),
      ),
    );
    expect(normal, isNot(Duration.zero));

    await tester.pumpWidget(
      MotionScope(
        controller: MotionController(),
        child: MediaQuery(
          data: const MediaQueryData(disableAnimations: true),
          child: probe(),
        ),
      ),
    );
    expect(gated, Duration.zero);
  });

  testWidgets('a fade row keeps a short fade under reduced motion',
      (WidgetTester tester) async {
    late Duration duration;
    await tester.pumpWidget(
      MotionScope(
        controller: MotionController(),
        child: MediaQuery(
          data: const MediaQueryData(disableAnimations: true),
          child: Builder(
            builder: (BuildContext context) {
              duration = context.rowDuration('list.stagger');
              return const SizedBox.shrink();
            },
          ),
        ),
      ),
    );
    expect(duration, const Duration(milliseconds: 100));
  });

  testWidgets('switching mode changes the duration a widget reads',
      (WidgetTester tester) async {
    final MotionController controller = MotionController();
    final List<Duration> seen = <Duration>[];

    Widget probe() => MotionScope(
          controller: controller,
          child: MediaQuery(
            data: const MediaQueryData(),
            child: Builder(
              builder: (BuildContext context) {
                seen.add(context.rowDuration('nav.push'));
                return const SizedBox.shrink();
              },
            ),
          ),
        );

    await tester.pumpWidget(probe());
    controller.setMode('bold');
    await tester.pumpWidget(probe());

    expect(seen.first.inMilliseconds, lessThan(seen.last.inMilliseconds));
  });
}
