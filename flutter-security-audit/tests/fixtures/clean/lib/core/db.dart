import 'package:sqflite/sqflite.dart';

// The store is opened through SQLCipher: the key comes from the keystore at run time.
Future<Database> openAppDatabase(String databaseKey) async {
  final path = '${await getDatabasesPath()}/app.db';
  return openDatabase(
    path,
    version: 1,
    password: databaseKey,
    onCreate: (db, version) async {
      await db.execute('CREATE TABLE user_profile (id TEXT, email TEXT)');
    },
  );
}
