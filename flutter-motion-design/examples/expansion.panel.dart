// expansion.panel - ExpansionPanelList. One panel open at a time: the callback
// closes the others, and the panel bodies animate their own size.
import 'package:material_ui/material_ui.dart';

class CheckoutSteps extends StatefulWidget {
  const CheckoutSteps({super.key});

  @override
  State<CheckoutSteps> createState() => _CheckoutStepsState();
}

class _CheckoutStepsState extends State<CheckoutSteps> {
  int _open = 0;

  @override
  Widget build(BuildContext context) {
    return SingleChildScrollView(
      child: ExpansionPanelList(
        expansionCallback: (index, isExpanded) => setState(() => _open = isExpanded ? -1 : index),
        children: [
          for (var i = 0; i < 3; i++)
            ExpansionPanel(
              isExpanded: _open == i,
              headerBuilder: (context, isExpanded) => ListTile(title: Text('Step ${i + 1}')),
              body: Padding(padding: const EdgeInsets.all(16), child: Text('Details for step ${i + 1}')),
            ),
        ],
      ),
    );
  }
}
