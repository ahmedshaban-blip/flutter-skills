// copy.to-clipboard - copy, confirm, and tell the screen reader too. The icon
// swap is the motion; the announcement is the information.
import 'package:material_ui/material_ui.dart';
import 'package:flutter/semantics.dart';
import 'package:flutter/services.dart';

class CopyField extends StatefulWidget {
  const CopyField({super.key, required this.value});

  final String value;

  @override
  State<CopyField> createState() => _CopyFieldState();
}

class _CopyFieldState extends State<CopyField> {
  bool _copied = false;

  Future<void> _copy() async {
    await Clipboard.setData(ClipboardData(text: widget.value));
    if (!mounted) return;
    setState(() => _copied = true);
    SemanticsService.sendAnnouncement(View.of(context), 'Copied', Directionality.of(context));
    await Future<void>.delayed(const Duration(seconds: 2));
    if (mounted) setState(() => _copied = false);
  }

  @override
  Widget build(BuildContext context) {
    return Row(
      children: [
        Expanded(child: SelectableText(widget.value)),
        IconButton(
          tooltip: _copied ? 'Copied' : 'Copy',
          onPressed: _copy,
          icon: AnimatedSwitcher(
            duration: const Duration(milliseconds: 160),
            child: Icon(_copied ? Icons.check : Icons.copy, key: ValueKey(_copied)),
          ),
        ),
      ],
    );
  }
}
