# Performance

Read this when: performance is in scope. The measured section only when he asked for a profile run, or when a question cannot be answered by reading.

## Static first

- A `build` that subscribes to a whole state object, so a field change rebuilds the tree.
- `const` missing where it changes what rebuilds, and a `ValueListenableBuilder` or `BlocSelector` that would have bounded the rebuild.
- An unbounded `Column`, `ListView` or `SingleChildScrollView` over a list that can grow.
- A list without `itemBuilder`, a page without pagination, a grid built eagerly.
- An image decoded at full size for a thumbnail, no cache, no `cacheWidth`, no placeholder.
- JSON parsed on the UI isolate, a large sort or filter in `build`, a synchronous file read.
- A network waterfall: request B waits for A although it does not need it, or the same request runs twice on one screen.
- A missing debounce on a search field, no cancel on a new query, no deduplication of an identical in-flight call.
- Startup work that could wait: analytics, remote config, a preload, a database open, a font load.
- A `PlatformView` or a WebView in a scrolling list.
- An animation that rebuilds a subtree instead of driving a controller.

## Algorithmic cost

Read the loop before the widget. Name the complexity and the size that makes it matter.

- A nested loop over the same collection, an `indexOf`, `firstWhere` or `contains` inside a loop, a `sort` inside a `build` or inside a loop.
- A repeated `map` over the same list on every rebuild instead of once per state change.
- A string concatenation in a loop, a regex compiled per call.
- A recursive walk with no depth bound over user data or a JSON tree.
- A full collection copy per item (`[...list]` inside a builder), a `List.contains` on a large list where a `Set` was the point.
- A `where` chain that walks the list three times where one pass would do.

## Data layer and queries

- N+1: a query per item in a list, a `Future` per row, a `for` loop of `await` over ids. Name the list size and the count of queries.
- A query with no index on the column it filters or orders by. For sqflite, drift, isar or a server, say which column and which query.
- An unbounded query: `SELECT *` with no `LIMIT`, a stream over a whole table, a cache that grows without eviction.
- A write inside a read path, a transaction that opens per row instead of once.
- A join fetched in full to read one field, a `COUNT` done in the client.
- A schema that stores what it queries as JSON, so every filter is a scan.
- A missing composite index for the pair the screen actually filters and sorts by.

## Measured, only on request

When he asks for a number, run `flutter run --profile` on a device, not the simulator, and use DevTools. A measured finding names the tool, the interaction, the number and the device or build mode. Useful evidence:

- Frame times and the frame chart during one named interaction, with the number of janky frames.
- Rebuild counts for one widget from the widget inspector.
- A timeline trace of startup, with the time to the first frame.
- Memory after a named sequence, with the growth and the retained objects.
- A build's size, when the question is size rather than speed ([size.md](size.md)).

Without a request, no profile run, no DevTools session, no invented number. Write `suspected from reading` and say what would confirm it.

## Common false positives

- A rebuild that is cheap because the subtree is one `Text`.
- A `setState` on a screen with no state below it.
- A nested loop over a list that the API caps at a small size, when the cap is enforced.
- A missing `const` in a widget the framework would rebuild anyway.
