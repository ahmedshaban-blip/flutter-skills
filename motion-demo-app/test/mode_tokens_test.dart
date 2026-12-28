import 'package:flutter_test/flutter_test.dart';
import 'package:motion_demo/src/motion/mode_tokens.dart';
import 'package:motion_demo/src/motion/motion_controller.dart';

void main() {
  test('the table has the three modes, in the skill\'s order', () {
    expect(modeNames, <String>['calm', 'medium', 'bold']);
    expect(modeTokens.keys.toList(), modeNames);
  });

  test('every mode is internally consistent', () {
    for (final String name in modeNames) {
      final ModeTokens tokens = tokensFor(name);
      expect(tokens.name, name);
      expect(tokens.enter, Duration(milliseconds: tokens.enterMs));
      expect(tokens.exit, Duration(milliseconds: tokens.exitMs));
      expect(tokens.move, Duration(milliseconds: tokens.moveMs));
      expect(tokens.stagger, Duration(milliseconds: tokens.staggerMs));
      expect(tokens.enterMs, greaterThan(0));
      expect(tokens.exitMs, greaterThan(0));
      expect(tokens.moveMs, greaterThan(0));
      expect(tokens.travel, greaterThanOrEqualTo(0));
      expect(tokens.scaleFrom, inInclusiveRange(0.0, 1.0));
      expect(tokens.maxStaggered, greaterThanOrEqualTo(1));
      expect(tokens.travelOffset, tokens.travel.toDouble());
    }
  });

  test('the modes are ordered from the calmest to the boldest', () {
    final ModeTokens calm = tokensFor('calm');
    final ModeTokens medium = tokensFor('medium');
    final ModeTokens bold = tokensFor('bold');
    expect(calm.enterMs, lessThan(medium.enterMs));
    expect(medium.enterMs, lessThan(bold.enterMs));
    expect(calm.travel, lessThan(medium.travel));
    expect(medium.travel, lessThan(bold.travel));
    expect(calm.staggerMs, lessThan(medium.staggerMs));
    expect(medium.staggerMs, lessThan(bold.staggerMs));
    expect(bold.scaleFrom, lessThan(calm.scaleFrom));
  });

  test('an unknown mode falls back to the product default, not to a crash', () {
    expect(tokensFor('loud').name, 'medium');
  });

  test('the controller notifies once per real change and ignores noise', () {
    final MotionController controller = MotionController();
    int notifications = 0;
    controller.addListener(() => notifications++);

    expect(controller.mode, 'medium');
    expect(controller.reduced, isFalse);

    controller.setMode('bold');
    expect(controller.mode, 'bold');
    expect(controller.tokens.name, 'bold');

    controller.setMode('bold');
    controller.setMode('nonsense');
    controller.setReduced(false);
    expect(notifications, 1);

    controller.setReduced(true);
    expect(controller.reduced, isTrue);
    expect(notifications, 2);
  });
}
