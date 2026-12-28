import 'package:flutter/foundation.dart';

/// One catalogue row, with the three durations the catalogue gives it.
///
/// Mirrors `flutter-motion-design/references/catalogue.md`. The row owns its
/// duration for each mode, its curve and what reduced motion does to it; the
/// app only supplies the geometry the row's own sentence describes.
@immutable
class MotionRowTokens {
  const MotionRowTokens({
    required this.id,
    required this.calmMs,
    required this.mediumMs,
    required this.boldMs,
    required this.curve,
    required this.reduced,
  });

  /// The catalogue id, exactly as `references/catalogue.md` writes it.
  final String id;

  final int calmMs;
  final int mediumMs;
  final int boldMs;

  /// The catalogue's curve name; `motion_curves.dart` maps it to a [Curve].
  final String curve;

  /// `instant`, `fade` or `none`, from the catalogue's reduced column.
  final String reduced;

  /// This row's duration in [mode]. A row the mode does not use reads 0.
  int msFor(String mode) => switch (mode) {
        'calm' => calmMs,
        'medium' => mediumMs,
        'bold' => boldMs,
        _ => mediumMs,
      };
}

/// Every row this screen animates, one line each, in catalogue order.
const List<MotionRowTokens> motionRows = <MotionRowTokens>[
  MotionRowTokens(id: 'nav.push', calmMs: 250, mediumMs: 600, boldMs: 1200, curve: 'outCubic', reduced: 'instant'),
  MotionRowTokens(id: 'nav.pop', calmMs: 200, mediumMs: 400, boldMs: 800, curve: 'inCubic', reduced: 'instant'),
  MotionRowTokens(id: 'list.stagger', calmMs: 0, mediumMs: 450, boldMs: 900, curve: 'outCubic', reduced: 'fade'),
  MotionRowTokens(id: 'overlay.sheet', calmMs: 260, mediumMs: 600, boldMs: 1200, curve: 'outCubic', reduced: 'instant'),
  MotionRowTokens(id: 'overlay.dialog', calmMs: 250, mediumMs: 600, boldMs: 1200, curve: 'outBack', reduced: 'fade'),
  MotionRowTokens(id: 'overlay.menu', calmMs: 100, mediumMs: 150, boldMs: 300, curve: 'outCubic', reduced: 'instant'),
  MotionRowTokens(id: 'button.press', calmMs: 80, mediumMs: 120, boldMs: 240, curve: 'outCubic', reduced: 'none'),
  MotionRowTokens(id: 'state.success', calmMs: 150, mediumMs: 220, boldMs: 440, curve: 'outBack', reduced: 'instant'),
  MotionRowTokens(id: 'media.image-fade', calmMs: 150, mediumMs: 220, boldMs: 440, curve: 'outCubic', reduced: 'instant'),
];

/// The row for [id]. A row the app animates but did not list is a bug, not a
/// default: the throw names the id so it is obvious which one is missing.
MotionRowTokens rowTokens(String id) {
  for (final MotionRowTokens row in motionRows) {
    if (row.id == id) {
      return row;
    }
  }
  throw ArgumentError.value(id, 'id', 'not a row this app animates');
}

/// Not a motion: how long a confirmation stays on screen before it goes. It
/// lives beside the tokens so no widget names a duration of its own.
const Duration confirmationHold = Duration(milliseconds: 1600);

/// Geometry the catalogue states in the row's own sentence, so the app does not
/// invent it: `button.press` says "scale 0.97", `overlay.dialog` says "scales
/// 0.92 to 1", `overlay.sheet` says "slides up from 24 px below".
const double pressScale = 0.97;
const double dialogScaleFrom = 0.92;
const double sheetRisePx = 24;
