import 'package:flutter/material.dart';

class ErrorText extends StatelessWidget {
  const ErrorText({super.key, required this.detail});

  final String detail;

  @override
  Widget build(BuildContext context) {
    return const Text('Something went wrong. Please try again.');
  }
}
