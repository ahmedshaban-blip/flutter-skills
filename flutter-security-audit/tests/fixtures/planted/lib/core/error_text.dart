import 'package:flutter/material.dart';

class ErrorText extends StatelessWidget {
  const ErrorText({super.key, required this.error});

  final Object error;

  @override
  Widget build(BuildContext context) {
    return Text(error.toString());
  }
}
