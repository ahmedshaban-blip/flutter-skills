// overlay.cupertino-sheet - CupertinoSheetRoute: an iOS sheet that stacks the
// previous route behind it and dismisses on a downward drag. Pass the provided
// ScrollController to any scrollable inside, or the drag will not dismiss.
import 'package:cupertino_ui/cupertino_ui.dart';
import 'package:material_ui/material_ui.dart';

void openFilters(BuildContext context) {
  Navigator.of(context).push(
    CupertinoSheetRoute<void>(
      showDragHandle: true,
      enableDrag: true,
      // topGap is a ratio of the screen height: the sheet stops below the top.
      topGap: 0.08,
      scrollableBuilder: (context, scrollController) => CustomScrollView(
        controller: scrollController,
        slivers: [
          const SliverToBoxAdapter(
            child: Padding(padding: EdgeInsets.all(20), child: Text('Filters')),
          ),
          SliverList.builder(
            itemCount: 20,
            itemBuilder: (context, i) => CupertinoListTile(title: Text('Filter $i')),
          ),
        ],
      ),
    ),
  );
}
