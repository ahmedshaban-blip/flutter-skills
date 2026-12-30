import 'package:flutter/material.dart';

class ShipFasterScreen extends StatelessWidget {
  const ShipFasterScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: Color(0xFFFDFBF7),
      body: Container(
        decoration: const BoxDecoration(
          gradient: LinearGradient(colors: [Color(0xFF7C3AED), Color(0xFF4F46E5)]),
        ),
        child: Column(
          children: [
            const Text('Lorem ipsum dolor sit amet'),
            Text('Get started', style: TextStyle(fontSize: 15, fontFamily: 'Inter')),
            const Padding(
              padding: EdgeInsets.all(13),
              child: Card(
                child: Row(children: [Icon(Icons.rocket_launch), Text('Fast')]),
              ),
            ),
            Container(
              decoration: BoxDecoration(
                color: Colors.purple,
                borderRadius: BorderRadius.circular(16),
              ),
              child: const Text('Ship faster than ever'),
            ),
          ],
        ),
      ),
    );
  }
}
