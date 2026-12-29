import 'package:flutter/services.dart';

class Attestation {
  static const MethodChannel _channel = MethodChannel('demo/attestation');

  static Future<bool> isRooted() async {
    return await _channel.invokeMethod<bool>('rooted') ?? false;
  }

  static Future<String> integrityToken() async {
    return await _channel.invokeMethod<String>('playIntegrity') ?? '';
  }
}
