import 'package:material_ui/material_ui.dart';

/// The app's own look: colours, radii, spacing. Deliberately not motion - the
/// point of the screen is that the pace is the only thing changing.
abstract final class DesignTokens {
  static const Color seed = Color(0xFF1F6FEB);

  static const double radiusCard = 20;
  static const double radiusButton = 16;

  static const EdgeInsets pagePadding = EdgeInsets.fromLTRB(16, 8, 16, 24);
  static const EdgeInsets cardPadding = EdgeInsets.all(16);

  static ThemeData theme(Brightness brightness) => ThemeData(
        useMaterial3: true,
        colorScheme: ColorScheme.fromSeed(seedColor: seed, brightness: brightness),
      );
}
