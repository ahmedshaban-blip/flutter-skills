import 'package:flutter/material.dart';

import 'core/api.dart';

void main() {
  runApp(const DemoApp());
}

class DemoApp extends StatelessWidget {
  const DemoApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Demo',
      debugShowCheckedModeBanner: false,
      home: const Scaffold(body: Text(Api.baseUrl)),
    );
  }
}
