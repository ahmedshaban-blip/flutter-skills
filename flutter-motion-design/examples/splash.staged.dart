// splash.staged, splash.min-display - a staged timeline that starts after the
// first frame, so the native splash and image decoding do not eat the opening.
import 'package:material_ui/material_ui.dart';

class SplashStage extends StatefulWidget {
  const SplashStage({super.key, required this.onDone});

  final VoidCallback onDone;

  @override
  State<SplashStage> createState() => _SplashStageState();
}

class _SplashStageState extends State<SplashStage> with SingleTickerProviderStateMixin {
  late final AnimationController _controller = AnimationController(
    vsync: this,
    duration: const Duration(milliseconds: 1400),
  );

  @override
  void initState() {
    super.initState();
    // Post-frame: the first frame is on screen before the timeline starts.
    WidgetsBinding.instance.addPostFrameCallback((_) async {
      final reduce = MediaQuery.maybeOf(context)?.disableAnimations ?? false;
      if (reduce) {
        await Future<void>.delayed(const Duration(milliseconds: 600));
        if (mounted) widget.onDone();
        return;
      }
      await _controller.forward();
      if (mounted) widget.onDone();
    });
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final logo = CurvedAnimation(parent: _controller, curve: const Interval(0, 0.45, curve: Curves.easeOutCubic));
    final word = CurvedAnimation(parent: _controller, curve: const Interval(0.35, 0.8, curve: Curves.easeOutCubic));
    return Scaffold(
      body: Center(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            FadeTransition(opacity: logo, child: ScaleTransition(scale: logo, child: const FlutterLogo(size: 72))),
            const SizedBox(height: 16),
            FadeTransition(opacity: word, child: const Text('App name', style: TextStyle(letterSpacing: 2))),
          ],
        ),
      ),
    );
  }
}
