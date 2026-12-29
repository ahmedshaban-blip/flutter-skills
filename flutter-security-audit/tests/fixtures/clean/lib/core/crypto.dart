import 'dart:convert';
import 'dart:math';

import 'package:crypto/crypto.dart';
import 'package:encrypt/encrypt.dart';

class Crypto {
  Crypto(this._key);

  final Key _key;

  static IV newIv() => IV.fromSecureRandom(16);

  String seal(List<int> bytes) {
    final encrypter = Encrypter(AES(_key, mode: AESMode.gcm));
    return encrypter.encryptBytes(bytes, iv: newIv()).base64;
  }

  static String checksum(List<int> bytes) => sha256.convert(bytes).toString();

  static String newToken() {
    return Random.secure().nextInt(1 << 32).toString();
  }
}
