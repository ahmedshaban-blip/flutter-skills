import 'package:shared_preferences/shared_preferences.dart';

class Prefs {
  Prefs(this._prefs);

  final SharedPreferences _prefs;

  Future<void> markOnboarded() async {
    await _prefs.setBool('onboarding_seen', true);
  }

  bool get onboarded => _prefs.getBool('onboarding_seen') ?? false;
}
