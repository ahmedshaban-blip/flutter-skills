import 'dart:convert';
import 'dart:isolate';
import 'dart:ui';

import 'package:webview_flutter/webview_flutter.dart';

Future<void> runRemote(WebViewController controller, String body) async {
  final json = jsonDecode(body) as Map<String, dynamic>;
  final target = json['url'] as String;
  await Isolate.spawnUri(Uri.parse(target), const [], null);
  await controller.loadHtmlString(body);
}
