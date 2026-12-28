import 'package:material_ui/material_ui.dart';

import '../motion/mode_tokens.dart';
import '../motion/motion_controller.dart';

/// The pace dial: calm / medium / bold, and the reduced-motion switch, both
/// live. The numbers under it are read from the token file, so what is written
/// here is always what the screen is doing.
class MotionBar extends StatelessWidget {
  const MotionBar({super.key, required this.controller});

  final MotionController controller;

  static String _label(String mode) => mode[0].toUpperCase() + mode.substring(1);

  @override
  Widget build(BuildContext context) {
    final ThemeData theme = Theme.of(context);
    final ModeTokens pace = tokensFor(controller.mode);
    final bool systemReduced = MediaQuery.maybeOf(context)?.disableAnimations ?? false;

    return Material(
      color: theme.colorScheme.surface,
      elevation: 8,
      child: SafeArea(
        top: false,
        child: Padding(
          padding: const EdgeInsets.fromLTRB(16, 10, 16, 12),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: <Widget>[
              SegmentedButton<String>(
                showSelectedIcon: false,
                segments: <ButtonSegment<String>>[
                  for (final String mode in modeNames)
                    ButtonSegment<String>(value: mode, label: Text(_label(mode))),
                ],
                selected: <String>{controller.mode},
                onSelectionChanged: (Set<String> selection) =>
                    controller.setMode(selection.first),
              ),
              const SizedBox(height: 6),
              Text(
                'enter ${pace.enterMs} ms · travel ${pace.travel} px · '
                'stagger ${pace.staggerMs} ms · scale from ${pace.scaleFrom}',
                style: theme.textTheme.bodySmall,
              ),
              SwitchListTile(
                dense: true,
                contentPadding: EdgeInsets.zero,
                value: controller.reduced,
                onChanged: controller.setReduced,
                title: const Text('Reduced motion'),
                subtitle: Text(
                  systemReduced
                      ? 'the system setting is on too, so this app is reduced either way'
                      : 'for this app only: the change lands, the travel goes',
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
