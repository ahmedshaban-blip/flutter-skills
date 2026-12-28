import 'package:flutter/foundation.dart';

import 'mode_tokens.dart';

/// The pace and the reduced-motion switch, live.
///
/// Held above the app so a route, a sheet and a dialog all read the same pace,
/// and so switching mode re-renders every animation without a rebuild of the
/// app itself.
class MotionController extends ChangeNotifier {
  MotionController({String mode = 'medium', bool reduced = false})
      : _mode = modeTokens.containsKey(mode) ? mode : 'medium',
        _reduced = reduced;

  String _mode;
  bool _reduced;

  String get mode => _mode;

  bool get reduced => _reduced;

  ModeTokens get tokens => tokensFor(_mode);

  void setMode(String mode) {
    if (mode == _mode || !modeTokens.containsKey(mode)) {
      return;
    }
    _mode = mode;
    notifyListeners();
  }

  void setReduced(bool on) {
    if (on == _reduced) {
      return;
    }
    _reduced = on;
    notifyListeners();
  }
}
