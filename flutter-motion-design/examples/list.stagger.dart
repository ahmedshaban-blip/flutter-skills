// list.stagger - one controller for the whole first screenful. Items below the
// fold get no animation, and a long list never animates at all.
import 'package:material_ui/material_ui.dart';

import 'motion_spec.dart';

class StaggeredList extends StatefulWidget {
  const StaggeredList({super.key, required this.items});

  final List<String> items;

  @override
  State<StaggeredList> createState() => _StaggeredListState();
}

class _StaggeredListState extends State<StaggeredList> with SingleTickerProviderStateMixin {
  late final AnimationController _controller = AnimationController(vsync: this);
  bool _started = false;

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    final motion = Theme.of(context).extension<MotionSpec>() ?? MotionSpec.medium;
    final reduce = MediaQuery.maybeOf(context)?.disableAnimations ?? false;
    _controller.duration = motion.enter;
    if (_started) return;
    _started = true;
    if (reduce) {
      _controller.value = 1;
    } else {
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
    final motion = Theme.of(context).extension<MotionSpec>() ?? MotionSpec.medium;
    // One stagger step as a fraction of the sequence, capped by maxStaggered.
    final step = motion.stagger.inMilliseconds / motion.enter.inMilliseconds;
    return ListView.builder(
      itemCount: widget.items.length,
      itemBuilder: (context, i) {
        final staggered = i < motion.maxStaggered;
        if (!staggered) return ListTile(title: Text(widget.items[i]));
        final start = (i * step).clamp(0.0, 0.6);
        final anim = CurvedAnimation(
          parent: _controller,
          curve: Interval(start, 1, curve: motion.curveIn),
        );
        return FadeTransition(
          opacity: anim,
          child: SlideTransition(
            position: Tween<Offset>(
              begin: Offset(0, motion.distance / 100),
              end: Offset.zero,
            ).animate(anim),
            child: ListTile(title: Text(widget.items[i])),
          ),
        );
      },
    );
  }
}
