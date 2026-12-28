import 'package:material_ui/material_ui.dart';

import '../../motion/mode_tokens.dart';
import '../../motion/motion_scope.dart';

/// What the menu's "About these numbers" opens: the pace the screen is running
/// at, printed from the token file rather than retyped.
Future<void> showNumbersDialog(BuildContext context) {
  final ModeTokens pace = tokensFor(context.modeName);
  return showDialog<void>(
    context: context,
    builder: (BuildContext context) => AlertDialog(
      title: const Text('These numbers'),
      content: Text(
        'Mode: ${pace.name}\n'
        'enter ${pace.enterMs} ms · exit ${pace.exitMs} ms · move ${pace.moveMs} ms\n'
        'travel ${pace.travel} px · scale from ${pace.scaleFrom}\n'
        'stagger ${pace.staggerMs} ms, up to ${pace.maxStaggered} rows\n\n'
        'Each row on this screen takes its own duration from the same table in the '
        'skill: nav.push, list.stagger, overlay.sheet, overlay.dialog, overlay.menu, '
        'button.press, state.success and media.image-fade.',
      ),
      actions: <Widget>[
        TextButton(
          onPressed: () => Navigator.of(context).pop(),
          child: const Text('Close'),
        ),
      ],
    ),
  );
}
