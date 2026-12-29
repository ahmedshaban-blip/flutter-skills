import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

class AccountScreen extends StatelessWidget {
  const AccountScreen({super.key, required this.sessionToken});

  final String sessionToken;

  Future<void> changePassword(String next) async {
    await _submit(next);
  }

  Future<void> _submit(String next) async {}

  void copyToken() {
    Clipboard.setData(ClipboardData(text: sessionToken));
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(body: Text(sessionToken));
  }
}
