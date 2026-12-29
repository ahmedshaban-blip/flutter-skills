import 'dart:io';

import 'package:shared_preferences/shared_preferences.dart';

class Prefs {
  Prefs(this._prefs);

  final SharedPreferences _prefs;

  Future<void> saveSession(String token) async {
    await _prefs.setString('auth_token', token);
  }

  Future<void> cacheResponse(String body, String token) async {
    final dir = Directory.systemTemp;
    await File('${dir.path}/cache.json').writeAsString(body);
    final headers = {'authorization': token};
    await File('${dir.path}/headers.json').writeAsString(headers.toString());
  }
}
