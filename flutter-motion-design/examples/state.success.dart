// state.success - one check, one light haptic, then it stays. Never celebrate
// the same thing twice, and never animate the text.
import 'package:material_ui/material_ui.dart';
import 'package:flutter/services.dart';

class SavedBadge extends StatefulWidget {
  const SavedBadge({super.key, required this.saved});

  final bool saved;

  @override
  State<SavedBadge> createState() => _SavedBadgeState();
}

class _SavedBadgeState extends State<SavedBadge> with SingleTickerProviderStateMixin {
  late final AnimationController _controller = AnimationController(
    vsync: this,
    duration: const Duration(milliseconds: 220),
  );

  @override
  void initState() {
    super.initState();
    if (widget.saved) {
      _controller.value = 1;
    }
  }

  @override
  void didUpdateWidget(covariant SavedBadge old) {
    super.didUpdateWidget(old);
    if (widget.saved && !old.saved) {
      HapticFeedback.lightImpact();
      _controller.forward(from: 0);
    }
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final reduce = MediaQuery.maybeOf(context)?.disableAnimations ?? false;
    if (!widget.saved) return const SizedBox.shrink();
    return AnimatedBuilder(
      animation: _controller,
      builder: (context, child) {
        final t = reduce ? 1.0 : Curves.easeOutBack.transform(_controller.value);
        return Opacity(opacity: reduce ? 1 : _controller.value, child: Transform.scale(scale: 0.9 + 0.1 * t, child: child));
      },
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(Icons.check_circle, color: Theme.of(context).colorScheme.primary, size: 18),
          const SizedBox(width: 6),
          const Text('Saved'),
        ],
      ),
    );
  }
}
