import 'package:webview_flutter/webview_flutter.dart';

void attachBridge(WebViewController controller) {
  controller.addJavaScriptChannel('Native', onMessageReceived: (message) {});
}
