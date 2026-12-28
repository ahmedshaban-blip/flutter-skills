// expansion.tile, expansion.collapse - ExpansionTile. The body grows and the
// arrow turns; there is no controller to own, and rotation is on the compositor.
import 'package:material_ui/material_ui.dart';

class FaqList extends StatelessWidget {
  const FaqList({super.key});

  @override
  Widget build(BuildContext context) {
    return ListView(
      children: const [
        ExpansionTile(
          title: Text('How is this priced?'),
          children: [Padding(padding: EdgeInsets.all(16), child: Text('Per seat, billed yearly.'))],
        ),
        ExpansionTile(
          title: Text('Can I export?'),
          children: [Padding(padding: EdgeInsets.all(16), child: Text('Yes, CSV and PDF.'))],
        ),
      ],
    );
  }
}
