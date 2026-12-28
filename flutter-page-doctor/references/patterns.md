# Patterns

Read this when: a finding's fix is not obvious, or he chose fix and you are writing the plan. One pattern per line, in the order the report lists areas. The report shows before and after for the top three only, so this file is prose on purpose.

## Performance

- **Rebuild scope:** move the state down to the widget that reads it, and keep the expensive subtree in a `child:` parameter or a `const` widget above it.
- **`const`:** add it where the analyzer suggests it; nothing else changes.
- **Work in build:** move the computation to the event that changes the data, or to a field set once, and keep `build()` reading only.
- **Inline `Future` or `Stream`:** create it in `initState`, in a cubit field, or in the repository, and pass the same instance to the builder.
- **Disposal:** one `dispose()` that lists every controller and listener created by that `State`, then `super.dispose()`.
- **Streams:** keep the subscription in a field, cancel it in `dispose()`, close the controller, and remove every listener you added.
- **Lists:** `ListView.builder` with `itemCount`, `itemExtent` when rows are equal, and a `ValueKey` by id when the list reorders.
- **Images:** `cacheWidth` and `cacheHeight` at the display size, a `fit`, and a placeholder.
- **Repaint:** a `RepaintBoundary` around the animation that repaints often, only after the rainbow shows it.

## Layout and design

- **Overflow:** `Expanded` or `Flexible` in the row, `maxLines` with `TextOverflow.ellipsis` on the text, and a `LayoutBuilder` where the shape changes with width.
- **Fixed sizes:** `MediaQuery.sizeOf(context)` or constraints from the parent, and the project's spacing tokens instead of raw numbers.
- **Scroll nesting:** one scrollable. `CustomScrollView` with slivers, or `shrinkWrap` plus `NeverScrollableScrollPhysics` on the inner list, chosen by what the screen needs.
- **Direction:** `start` and `end`, `EdgeInsetsDirectional`, and `AlignmentDirectional` everywhere a side is meant.
- **Safe area:** `SafeArea` at the page body, and check the bottom inset where a bar or a keyboard can sit.

## Accessibility and focus

- **Traversal order:** `FocusTraversalGroup` around the section that should be one stop, and `skipTraversal` on what should not take a tab.
- **Dialog focus:** a `FocusScope` in the dialog, `autofocus` on its first control, and the route's own focus returned on close.
- **Focus ring:** drive it from `Focus` or `FocusableActionDetector` and the theme's focus colour, so a keyboard user sees where they are.
- **Semantics:** `Semantics(button: true, label: ...)` on a tappable non-button, `semanticLabel` on a meaningful image, `excludeFromSemantics` on decoration.

## Architecture and state

- **Layer breach:** move the call to the repository or service the project already has, and pass the result down as data.
- **Mapping in the widget:** move it to the mapper or the repository that owns the DTO, and keep the widget on the model.
- **Second copy of a value:** delete one, and read the remaining one from where it is owned.
- **State too high:** move the `State` or the cubit down to the widget that reads it, or split the state so one field does not rebuild the page.
- **Business rule in the UI:** move it to the cubit or the domain, and leave the widget a boolean.

## Clean code

- **Long `build()`:** extract one widget per section into its own file, named for what it shows, not for where it sits.
- **Magic numbers:** the project's token or constant, or a named `static const` beside the widget that uses it.
- **Dead code:** delete it. A commented-out block is deleted too, because git has it.

## The one shape worth memorising

The disposal pattern, because it is the finding that leaks in production:

```dart
@override
void initState() {
  super.initState();
  _sub = widget.stream.listen(_onEvent);
}

@override
void dispose() {
  _sub.cancel();
  _controller.dispose();
  _focus.dispose();
  super.dispose();
}
```
