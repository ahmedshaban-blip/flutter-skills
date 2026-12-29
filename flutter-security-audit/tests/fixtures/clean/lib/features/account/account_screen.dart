import 'package:flutter/material.dart';
import 'package:local_auth/local_auth.dart';

class AccountScreen extends StatelessWidget {
  const AccountScreen({super.key, required this.auth, required this.api});

  final LocalAuthentication auth;
  final AccountApi api;

  Future<void> changePassword(String next) async {
    final ok = await auth.authenticate(localizedReason: 'Change password');
    if (!ok) {
      return;
    }
    await api.changePassword(next);
  }

  Future<void> deleteAccount() async {
    final ok = await auth.authenticate(localizedReason: 'Delete account');
    if (!ok) {
      return;
    }
    await api.deleteAccount();
  }

  @override
  Widget build(BuildContext context) {
    return const Scaffold(body: Text('Account'));
  }
}

class AccountApi {
  Future<void> changePassword(String next) async {}
  Future<void> deleteAccount() async {}
}
