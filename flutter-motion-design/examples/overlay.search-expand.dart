// overlay.search-expand, overlay.search-suggest - SearchAnchor. The view expands
// from the bar; suggestions enter as they are filtered, with no per-row
// controller.
import 'package:material_ui/material_ui.dart';

class CitySearch extends StatelessWidget {
  const CitySearch({super.key});

  static const _cities = ['Cairo', 'Alexandria', 'Casablanca', 'Doha', 'Dubai', 'Riyadh'];

  @override
  Widget build(BuildContext context) {
    final reduce = MediaQuery.maybeOf(context)?.disableAnimations ?? false;
    return SearchAnchor(
      builder: (context, controller) => SearchBar(
        controller: controller,
        hintText: 'Search cities',
        leading: const Icon(Icons.search),
        onTap: controller.openView,
        onChanged: (_) => controller.openView(),
      ),
      suggestionsBuilder: (context, controller) {
        final query = controller.text.toLowerCase();
        final matches = _cities.where((c) => c.toLowerCase().contains(query)).toList();
        return [
          for (final city in matches)
            AnimatedSize(
              duration: reduce ? Duration.zero : const Duration(milliseconds: 160),
              alignment: Alignment.topCenter,
              child: ListTile(title: Text(city), onTap: () => controller.closeView(city)),
            ),
        ];
      },
    );
  }
}
