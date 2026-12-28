import 'package:flutter_test/flutter_test.dart';
import 'package:motion_demo/src/motion/mode_tokens.dart';
import 'package:motion_demo/src/motion/motion_curves.dart';
import 'package:motion_demo/src/motion/motion_rows.dart';

void main() {
  test('every row has a unique id and a duration for every mode', () {
    final Set<String> ids = <String>{};
    for (final MotionRowTokens row in motionRows) {
      expect(ids.add(row.id), isTrue, reason: 'duplicate id ${row.id}');
      expect(row.msFor('calm'), row.calmMs);
      expect(row.msFor('medium'), row.mediumMs);
      expect(row.msFor('bold'), row.boldMs);
      expect(row.calmMs, greaterThanOrEqualTo(0));
      expect(row.mediumMs, greaterThanOrEqualTo(0));
      expect(row.boldMs, greaterThanOrEqualTo(0));
    }
  });

  test('the screen animates every interaction it shows', () {
    final Set<String> ids = motionRows.map((MotionRowTokens row) => row.id).toSet();
    for (final String required in <String>[
      'nav.push',
      'list.stagger',
      'overlay.sheet',
      'overlay.dialog',
      'overlay.menu',
      'button.press',
      'state.success',
      'media.image-fade',
    ]) {
      expect(ids, contains(required));
    }
  });

  test('every row has a curve Flutter knows and a real reduced outcome', () {
    for (final MotionRowTokens row in motionRows) {
      expect(() => curveFor(row.curve), returnsNormally, reason: row.id);
      expect(<String>['instant', 'fade', 'none'], contains(row.reduced), reason: row.id);
    }
  });

  test('an unknown row is an error, not a silent default', () {
    expect(() => rowTokens('nav.teleport'), throwsArgumentError);
  });

  test('the geometry the catalogue states is the geometry the app uses', () {
    expect(pressScale, 0.97);
    expect(dialogScaleFrom, 0.92);
    expect(sheetRisePx, 24);
  });

  test('an unknown curve name is an error too', () {
    expect(() => curveFor('outWobble'), throwsArgumentError);
    expect(curveFor('outBack'), isNotNull);
    for (final String name in <String>['outCubic', 'inCubic', 'outBack', 'fastOutSlowIn']) {
      expect(() => curveFor(name), returnsNormally);
    }
    expect(tokensFor('medium').name, 'medium');
  });
}
