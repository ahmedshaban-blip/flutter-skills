// appbar.medium-collapse - SliverAppBar.medium: one extra row of height that
// collapses on scroll. Use it when the large title would crowd the content.
import 'package:material_ui/material_ui.dart';

class ProjectPage extends StatelessWidget {
  const ProjectPage({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: CustomScrollView(
        slivers: [
          const SliverAppBar.medium(title: Text('Project')),
          SliverList.builder(
            itemCount: 30,
            itemBuilder: (context, i) => ListTile(title: Text('Task $i')),
          ),
        ],
      ),
    );
  }
}
