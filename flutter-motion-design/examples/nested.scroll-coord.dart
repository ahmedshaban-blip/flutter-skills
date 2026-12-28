// nested.scroll-coord - NestedScrollView with a collapsing outer header and a
// pinned inner one. SliverOverlapAbsorber and SliverOverlapInjector are what
// keep the two scroll positions honest.
import 'package:material_ui/material_ui.dart';

class ProfileTabs extends StatelessWidget {
  const ProfileTabs({super.key});

  @override
  Widget build(BuildContext context) {
    return DefaultTabController(
      length: 2,
      child: NestedScrollView(
        headerSliverBuilder: (context, innerBoxIsScrolled) => [
          SliverOverlapAbsorber(
            handle: NestedScrollView.sliverOverlapAbsorberHandleFor(context),
            sliver: SliverAppBar(
              expandedHeight: 220,
              pinned: true,
              flexibleSpace: const FlexibleSpaceBar(
                title: Text('Profile'),
                // Parallax is the one motion here that reduced motion must drop.
                collapseMode: CollapseMode.parallax,
              ),
            ),
          ),
          const SliverToBoxAdapter(
            child: TabBar(tabs: [Tab(text: 'Posts'), Tab(text: 'About')]),
          ),
        ],
        body: const TabBarView(
          children: [
            _TabList(label: 'post'),
            _TabList(label: 'fact'),
          ],
        ),
      ),
    );
  }
}

class _TabList extends StatelessWidget {
  const _TabList({required this.label});

  final String label;

  @override
  Widget build(BuildContext context) {
    return CustomScrollView(
      slivers: [
        SliverOverlapInjector(handle: NestedScrollView.sliverOverlapAbsorberHandleFor(context)),
        SliverList.builder(
          itemCount: 40,
          itemBuilder: (context, i) => ListTile(title: Text('$label $i')),
        ),
      ],
    );
  }
}
