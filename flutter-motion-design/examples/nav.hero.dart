// nav.hero - one shared element, riding the route transition. A Hero does not
// get its own duration: it flies with the route it belongs to.
import 'package:material_ui/material_ui.dart';

class PhotoTile extends StatelessWidget {
  const PhotoTile({super.key, required this.id, required this.thumb});

  final String id;
  final Widget thumb;

  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      onTap: () => Navigator.of(context).push(
        MaterialPageRoute<void>(builder: (_) => PhotoViewer(id: id, hero: thumb)),
      ),
      child: Hero(
        tag: 'photo-$id',
        // The two sides have different shapes, so the shuttle keeps the
        // rounded corners of both instead of popping at the midpoint.
        flightShuttleBuilder: (context, animation, direction, from, to) {
          final radius = Tween<double>(begin: 12, end: 0).animate(animation);
          return AnimatedBuilder(
            animation: radius,
            builder: (context, child) => ClipRRect(
              borderRadius: BorderRadius.circular(radius.value),
              child: child,
            ),
            child: direction == HeroFlightDirection.push
                ? from.widget
                : to.widget,
          );
        },
        child: thumb,
      ),
    );
  }
}

class PhotoViewer extends StatelessWidget {
  const PhotoViewer({super.key, required this.id, required this.hero});

  final String id;
  final Widget hero;

  @override
  Widget build(BuildContext context) {
    final reduce = MediaQuery.maybeOf(context)?.disableAnimations ?? false;
    return Scaffold(
      body: Center(
        // With reduced motion the flight would still travel across the screen,
        // so the tag is dropped and the image simply appears.
        child: reduce ? hero : Hero(tag: 'photo-$id', child: hero),
      ),
    );
  }
}
