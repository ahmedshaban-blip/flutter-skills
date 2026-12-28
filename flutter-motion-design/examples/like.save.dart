// like.save - a like that pops and a save that fills. One controller, one
// haptic, and no motion at all when the user has asked for less.
import 'package:material_ui/material_ui.dart';
import 'package:flutter/services.dart';

class LikeButton extends StatefulWidget {
  const LikeButton({super.key});

  @override
  State<LikeButton> createState() => _LikeButtonState();
}

class _LikeButtonState extends State<LikeButton> with SingleTickerProviderStateMixin {
  late final AnimationController _controller = AnimationController(
    vsync: this,
    duration: const Duration(milliseconds: 180),
  );
  bool _liked = false;

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  void _toggle() {
    setState(() => _liked = !_liked);
    if (_liked) {
      HapticFeedback.lightImpact();
      _controller.forward(from: 0);
    }
  }

  @override
  Widget build(BuildContext context) {
    final reduce = MediaQuery.maybeOf(context)?.disableAnimations ?? false;
    return GestureDetector(
      onTap: _toggle,
      child: AnimatedBuilder(
        animation: _controller,
        builder: (context, child) {
          // 1.0 -> 1.2 -> 1.0: a single peak, not a wobble.
          final t = reduce ? 0.0 : (1 - (2 * _controller.value - 1).abs()) * 0.2;
          return Transform.scale(scale: 1 + t, child: child);
        },
        child: Icon(_liked ? Icons.favorite : Icons.favorite_border, color: _liked ? Theme.of(context).colorScheme.primary : null),
      ),
    );
  }
}
