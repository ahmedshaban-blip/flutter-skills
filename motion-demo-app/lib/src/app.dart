import 'package:flutter/material.dart';

import 'src/design/design_tokens.dart';
import 'src/features/tasks/tasks_screen.dart';
import 'src/motion/motion_controller.dart';
import 'src/motion/motion_scope.dart';

/// The app shell: one controller above everything, and one MediaQuery override
/// so the skill's own gate - `MediaQuery.disableAnimations` - is what every
/// widget reads.
class MotionDemoApp extends StatefulWidget {
  const MotionDemoApp({super.key});

  @override
  State<MotionDemoApp> createState() => _MotionDemoAppState();
}

class _MotionDemoAppState extends State<MotionDemoApp> {
  final MotionController _controller = MotionController();

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return MotionScope(
      controller: _controller,
      child: MaterialApp(
        title: 'Motion demo',
        debugShowCheckedModeBanner: false,
        theme: DesignTokens.theme(Brightness.light),
        darkTheme: DesignTokens.theme(Brightness.dark),
        builder: (BuildContext context, Widget? child) {
          return ListenableBuilder(
            listenable: _controller,
            builder: (BuildContext context, Widget? _) {
              final MediaQueryData media = MediaQuery.of(context);
              return MediaQuery(
                data: media.copyWith(
                  disableAnimations: media.disableAnimations || _controller.reduced,
                ),
                child: child ?? const SizedBox.shrink(),
              );
            },
          );
        },
        home: const TasksScreen(),
      ),
    );
  }
}
