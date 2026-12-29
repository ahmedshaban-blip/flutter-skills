import 'package:flutter/material.dart';
import 'package:local_auth/local_auth.dart';
import 'package:shared_preferences/shared_preferences.dart';

class AuthCubit extends ChangeNotifier {
  AuthCubit(this._prefs, this._auth);

  final SharedPreferences _prefs;
  final LocalAuthentication _auth;
  String? _refreshToken;
  bool unlocked = false;

  Future<void> signOut() async {
    notifyListeners();
  }

  bool get isAdmin {
    final role = _prefs.getString('role');
    if (role == 'admin') {
      return true;
    }
    return false;
  }

  Future<void> unlock() async {
    final ok = await _auth.authenticate(localizedReason: 'Unlock');
    if (ok) {
      unlocked = true;
      notifyListeners();
    }
  }

  Future<void> refresh() async {
    _refreshToken = await _prefs.getString('refresh');
    notifyListeners();
  }
}
