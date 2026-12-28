import 'package:flutter/foundation.dart';

/// The skill's mode table, as the app's only source of pace.
///
/// Mirrors `flutter-motion-design/references/policy.md`, section "## Modes".
/// Nothing else in this app holds a duration, a distance or a scale: if a
/// number here is wrong, the whole screen is wrong, and
/// `flutter-motion-design/tests/test_app_tokens.py` fails when this file and
/// the skill's table disagree.
@immutable
class ModeTokens {
  const ModeTokens({
    required this.name,
    required this.enterMs,
    required this.exitMs,
    required this.moveMs,
    required this.travel,
    required this.scaleFrom,
    required this.staggerMs,
    required this.maxStaggered,
    required this.hero,
  });

  /// The mode's own name, as the skill's table spells it.
  final String name;

  /// How long a screen enters, in milliseconds.
  final int enterMs;

  /// How long a screen leaves, in milliseconds.
  final int exitMs;

  /// The generic move: a control, a card, a state change inside a screen.
  final int moveMs;

  /// Travel distance in logical pixels.
  final int travel;

  /// The scale a thing starts at when it scales in.
  final double scaleFrom;

  /// Gap between two staggered items, in milliseconds.
  final int staggerMs;

  /// How many items a stagger may touch before the rest simply appear.
  final int maxStaggered;

  /// Whether this mode allows a hero moment on a screen.
  final bool hero;

  Duration get enter => Duration(milliseconds: enterMs);

  Duration get exit => Duration(milliseconds: exitMs);

  Duration get move => Duration(milliseconds: moveMs);

  Duration get stagger => Duration(milliseconds: staggerMs);

  double get travelOffset => travel.toDouble();
}

/// The three modes, in the order the skill's table lists them.
const List<String> modeNames = <String>['calm', 'medium', 'bold'];

/// The table itself. One line per mode so it can be read against the skill's.
const Map<String, ModeTokens> modeTokens = <String, ModeTokens>{
  'calm': ModeTokens(name: 'calm', enterMs: 250, exitMs: 200, moveMs: 220, travel: 8, scaleFrom: 0.96, staggerMs: 0, maxStaggered: 1, hero: false),
  'medium': ModeTokens(name: 'medium', enterMs: 600, exitMs: 400, moveMs: 320, travel: 16, scaleFrom: 0.92, staggerMs: 35, maxStaggered: 5, hero: true),
  'bold': ModeTokens(name: 'bold', enterMs: 1200, exitMs: 800, moveMs: 640, travel: 32, scaleFrom: 0.80, staggerMs: 70, maxStaggered: 6, hero: true),
};

/// The pace for a mode name. Unknown names fall back to the product default.
ModeTokens tokensFor(String mode) => modeTokens[mode] ?? modeTokens['medium']!;
