import 'package:flutter/services.dart';

Future<void> protectScreen() async {
  await SystemChannels.platform.invokeMethod<void>(
    'SystemChrome.setFlags',
    <String, dynamic>{'FLAG_SECURE': true},
  );
}
