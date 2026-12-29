import 'package:sqflite/sqflite.dart';

Future<Database> openAppDatabase() async {
  final path = '${await getDatabasesPath()}/app.db';
  return openDatabase(
    path,
    version: 1,
    onCreate: (db, version) async {
      await db.execute('CREATE TABLE user_profile (id TEXT, email TEXT, phone TEXT)');
    },
  );
}
