// sliver-grid.insert, sliver-grid.remove - SliverAnimatedGrid, the same widget
// inside a CustomScrollView so it can sit under a sliver app bar.
import 'package:material_ui/material_ui.dart';

class GallerySliver extends StatefulWidget {
  const GallerySliver({super.key});

  @override
  State<GallerySliver> createState() => _GallerySliverState();
}

class _GallerySliverState extends State<GallerySliver> {
  final _key = GlobalKey<SliverAnimatedGridState>();
  final List<int> _photos = List<int>.generate(8, (i) => i);

  @override
  Widget build(BuildContext context) {
    return CustomScrollView(
      slivers: [
        const SliverAppBar(title: Text('Gallery'), pinned: true),
        SliverAnimatedGrid(
          key: _key,
          initialItemCount: _photos.length,
          gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(crossAxisCount: 3, mainAxisSpacing: 4, crossAxisSpacing: 4),
          itemBuilder: (context, index, animation) => FadeTransition(
            opacity: animation,
            child: ColoredBox(color: Theme.of(context).colorScheme.secondaryContainer),
          ),
        ),
        SliverToBoxAdapter(
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: FilledButton(
              onPressed: () {
                final index = _photos.length;
                _photos.add(index);
                _key.currentState?.insertItem(index, duration: const Duration(milliseconds: 250));
              },
              child: const Text('Add photo'),
            ),
          ),
        ),
      ],
    );
  }
}
