import 'package:flutter_local_notifications/flutter_local_notifications.dart';

Future<void> showLoginCode(FlutterLocalNotificationsPlugin plugin, String otpValue) async {
  await plugin.show(1, 'Login', 'Your code is ready',
      const NotificationDetails(android: AndroidNotificationDetails('auth', 'Auth', body: otpValue)));
}
