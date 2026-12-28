// sliver.floating-header - SliverFloatingHeader returns on a forward scroll and
// hides on a backward one, with no delegate to write.
import 'package:material_ui/material_ui.dart';

class FeedScreen extends StatelessWidget {
  const FeedScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return CustomScrollView(
      slivers: [
        SliverFloatingHeader(
          // overlay: the header snaps into view over the content, which is what
          // a search bar should do. FloatingHeaderSnapMode.scroll would push the
          // whole list back instead.
          snapMode: FloatingHeaderSnapMode.overlay,
          child: Material(
            elevation: 1,
            child: Padding(
              padding: const EdgeInsets.all(12),
              child: TextField(
                decoration: InputDecoration(
                  prefixIcon: const Icon(Icons.search),
                  hintText: 'Search',
                  filled: true,
                  border: OutlineInputBorder(borderRadius: BorderRadius.circular(28), borderSide: BorderSide.none),
                ),
              ),
            ),
          ),
        ),
        SliverList.builder(
          itemCount: 50,
          itemBuilder: (context, i) => ListTile(title: Text('Post $i')),
        ),
      ],
    );
  }
}
