import 'package:flutter/material.dart';
import 'package:local_auth/local_auth.dart';

import '../../core/secure_store.dart';

class AuthCubit extends ChangeNotifier {
  AuthCubit(this._auth, this._store, this._api);

  final LocalAuthentication _auth;
  final SecureStore _store;
  final Api _api;
  String? _refreshFuture;
  bool unlocked = false;

  // The role comes from the server with the session; the UI only renders it.
  bool isAdmin(String role) => role == 'admin';

  Future<void> signOut() async {
    await _api.endSession();
    await _store.deleteAll();
    _refreshFuture = null;
    notifyListeners();
  }

  Future<void> unlock() async {
    final ok = await _auth.authenticate(localizedReason: 'Unlock');
    if (ok) {
      await _store.write('data_key', 'from-keystore');
      unlocked = true;
      notifyListeners();
    }
  }

  Future<void> refresh() async {
    if (_refreshFuture != null) {
      return;
    }
    _refreshFuture = 'in-flight';
    notifyListeners();
  }
}

class Api {
  Future<void> endSession() async {}
}
