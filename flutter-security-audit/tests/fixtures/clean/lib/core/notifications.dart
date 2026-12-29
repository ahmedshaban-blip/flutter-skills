import 'package:flutter_local_notifications/flutter_local_notifications.dart';

Future<void> showLoginCode(FlutterLocalNotificationsPlugin plugin) async {
  await plugin.show(1, 'Sign-in', 'Open the app to finish signing in',
      const NotificationDetails(android: AndroidNotificationDetails('auth', 'Auth')));
}
