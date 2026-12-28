// a11y.announce, a11y.focus-move - the semantic half of every animation. A
// change the screen reader cannot perceive did not happen.
import 'package:material_ui/material_ui.dart';
import 'package:flutter/semantics.dart';

class SavePanel extends StatefulWidget {
  const SavePanel({super.key});

  @override
  State<SavePanel> createState() => _SavePanelState();
}

class _SavePanelState extends State<SavePanel> {
  final _firstField = FocusNode();
  String _status = 'Not saved yet';

  @override
  void initState() {
    super.initState();
    // Focus lands on the first meaningful control, not on the panel itself.
    WidgetsBinding.instance.addPostFrameCallback((_) => _firstField.requestFocus());
  }

  @override
  void dispose() {
    _firstField.dispose();
    super.dispose();
  }

  void _save() {
    setState(() => _status = 'Saved');
    // The announcement is the information; a check mark alone is not.
    // announce() was deprecated after 3.35; sendAnnouncement takes the view.
    SemanticsService.sendAnnouncement(View.of(context), 'Saved', Directionality.of(context));
  }

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        TextField(focusNode: _firstField, decoration: const InputDecoration(labelText: 'Title')),
        Semantics(
          liveRegion: true,
          child: Text(_status),
        ),
        FilledButton(onPressed: _save, child: const Text('Save')),
      ],
    );
  }
}
