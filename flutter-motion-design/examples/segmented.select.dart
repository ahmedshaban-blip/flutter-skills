// segmented.select - SegmentedButton. The selection thumb slides between
// segments; the content follows with a cross-fade, not a slide.
import 'package:material_ui/material_ui.dart';

class RangePicker extends StatefulWidget {
  const RangePicker({super.key});

  @override
  State<RangePicker> createState() => _RangePickerState();
}

class _RangePickerState extends State<RangePicker> {
  String _range = 'week';

  @override
  Widget build(BuildContext context) {
    final reduce = MediaQuery.maybeOf(context)?.disableAnimations ?? false;
    return Column(
      children: [
        SegmentedButton<String>(
          segments: const [
            ButtonSegment(value: 'day', label: Text('Day')),
            ButtonSegment(value: 'week', label: Text('Week')),
            ButtonSegment(value: 'month', label: Text('Month')),
          ],
          selected: {_range},
          showSelectedIcon: false,
          onSelectionChanged: (selection) => setState(() => _range = selection.first),
        ),
        AnimatedSwitcher(
          duration: reduce ? Duration.zero : const Duration(milliseconds: 260),
          child: Padding(
            key: ValueKey(_range),
            padding: const EdgeInsets.all(24),
            child: Text('Showing $_range'),
          ),
        ),
      ],
    );
  }
}
