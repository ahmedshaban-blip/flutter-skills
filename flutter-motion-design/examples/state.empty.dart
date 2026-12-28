// state.empty - an empty state that appears once, with an action. No loop, no
// illustration that moves on its own.
import 'package:material_ui/material_ui.dart';

class EmptyInbox extends StatelessWidget {
  const EmptyInbox({super.key, required this.onCompose});

  final VoidCallback onCompose;

  @override
  Widget build(BuildContext context) {
    final reduce = MediaQuery.maybeOf(context)?.disableAnimations ?? false;
    return TweenAnimationBuilder<double>(
      tween: Tween(begin: reduce ? 1 : 0, end: 1),
      duration: reduce ? Duration.zero : const Duration(milliseconds: 300),
      curve: Curves.easeOutCubic,
      builder: (context, t, child) => Opacity(
        opacity: t,
        child: Transform.translate(offset: Offset(0, (1 - t) * 16), child: child),
      ),
      child: Center(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(Icons.inbox_outlined, size: 48, color: Theme.of(context).colorScheme.outline),
            const SizedBox(height: 12),
            const Text('Nothing here yet'),
            const SizedBox(height: 12),
            FilledButton(onPressed: onCompose, child: const Text('Write a message')),
          ],
        ),
      ),
    );
  }
}
