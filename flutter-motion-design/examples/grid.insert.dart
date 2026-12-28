// grid.insert, grid.remove - AnimatedGrid. Same contract as AnimatedList, with a
// grid delegate; removeItem needs the item's widget for the exit animation.
import 'package:material_ui/material_ui.dart';

class TileGrid extends StatefulWidget {
  const TileGrid({super.key});

  @override
  State<TileGrid> createState() => _TileGridState();
}

class _TileGridState extends State<TileGrid> {
  final _key = GlobalKey<AnimatedGridState>();
  final List<int> _tiles = List<int>.generate(6, (i) => i);

  void _add() {
    final value = _tiles.isEmpty ? 0 : _tiles.last + 1;
    _tiles.add(value);
    _key.currentState?.insertItem(_tiles.length - 1, duration: const Duration(milliseconds: 250));
  }

  void _remove(int index) {
    final value = _tiles.removeAt(index);
    _key.currentState?.removeItem(
      index,
      duration: const Duration(milliseconds: 350),
      (context, animation) => ScaleTransition(
        scale: animation,
        child: Card(child: Center(child: Text('$value'))),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      floatingActionButton: FloatingActionButton(onPressed: _add, child: const Icon(Icons.add)),
      body: AnimatedGrid(
        key: _key,
        initialItemCount: _tiles.length,
        gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(crossAxisCount: 2, mainAxisSpacing: 8, crossAxisSpacing: 8),
        itemBuilder: (context, index, animation) => ScaleTransition(
          scale: animation,
          child: GestureDetector(
            onTap: () => _remove(index),
            child: Card(child: Center(child: Text('${_tiles[index]}'))),
          ),
        ),
      ),
    );
  }
}
