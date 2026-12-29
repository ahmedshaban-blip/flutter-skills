import 'dart:convert';
import 'dart:math';

import 'package:crypto/crypto.dart';
import 'package:encrypt/encrypt.dart';
import 'package:flutter/services.dart';

class Crypto {
  static final _key = Key.fromUtf8('demo-static-key-0001');
  static final _iv = IV.fromUtf8('0000000000000000');

  static String encryptPassword(String password) {
    final encrypter = Encrypter(AES(_key, mode: AESMode.ecb));
    return encrypter.encrypt(password, iv: _iv).base64;
  }

  static String hashPassword(String password) {
    return md5.convert(utf8.encode(password)).toString();
  }

  static String newToken() {
    final random = Random();
    return random.nextInt(1 << 32).toString();
  }

  static Future<ByteData> loadKey() async {
    return rootBundle.load('assets/enc.key');
  }
}
