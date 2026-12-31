# Review checks

Read this when: the trace is done and you are about to look for findings. The checks are grouped by area to make sure each area is covered, but the report orders findings by impact, not by these sections. One line per check: what to look for, and the `file:line` you must cite. A check that does not apply to this page is skipped without comment.

The trace procedure is not here; it is in `SKILL.md` step 1.

## Performance (weight 3.0)

**Rebuild scope**
- `setState` in a `State` high in the tree, whose subtree holds widgets that do not read that value.
- A widget rebuilt every animation frame because the animation sits above it and the `child` slot is unused.
- `BlocBuilder`, `context.watch` or `ValueListenableBuilder` wrapping more widgets than read the value.

**Work in build**
- Sorting, filtering, mapping, regex, date or number formatting, or string building in a loop, inside `build()` or an inline `itemBuilder`.
- A `TextEditingController`, `Future`, `Stream`, `List` or theme object created inside `build()`.
- `MediaQuery.of(context)` or `Theme.of(context)` in `build()` where `sizeOf`, `textScalerOf` or a narrower dependency would do.

**Memory and disposal**
- `TextEditingController`, `ScrollController`, `AnimationController`, `FocusNode`, `TabController` or `PageController` created and never disposed.
- `addListener` with no `removeListener`.
- A `Timer` or periodic timer that is never cancelled.

**Lists and painting**
- `ListView(children: ...)` for a list that can grow, or `shrinkWrap` in a scrolling list.
- Missing keys in a list that reorders, inserts or removes.
- `IntrinsicHeight` or `IntrinsicWidth` inside a scrolling or repeated subtree.
- `Opacity(0)` or `ClipRect` hiding work that still builds, lays out and paints.
- Work over roughly 50ms on the UI thread that belongs in `compute()` or an isolate.
- `RepaintBoundary` sprinkled everywhere, or a frequently repainting animation without one.

**Streams and async**
- A `StreamSubscription` not cancelled in `dispose()`.
- `StreamBuilder` given a stream built inline, so a new stream starts on every build.
- `StreamController` never closed, or a broadcast listener added and never removed.
- `FutureBuilder` given a `Future` created inline.
- `context` used after an `await` without a `mounted` check.

## Layout and design (weight 2.5)

- Fixed dimensions (`width: 375`, `height: 812`) instead of `MediaQuery`, `LayoutBuilder` or constraints.
- Text or rows that can leave the screen with no `Flexible`, `Expanded`, `maxLines` or ellipsis.
- A layout that works at one screen size and breaks at another.
- Fixed `fontSize` where the theme's text styles or `TextScaler` are what the project uses.
- Spacing as raw numbers where the project has spacing tokens.
- No `SafeArea` under the status bar or above the system navigation bar.
- `Column` inside `SingleChildScrollView` with `shrinkWrap`, or the reverse nesting, where the outer scroll is what was meant.
- `left` and `right` where `start` and `end` are needed for a right-to-left locale.
- Images with no `fit`, no `cacheWidth` or `cacheHeight`, and no placeholder.
- `Container` with no constraints inside a `Flex`, so it takes or overflows the available space.
- Nested `Column` and `Row` depth that a single widget could carry.
- Text scaling: does the page survive a large text scale, or does a fixed-height row clip it.

## Accessibility and focus (weight 1.5)

- Keyboard traversal order that does not follow the visual order, or `FocusTraversalGroup` and `skipTraversal` missing where the order is wrong.
- A dialog or bottom sheet that does not trap focus: `Tab` walks into the page behind it. Look for a `FocusScope`, `autofocus` and how the barrier closes.
- No visible focus ring, or a custom control built from `GestureDetector` or `InkWell` with no focused state.
- `Semantics` missing on a tappable non-button, a `semanticLabel` missing on a meaningful image, decorative images not excluded.
- Body text against its background below 4.5 to 1, or a state shown by colour alone.
- A tap target under roughly 48 by 48 dp.

## Architecture and state (weight 2.0)

Read the project's own layering first. Check against what it does; never against what you would have built.

**Layer boundaries**
- Presentation importing data or infrastructure: `dio`, `http`, `supabase_flutter`, `cloud_firestore`, `hive`, `shared_preferences`, or a platform channel.
- A widget or cubit calling an API client directly where the project already has a repository for that data.
- A model or domain file importing `flutter/material.dart`, a widget, or a data source.
- A business rule in a widget: a permission check, a price, a status label, a validation.

**Dependency direction**
- Domain importing data or presentation; data importing presentation; a shared layer importing a feature.
- A dependency the project keeps out of a layer appearing inside it.

**Single source of truth**
- The same value kept in two places, such as a field on the `State` and a field in the cubit state, or the text of a controller and a string in state.
- A copy of server data held beside the cached original and allowed to drift.

**Data transformation**
- DTO to model mapping, formatting, sorting or filtering inside a widget instead of the mapper or repository that owns it.

**State placement**
- State held above the widgets that read it, so one field rebuilds the page.
- Screen state in a global provider or singleton that outlives the screen.
- Ephemeral UI state (text field content, tab index, scroll offset) stored in a cubit.
- The reverse, and the one that costs most: a clock, a ticker, a `Timer`, a `WidgetsBindingObserver`, a selected filter or any other app value owned by a widget's `State` where the project keeps state in a cubit, bloc or controller. The value belongs in the state class, and the widget reads it. A fix that moves one of these into a widget is a new finding, not a fix.

Where the project has no layers, say so in one line in the report and check only the rules that still apply. Proposing a new architecture is not part of a review.

## Clean code (weight 1.0)

- A `build()` method over 60 lines. This is the only line count the skill flags, and the report states the longest one.
- Magic numbers and strings where the project has tokens or constants.
- Naming that departs from the project's own style, not from a style you prefer.
- Dead code: unused imports, fields, parameters, commented-out blocks.
- A file over the project's own cap, when it states one.
- Widget code duplicated where a shared widget already exists.

## What is not a finding

- Preferences with no impact: trailing commas, quote style, blank lines, ordering of members.
- Anything the analyzer already enforces, unless it is currently failing.
- Anything outside the traced page's subtree.
- A hardcoded string or a locale problem. That goes to the localization choice, not to this list.
