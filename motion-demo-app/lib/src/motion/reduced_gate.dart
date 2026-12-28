/// The skill's reduced-motion gate: one flag, three outcomes.
///
/// From `flutter-motion-design/references/policy.md`, section "## Reduced
/// motion". `instant` keeps the state change and drops the travel, scale,
/// stagger and loop. `fade` replaces the travel with a short cross-fade.
/// `none` leaves the motion alone, because pointer feedback and focus rings are
/// not vestibular triggers.
const int reducedFadeMs = 100;

/// What reduced motion turns a row's duration into.
Duration gatedDuration({
  required Duration full,
  required String policy,
  required bool reduced,
}) {
  if (!reduced) {
    return full;
  }
  return switch (policy) {
    'instant' => Duration.zero,
    'fade' => const Duration(milliseconds: reducedFadeMs),
    _ => full,
  };
}

/// Whether a row's travel and scale survive the gate.
bool travelSurvives({required String policy, required bool reduced}) =>
    !reduced || policy == 'none';

/// A human label for a reduced outcome, used on the settings row.
String describePolicy(String policy) => switch (policy) {
      'instant' => 'the change lands at once, no travel',
      'fade' => 'a ${reducedFadeMs}ms cross-fade replaces the travel',
      'none' => 'unchanged: pointer feedback is not a trigger',
      _ => policy,
    };
