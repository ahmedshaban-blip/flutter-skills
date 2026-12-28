// state.error, state.retry - an inline error: a short shake, a message that
// stays, and a retry that shows its own progress. The shake is decoration; the
// text is the information.
import 'dart:math' as math;

import 'package:material_ui/material_ui.dart';

class InlineError extends StatefulWidget {
  const InlineError({super.key, required this.message, required this.onRetry});

  final String message;
  final Future<void> Function() onRetry;

  @override
  State<InlineError> createState() => _InlineErrorState();
}

class _InlineErrorState extends State<InlineError> with SingleTickerProviderStateMixin {
  late final AnimationController _controller = AnimationController(
    vsync: this,
    duration: const Duration(milliseconds: 180),
  );
  bool _retrying = false;

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  Future<void> _retry() async {
    setState(() => _retrying = true);
    await widget.onRetry();
    if (mounted) setState(() => _retrying = false);
  }

  @override
  Widget build(BuildContext context) {
    final reduce = MediaQuery.maybeOf(context)?.disableAnimations ?? false;
    if (!reduce && !_controller.isAnimating) _controller.forward(from: 0);
    return AnimatedBuilder(
      animation: _controller,
      builder: (context, child) {
        // Three passes of 4 px, damped to rest.
        final dx = reduce ? 0.0 : 4 * math.sin(_controller.value * math.pi * 3) * (1 - _controller.value);
        return Transform.translate(offset: Offset(dx, 0), child: child);
      },
      child: Row(
        children: [
          Icon(Icons.error_outline, color: Theme.of(context).colorScheme.error),
          const SizedBox(width: 8),
          Expanded(child: Text(widget.message)),
          TextButton(
            onPressed: _retrying ? null : _retry,
            child: _retrying
                ? const SizedBox(height: 16, width: 16, child: CircularProgressIndicator(strokeWidth: 2))
                : const Text('Retry'),
          ),
        ],
      ),
    );
  }
}
