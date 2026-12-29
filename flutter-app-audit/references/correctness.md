# Correctness

Read this when: correctness, state, lifecycle, navigation, persistence or architecture is in scope.

Work from the trace, not from a file list: a behavior that crosses layers is only judged when its callers and its tests are open. Take the candidates from the script's `signals` for the files in scope.

## Null safety and state

- A value that can be null at the edge (API, storage, deep link, platform channel) reaching the UI as non-null.
- A sealed or freezed state handled with a `default` that silently swallows a new case.
- Loading, empty, partial, error, retry and offline states: name the one that is missing and the trigger that reaches it.
- A nullable field that is only null on the first build, then read as ready.

## Async and lifecycle

- `BuildContext` used after an `await` without a `mounted` check. The analyzer's `use_build_context_synchronously` catches the simple shape, not the one behind a helper.
- A `StreamSubscription`, `AnimationController`, `TextEditingController`, `ScrollController`, `Timer` or `FocusNode` not disposed, or disposed twice.
- A future that completes after the widget is gone and calls `setState` or `emit`.
- Work started in `initState` that can run twice: a rebuild, a hot reload, a route rebuilt by a key change.
- A listener added in `build`.
- `await` inside a loop over user data, where one failure abandons the rest.

## State management

- Two sources of truth for one value: a Cubit and a local field, or a Cubit and a cached value in the widget.
- Events or methods that can run twice: a double tap, a retry, a resume, a rebuild firing the same call.
- An `emit` after `close`, or a state emitted from a callback that outlives the Cubit.
- A transition that depends on arrival order and has no guard.
- A state class that carries a `BuildContext`, a controller or a service.

## Navigation and entry

- Route arguments read as non-null when a deep link or a restore can open the route without them.
- Back behavior on Android: the predictive back gesture, a nested navigator, a `PopScope` that blocks without telling the user.
- A deep link that reaches a screen needing a session, a permission or a loaded model.
- State restoration: what returns after the process is killed, and what silently resets.
- A route that can be pushed twice from one tap.

## Data and contracts

- DTO to entity mapping that drops a field, or keeps a server field name that changed.
- A response parsed as a list when an error object can arrive.
- A `double` parsed from a string with a locale decimal separator.
- A timestamp stored without a zone, or displayed with the device zone when the server sent UTC.
- A cache with no invalidation: name the write that should clear it.
- A retry with no idempotency key on a write.
- Pagination: the last page, the empty page, a page that returns the same cursor.

## Architecture, only when it causes risk

Report a deviation only when it creates a concrete correctness, security or delivery risk: a domain rule living in a widget, a repository called from a screen, a service built twice, a singleton holding user data across logins, a circular dependency between features. A structure you would have chosen differently is not a finding.

## Evidence to quote

The line with the missing check, the subscription without a cancel, the two writers of one value, the route argument read without a guard, the mapping that drops the field. One line is enough; the report says what the user loses, not how the code could be prettier.

## Common false positives

- A `mounted` check that exists in a helper the reader did not open.
- A subscription cancelled in `close()` of the owning object rather than in the widget.
- A state class that looks mutable but is only built by `copyWith`.
- A missing empty state that the API can never return.
