import 'package:flutter_test/flutter_test.dart';
import 'package:motion_demo/src/motion/reduced_gate.dart';

void main() {
  const Duration full = Duration(milliseconds: 600);

  test('instant keeps the state change and drops the motion', () {
    expect(gatedDuration(full: full, policy: 'instant', reduced: true), Duration.zero);
  });

  test('fade becomes the skill\'s 100 ms cross-fade', () {
    expect(
      gatedDuration(full: full, policy: 'fade', reduced: true),
      const Duration(milliseconds: reducedFadeMs),
    );
    expect(reducedFadeMs, 100);
  });

  test('none is left alone: pointer feedback is not a trigger', () {
    expect(gatedDuration(full: full, policy: 'none', reduced: true), full);
  });

  test('nothing changes when reduced motion is off', () {
    for (final String policy in <String>['instant', 'fade', 'none']) {
      expect(gatedDuration(full: full, policy: policy, reduced: false), full);
    }
  });

  test('travel survives only for none', () {
    expect(travelSurvives(policy: 'instant', reduced: true), isFalse);
    expect(travelSurvives(policy: 'fade', reduced: true), isFalse);
    expect(travelSurvives(policy: 'none', reduced: true), isTrue);
    expect(travelSurvives(policy: 'instant', reduced: false), isTrue);
  });
}
