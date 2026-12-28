// button.press - the smallest useful micro-interaction: the surface shrinks
// under the finger and returns. It is compositor-only, so it can run everywhere.
import 'package:material_ui/material_ui.dart';

class PressableCard extends StatefulWidget {
  const PressableCard({super.key, required this.onTap, required this.child});

  final VoidCallback onTap;
  final Widget child;

  @override
  State<PressableCard> createState() => _PressableCardState();
}

class _PressableCardState extends State<PressableCard> {
  bool _down = false;

  @override
  Widget build(BuildContext context) {
    final reduce = MediaQuery.maybeOf(context)?.disableAnimations ?? false;
    return GestureDetector(
      onTapDown: (_) => setState(() => _down = true),
      onTapCancel: () => setState(() => _down = false),
      onTapUp: (_) {
        setState(() => _down = false);
        widget.onTap();
      },
      child: AnimatedScale(
        // Reduced motion keeps the state change and drops the scale.
        scale: reduce || !_down ? 1 : 0.97,
        duration: const Duration(milliseconds: 120),
        curve: Curves.easeOutCubic,
        child: Card(child: Padding(padding: const EdgeInsets.all(16), child: widget.child)),
      ),
    );
  }
}
