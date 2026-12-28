# Motion catalogue

Data file, read by `scripts/pick.py`. Do not load it into context: run the selector and read only the rows it returns.

## Columns

`id | element | event | target | d | curve | pkg | cost | tier | reduced | not-for`

- `element`, `event` - comma-separated alternatives, matched against the inventory.
- `target` - what actually moves or changes. This is the sentence the agent implements.
- `d` - duration in ms for `calm/medium/bold`. `-` means the motion is not used in that mode. `0` means the change happens with no animation (state only).
- `curve` - curve name, `spring(<ms>,<bounce>)`, or `physics` for a simulation driven by gesture velocity.
- `pkg` - `core` (Flutter SDK) or a package id from `packages.md`.
- `cost` - `A` compositor only (transform, opacity), `B` one raster per frame (clip, blur, shader, size), `C` layout or paint of a large subtree (needs a device profile).
- `tier` - `core` (always eligible) or `hero` (one per screen, opt-in).
- `reduced` - what reduced motion does instead: `instant`, `fade`, `none` (motion is already safe).
- `not-for` - the hard exclusion. If a row applies, its exclusion is part of the decision.

## Vocabulary

### Elements

`page, app_bar, app_bar_large, bottom_nav, nav_rail, tab_bar, drawer, end_drawer, nav_drawer, dialog, bottom_sheet, cupertino_sheet, menu, popover, tooltip, snackbar, toast, banner, coach_mark, search_view, search_bar, list, list_tile, grid, table, reorderable_list, dismissible_row, swipe_action, draggable, expansion_tile, expansion_panel_list, scroll_view, sliver_header, nested_scroll, carousel, page_indicator, stepper, button, icon_button, fab, chip, toggle, checkbox, radio, segmented_button, slider, text_field, badge, avatar, counter, progress, skeleton, image, video, audio, chart, live_indicator, empty_state, error_state, success_state, onboarding, splash, logo, wordmark, hero_target, window, drop_target, cursor, focus, keyboard, live_region, media_query`

### Events

`mount, appear, disappear, push, pop, open, close, tap, press, long_press, drag, drag_release, swipe, fling, scroll, overscroll, snap, focus, blur, hover, select, toggle_on, toggle_off, expand, collapse, insert, remove, reorder, load, loaded, refresh, refresh_done, error, retry, success, copy, like, save, value_change, stream, time, resize, drop, keyboard, first_run, back_gesture, platform_back, empty, complete`

## Rows

### Navigation and routing

| id | element | event | target | d | curve | pkg | cost | tier | reduced | not-for |
|---|---|---|---|---|---|---|---|---|---|---|
| nav.push | page | push | incoming route: fade plus rise from below | 250/600/1200 | outCubic | core | A | core | instant | fullscreen route that also carries a hero |
| nav.pop | page | pop | outgoing route: fade plus drop | 200/400/800 | inCubic | core | A | core | instant | reversing a forward action |
| nav.hero | hero_target | push | one shared element flying with the route transition | -/600/1200 | outCubic | core | B | hero | fade | more than one per screen, list items, text |
| nav.transitions-theme | page | push | PageTransitionsTheme map, one builder per platform | 0/0/0 | platform | core | A | core | instant | a per-route builder that fights the theme |
| nav.predictive-back | page | platform_back | gesture-driven shrink and corner radius of the route below | 0/0/0 | linear | core | A | core | instant | web, iOS |
| nav.ios-back-swipe | page | back_gesture | edge drag with parallax on the route below | 0/0/0 | linear | core | A | core | instant | Android-only apps |
| nav.container-transform | page | push | bounds morph from card to page | -/300/600 | fastOutSlowIn | animations | B | core | fade | full-screen routes with no shared bounds |
| nav.shared-axis | page | push | X, Y or Z axis slide plus fade | -/300/600 | fastOutSlowIn | animations | A | core | fade | nested tab inside a tab |
| nav.fade-through | page | push | fade out then in with scale 0.92 | -/210/420 | fastOutSlowIn | animations | A | core | fade | a route with a hero |
| nav.tab-switch | tab_bar | select | content cross-fade plus indicator slide | 120/200/400 | inOutCubic | core | A | core | fade | more than five tabs |
| nav.bottom-nav | bottom_nav | select | selection indicator plus icon scale | 120/180/360 | outCubic | core | A | core | instant | four or more destinations with labels |
| nav.rail | nav_rail | select | indicator grows, label fades in | 120/200/400 | outCubic | core | A | core | instant | rail that resizes the body width |
| nav.stepper | stepper | select | step slides, completed step draws a check | 150/240/480 | inOutCubic | core | A | core | fade | more than seven steps |
| nav.page-indicator | page_indicator | scroll | dot stretches with page offset | 120/180/360 | outCubic | smooth_page_indicator | A | core | instant | more than ten pages |
| nav.carousel | carousel | scroll | item snap plus edge scale | 200/280/560 | outCubic | core | A | core | instant | auto-play when reduced motion is on |
| nav.theme-switch | page | tap | light to dark cross-fade | 0/200/400 | inOutCubic | core | B | core | instant | full-screen white flash |

### Drawer and scaffold

| id | element | event | target | d | curve | pkg | cost | tier | reduced | not-for |
|---|---|---|---|---|---|---|---|---|---|---|
| drawer.open | drawer | open | panel slides in from the start edge, scrim fades | 200/300/600 | outCubic | core | A | core | instant | drawer with a live video inside |
| drawer.close | drawer | close | panel slides out, scrim fades | 180/250/500 | inCubic | core | A | core | instant | - |
| drawer.edge-swipe | drawer | swipe | drag from the edge reveals the panel under the finger | 0/0/0 | linear | core | A | core | instant | horizontal carousels at the edge |
| drawer.nav-drawer | nav_drawer | open | destination indicator morphs to the selected row | 150/220/440 | outCubic | core | A | core | instant | more than twelve destinations |
| drawer.end | end_drawer | open | panel slides in from the end edge, mirrored in RTL | 200/300/600 | outCubic | core | A | core | instant | - |
| drawer.scaffold-body | page | open | body scales to 0.94 and shifts behind the drawer | -/0/0 | inOutCubic | core | A | core | instant | Android predictive back |

### App bar and slivers

| id | element | event | target | d | curve | pkg | cost | tier | reduced | not-for |
|---|---|---|---|---|---|---|---|---|---|---|
| appbar.scroll-tint | app_bar | scroll | surface tint and hairline appear past 8 px of scroll | 100/150/300 | linear | core | B | core | instant | transparent bar over media |
| appbar.medium-collapse | app_bar_large | scroll | medium bar collapses its extra row of height | 0/0/0 | linear | core | A | core | instant | - |
| appbar.large-collapse | app_bar_large | scroll | large title shrinks and fades into the small title | 0/0/0 | linear | core | A | core | instant | title longer than one line |
| sliver.pinned-header | sliver_header | scroll | PinnedHeaderSliver fades its title in as content scrolls behind | 100/160/320 | linear | core | A | core | instant | header whose height is unknown before layout |
| sliver.floating-header | sliver_header | scroll | SliverFloatingHeader returns on forward scroll, hides on back | 300/300/600 | easeInOut | core | A | core | instant | lists shorter than two headers |
| sliver.snap | scroll_view | snap | partially visible header snaps into view at gesture end | 200/300/600 | outCubic | core | A | core | instant | nested scroll views |
| sliver.persistent-delegate | sliver_header | scroll | SliverPersistentHeaderDelegate shrink with parallax | 0/0/0 | linear | core | B | core | instant | a delegate rebuilt every frame |
| nested.scroll-coord | nested_scroll | scroll | inner and outer headers coordinate, overlap absorbed | 0/0/0 | linear | core | B | core | instant | two nested scroll views inside each other |
| list.jump-free | list | scroll | super_sliver_list keeps scroll offset exact on jump and insert | 0/0/0 | linear | super_sliver_list | A | core | instant | lists under 100 items |

### Lists, grids and reordering

| id | element | event | target | d | curve | pkg | cost | tier | reduced | not-for |
|---|---|---|---|---|---|---|---|---|---|---|
| list.stagger | list | mount | first screenful enters with a staggered fade and rise | 0/450/900 | outCubic | core | A | core | fade | items below the fold, lists longer than a screenful |
| list.insert | list | insert | AnimatedList inserts with fade plus slide, others shift | 150/250/500 | outCubic | core | A | core | instant | - |
| list.remove | list | remove | AnimatedList removes with fade plus size collapse | 200/350/700 | inOutCubic | core | B | core | instant | removing more than one row at a time |
| grid.insert | grid | insert | AnimatedGrid inserts and reflows neighbours | 150/250/500 | outCubic | core | A | core | instant | - |
| grid.remove | grid | remove | AnimatedGrid removes with size collapse | 200/350/700 | inOutCubic | core | B | core | instant | - |
| sliver-grid.insert | grid | insert | SliverAnimatedGrid insert inside a CustomScrollView | 150/250/500 | outCubic | core | A | core | instant | - |
| sliver-grid.remove | grid | remove | SliverAnimatedGrid remove with size collapse | 200/350/700 | inOutCubic | core | B | core | instant | - |
| list.reorder | reorderable_list | reorder | lifted row scale 1.04, gap closes, spring settle with release velocity | 180/240/300 | spring(400,0.2) | core | B | core | instant | reordering inside a nested scrollable |
| list.dismiss | dismissible_row | swipe | row follows the finger, then collapses its height | 180/260/520 | outCubic | core | B | core | instant | multi-select lists |
| list.multi-dismiss | dismissible_row | swipe | several rows dismiss and collapse in sequence | 180/260/520 | inOutCubic | core | B | core | instant | more than three rows at once |
| list.swipe-actions | swipe_action | swipe | actions reveal behind the row, snap open or closed | 180/240/480 | outCubic | core | A | core | instant | - |
| list.drag-feedback | draggable | drag | feedback lifts to 1.03, source becomes a placeholder | 0/120/240 | outCubic | core | A | core | instant | - |
| list.long-press-drag | draggable | long_press | LongPressDraggable pickup after 300 ms hold | 120/180/360 | outCubic | core | A | core | instant | controls that already own long press |
| list.flip-reflow | list | reorder | FLIP: animate position only, never size | 200/300/600 | inOutCubic | core | B | core | instant | items whose size also changes |
| table.sort | table | reorder | rows reflow to their new sort position | 180/240/480 | inOutCubic | core | B | core | instant | more than 50 visible rows |

### Expansion

| id | element | event | target | d | curve | pkg | cost | tier | reduced | not-for |
|---|---|---|---|---|---|---|---|---|---|---|
| expansion.tile | expansion_tile | expand | body size grows, trailing arrow turns | 140/200/400 | inOutCubic | core | B | core | instant | body containing a scrollable |
| expansion.panel | expansion_panel_list | expand | one panel opens while siblings close | 140/200/400 | inOutCubic | core | B | core | instant | more than six panels open at once |
| expansion.collapse | expansion_tile | collapse | body size shrinks, arrow returns | 100/160/320 | inOutCubic | core | B | core | instant | - |

### Overlays

| id | element | event | target | d | curve | pkg | cost | tier | reduced | not-for |
|---|---|---|---|---|---|---|---|---|---|---|
| overlay.dialog | dialog | open | barrier fades, dialog scales 0.92 to 1 and rises | 250/600/1200 | outBack | core | A | core | fade | full-screen content in a dialog |
| overlay.dialog-close | dialog | close | dialog fades and scales down, barrier clears | 200/400/800 | inCubic | core | A | core | instant | - |
| overlay.dialog-style | dialog | open | AnimationStyle overrides the route duration only | 0/0/0 | linear | core | A | core | instant | AnimationStyle.noAnimation in production |
| overlay.sheet | bottom_sheet | open | sheet slides up from 24 px below, barrier fades | 260/600/1200 | outCubic | core | A | core | instant | content taller than the screen |
| overlay.sheet-style | bottom_sheet | open | sheetAnimationStyle sets duration and reverse duration | 0/0/0 | linear | core | A | core | instant | noAnimation on a dismissible sheet |
| overlay.sheet-drag | bottom_sheet | drag | sheet follows the finger, snaps by distance or velocity | 180/220/300 | spring(400,0.2) | core | A | core | instant | sheet containing a map or camera |
| overlay.cupertino-sheet | cupertino_sheet | open | CupertinoSheetRoute slides up, previous route stacks behind | 0/0/0 | platform | core | A | core | instant | Android-only apps |
| overlay.menu | menu | open | MenuAnchor grows from the anchor with a fade | 100/150/300 | outCubic | core | A | core | instant | menus over 12 items |
| overlay.popover | popover | open | panel scales from the anchor point | 120/180/360 | outCubic | core | A | core | instant | anchors near the screen edge |
| overlay.tooltip | tooltip | long_press | tooltip fades in after waitDuration | 100/150/300 | linear | core | A | core | instant | text the user must read immediately |
| overlay.snackbar | snackbar | appear | bar slides up, waits, slides down | 150/250/500 | outCubic | core | A | core | instant | snackbar with an action that must not time out |
| overlay.toast | toast | appear | overlay toast fades and lifts, then leaves | 150/220/440 | outCubic | core | A | core | instant | anything blocking a control |
| overlay.banner | banner | appear | MaterialBanner slides in below the app bar | 150/250/500 | outCubic | core | A | core | instant | - |
| overlay.coach-mark | coach_mark | first_run | spotlight grows on the target, copy steps through | -/300/600 | outCubic | core | B | core | instant | every launch, more than three steps |
| overlay.search-expand | search_view | open | SearchAnchor view expands from the bar | 0/300/600 | fastOutSlowIn | core | B | core | fade | - |
| overlay.search-suggest | search_bar | stream | suggestion rows enter as results arrive | 100/160/320 | outCubic | core | A | core | instant | - |
| overlay.fab-morph | fab | open | FAB morphs into a sheet or a row of actions | -/300/600 | outCubic | core | B | hero | fade | FAB that also needs a hero elsewhere |
| overlay.fab-extend | fab | tap | extended FAB grows its label | 120/200/400 | outCubic | core | A | core | instant | - |
| overlay.fab-snackbar | fab | appear | FAB lifts above the snackbar and returns | 150/250/500 | outCubic | core | A | core | instant | - |

### Controls and micro-interactions

| id | element | event | target | d | curve | pkg | cost | tier | reduced | not-for |
|---|---|---|---|---|---|---|---|---|---|---|
| button.press | button | press | scale 0.97 and a tint on pointer down | 80/120/240 | outCubic | core | A | core | none | text links, destructive confirms |
| button.ink | button | tap | ripple from the tap point | 0/0/0 | linear | core | A | core | instant | - |
| icon-button.press | icon_button | press | icon scales 0.9 and tints | 80/120/240 | outCubic | core | A | core | none | - |
| toggle.switch | toggle | toggle_on, toggle_off | thumb slides, track tints | 120/180/360 | outCubic | core | A | core | instant | - |
| checkbox.tick | checkbox | toggle_on | box fills, check draws | 100/150/300 | outCubic | core | A | core | instant | - |
| radio.fill | radio | select | inner dot scales in | 100/140/280 | outCubic | core | A | core | instant | - |
| chip.select | chip | select | fill and check appear | 100/160/320 | outCubic | core | A | core | instant | - |
| segmented.select | segmented_button | select | selection thumb slides to the segment | 120/200/400 | inOutCubic | core | A | core | instant | more than five segments |
| slider.drag | slider | drag | thumb grows, value bubble follows | 80/120/240 | outCubic | core | A | core | none | - |
| field.focus | text_field | focus | border thickens, label floats to the top | 100/160/320 | outCubic | core | B | core | instant | - |
| field.blur | text_field | blur | border returns, error text settles | 100/160/320 | outCubic | core | B | core | instant | - |
| like.save | icon_button | like, save | icon pops 1.0 to 1.2 and back, light haptic | 0/180/360 | outBack | core | A | core | instant | icons in a dense toolbar |
| copy.to-clipboard | icon_button | copy | icon swaps to a check, confirmation appears | 100/160/320 | outCubic | core | A | core | instant | silent copies with no feedback at all |
| badge.pop | badge | value_change | badge scales in on a new count | 100/160/320 | outBack | core | A | core | instant | - |
| value.change | counter | value_change | digits slide in the direction of the change | 120/180/360 | outCubic | core | A | core | instant | numbers wider than the container |
| avatar.stack | avatar | mount | avatars overlap and reveal in order | 100/160/320 | outCubic | core | A | core | instant | - |
| progress.indeterminate | progress | load | indeterminate sweep, static bar when reduced | 1200/1400/1100 | linear | core | B | core | instant | a second loader on the same screen |
| skeleton.shimmer | skeleton | load | shimmer sweep across skeleton rows | 1200/1400/1100 | linear | skeletonizer | B | core | instant | content that loads in under 200 ms |
| skeleton.to-content | skeleton | loaded | skeleton cross-fades into real content | 150/220/440 | outCubic | core | A | core | instant | layout that changes shape when loaded |
| pull-refresh.spin | scroll_view | refresh | indicator rotates while the request runs | 150/250/500 | linear | core | A | core | instant | - |
| pull-refresh.done | scroll_view | refresh_done | indicator becomes a check, then retracts | 150/250/500 | outCubic | core | A | core | instant | - |

### State and feedback

| id | element | event | target | d | curve | pkg | cost | tier | reduced | not-for |
|---|---|---|---|---|---|---|---|---|---|---|
| state.empty | empty_state | empty | illustration fades and rises once | 0/300/600 | outCubic | core | A | core | fade | empty state that repeats on every rebuild |
| state.error | error_state | error | inline message shakes 3 times by 4 px | 150/180/360 | inOutCubic | core | A | core | instant | full-screen errors, text the user is reading |
| state.retry | error_state | retry | retry button shows its own spinner | 100/160/320 | linear | core | A | core | instant | - |
| state.success | success_state | success | check scales in with one light haptic | 150/220/440 | outBack | core | A | core | instant | every save, anything repeated |
| state.onboarding | onboarding | first_run | staged pages, one hero per step | -/600/1200 | outCubic | core | B | hero | fade | every launch after the first |
| state.onboarding-done | onboarding | complete | final step settles into the home screen | -/380/760 | inOutCubic | core | B | core | fade | no matching home target |
| state.live-indicator | live_indicator | stream | dot pulses while data is live | 1200/1400/1100 | linear | core | A | core | instant | pulsing behind text |

### Splash and brand

| id | element | event | target | d | curve | pkg | cost | tier | reduced | not-for |
|---|---|---|---|---|---|---|---|---|---|---|
| splash.staged | splash | mount | staged timeline: logo, wordmark, then content | 900/1400/1800 | outCubic | core | B | hero | fade | anything over 1900 ms total |
| splash.min-display | splash | mount | hold for a minimum, tap to skip after 400 ms | 600/800/1600 | linear | core | A | core | instant | a splash with nothing to hold |
| splash.exit | splash | disappear | splash exit into the home header position | 0/380/760 | inOutCubic | core | B | core | fade | no matching target on the home screen |
| logo.path-draw | logo | mount | PathMetric draws the mark stroke by stroke | 600/800/1600 | linear | core | B | core | fade | marks with hundreds of subpaths |
| wordmark.glyph-stagger | wordmark | mount | per-glyph fade and rise, whole words in Arabic | 0/20/40 | outCubic | core | B | core | fade | Arabic script, more than 8 glyphs |
| logo.scale-settle | logo | mount | mark scales in and settles with one small overshoot | 250/380/520 | spring(600,0.15) | core | A | core | fade | - |

### Gestures and physics

| id | element | event | target | d | curve | pkg | cost | tier | reduced | not-for |
|---|---|---|---|---|---|---|---|---|---|---|
| gesture.pinch | image | drag | pinch zooms within bounds, double tap resets | 0/0/0 | linear | core | B | core | instant | images smaller than the viewport |
| gesture.knob | slider | drag_release | rotation follows the finger, detent springs on release | 180/240/300 | spring(400,0.2) | core | A | core | instant | knobs with fewer than 3 detents |
| gesture.drag-confirm | slider | drag | thumb follows the finger, springs back or completes | 180/240/480 | outCubic | core | A | core | instant | a plain button would do |
| gesture.fling | scroll_view | fling | VelocityTracker velocity hands off to a simulation | 0/0/0 | physics | core | A | core | instant | content that cannot scroll |
| gesture.custom-simulation | scroll_view | scroll | a custom Simulation drives the value, not a curve | 0/0/0 | physics | core | A | core | instant | - |
| gesture.scroll-spring | scroll_view | overscroll | ScrollSpringSimulation returns the edge with overshoot | 0/0/0 | physics | core | A | core | instant | web, where overscroll is native |
| gesture.scroll-reveal | list_tile | scroll | rows fade and rise as they enter the viewport | 0/300/600 | outCubic | core | A | core | instant | long lists, rows above the fold |
| gesture.parallax | image | scroll | image translates at a factor of the scroll | 0/0/0 | linear | core | A | core | instant | reduced motion, text on top of the image |

### Media and data

| id | element | event | target | d | curve | pkg | cost | tier | reduced | not-for |
|---|---|---|---|---|---|---|---|---|---|---|
| media.image-fade | image | load | decoded image fades in over its placeholder | 150/220/440 | outCubic | core | A | core | instant | images already cached |
| media.blur-up | image | load | blurred thumb cross-fades into the full image | 150/250/500 | outCubic | core | B | core | fade | images over 2000 px, BackdropFilter |
| media.image-open | image | tap | thumbnail expands into a full-screen viewer | -/300/600 | outCubic | core | B | core | fade | - |
| media.video-controls | video | tap | controls fade in and auto-hide after 3 s | 150/200/400 | linear | core | A | core | instant | paused video |
| media.waveform | audio | stream | level bars follow the amplitude | 0/0/0 | linear | core | B | core | instant | - |
| media.mic-level | audio | stream | level ring pulses with input | 0/0/0 | linear | core | B | core | instant | reduced motion |
| media.lottie | logo | mount | Lottie one-shot on first frame | 0/0/0 | linear | lottie | B | core | fade | looping decorative Lottie |
| media.rive | image | tap | Rive state machine reacts to input | 0/0/0 | linear | rive | B | core | instant | web without canvaskit |
| data.chart-draw | chart | load | path draws in, axes fade | 0/600/1200 | outCubic | core | B | core | fade | more than 3 series |
| data.chart-morph | chart | value_change | bars and lines morph to the new values | 200/400/800 | inOutCubic | core | B | core | instant | - |
| data.countdown | counter | time | digits flip each second | 100/160/320 | outCubic | core | A | core | instant | - |
| data.ticker | live_indicator | stream | value slides when new data lands | 120/180/360 | outCubic | core | A | core | instant | updates faster than 4 per second |
| data.odometer | counter | value_change | digit wheels roll to the new value | 150/250/500 | outCubic | core | A | core | instant | - |
| data.sync | live_indicator | stream | sync icon pulses only while a request is in flight | 1200/1400/1100 | linear | core | A | core | instant | reduced motion |
| data.offline | banner | appear | offline bar slides in and stays | 150/250/500 | outCubic | core | A | core | instant | - |

### Desktop and web

| id | element | event | target | d | curve | pkg | cost | tier | reduced | not-for |
|---|---|---|---|---|---|---|---|---|---|---|
| desktop.hover | cursor | hover | tint and pointer cursor on hover | 80/120/240 | linear | core | A | core | none | touch-only targets |
| desktop.focus-ring | focus | focus | focus ring fades in, never animated on scroll | 80/120/240 | linear | core | A | core | none | - |
| desktop.keyboard | keyboard | keyboard | shortcut feedback, no motion on key repeat | 80/120/240 | outCubic | core | A | core | instant | - |
| desktop.window-resize | window | resize | reflow at the new size, animate nothing | 0/0/0 | linear | core | C | core | instant | animating size or padding |
| desktop.drop-target | drop_target | drop | target highlights, then the item lands | 120/180/360 | outCubic | core | A | core | instant | - |
| desktop.tray | window | open | window reveals from the tray | 150/250/500 | outCubic | core | A | core | instant | - |
| desktop.scrollbar | scroll_view | scroll | thumb fades in on scroll and out after idle | 150/250/500 | linear | core | A | core | instant | - |
| web.reduced-pref | media_query | load | prefers-reduced-motion is read, not assumed | 0/0/0 | linear | core | A | core | instant | - |

### Accessibility

| id | element | event | target | d | curve | pkg | cost | tier | reduced | not-for |
|---|---|---|---|---|---|---|---|---|---|---|
| a11y.announce | live_region | value_change | change is announced, not only animated | 0/0/0 | linear | core | A | core | none | visual-only feedback |
| a11y.focus-move | focus | open | focus moves to the new surface after a route or dialog | 0/0/0 | linear | core | A | core | instant | - |
| a11y.flash-cap | live_indicator | stream | no more than 3 flashes per second, ever | 0/0/0 | linear | core | A | core | instant | any flash above 3 Hz |

## Implicit widget index

Use these before reaching for a controller. Each one animates one property and disposes itself.

| widget | use for | cost | note |
|---|---|---|---|
| AnimatedContainer | colour, radius, padding, size on one box | B | size change is layout: keep it small |
| AnimatedOpacity | fade a subtree | A | prefer `AnimatedSwitcher` for content swap |
| AnimatedPadding | inset change | B | layout, so keep it to one box |
| AnimatedPositioned | position inside a Stack | A | needs a Stack with a fixed size |
| AnimatedAlign | alignment change inside a parent | A | - |
| AnimatedScale | press and focus scale | A | - |
| AnimatedRotation | chevrons, refresh, knobs | A | - |
| AnimatedSlide | offset by a fraction of the child size | A | no layout |
| AnimatedSize | one region growing or collapsing | B | never wrap a scrollable |
| AnimatedSwitcher | swap one child for another with a transition | A | key the child or it will not switch |
| AnimatedCrossFade | two children, one visible | A | sizes both children |
| AnimatedDefaultTextStyle | text style change | B | - |
| AnimatedIcon | Material icon state (menu, play, arrow) | A | needs an `AnimationController` for progress |
| AnimatedTheme | theme change across a subtree | B | do it once at the root |
| AnimatedPhysicalModel | elevation and shadow change | B | shadow re-rasters |
| AnimatedModalBarrier | barrier colour change | A | - |
| TweenAnimationBuilder | one value, on demand, no controller | A | the smallest correct tool for a one-off |
| DecoratedBoxTransition | decoration change | B | - |
| SizeTransition | reveal a region on a controller | B | inside an explicit sequence only |
| FadeTransition, SlideTransition, ScaleTransition, RotationTransition | compositor-only transitions on a controller | A | - |
| PositionedTransition, RelativePositionedTransition, AlignTransition, DefaultTextStyleTransition | transitions driven by a controller inside a Stack or text | A | - |
| AnimatedBuilder | rebuild only the animated part | A | pass `child:` so it is not rebuilt |
| AnimatedList, SliverAnimatedList, AnimatedGrid, SliverAnimatedGrid | insert and remove with animation | B | one key per item |
| ImplicitlyAnimatedWidget | a custom implicit widget for a project token | A | subclass it rather than hand-rolling a controller |

## Coverage manifest

Every row must appear here, and every entry must name a real row. `tests/test_catalogue.py` enforces both directions.

| surface | rows |
|---|---|
| MaterialPageRoute push and pop | nav.push, nav.pop |
| Hero and shared element | nav.hero, media.image-open, splash.exit |
| PageTransitionsTheme per platform | nav.transitions-theme |
| Predictive back, iOS back swipe | nav.predictive-back, nav.ios-back-swipe |
| Container transform, shared axis, fade through | nav.container-transform, nav.shared-axis, nav.fade-through |
| TabBar, NavigationBar, NavigationRail | nav.tab-switch, nav.bottom-nav, nav.rail |
| Stepper, CarouselView, PageView indicator | nav.stepper, nav.carousel, nav.page-indicator |
| Theme change | nav.theme-switch |
| Drawer, endDrawer, edge swipe | drawer.open, drawer.close, drawer.edge-swipe, drawer.end |
| NavigationDrawer | drawer.nav-drawer |
| Scaffold body behind a drawer | drawer.scaffold-body |
| AppBar tint, medium and large collapse | appbar.scroll-tint, appbar.medium-collapse, appbar.large-collapse |
| SliverPersistentHeader | sliver.persistent-delegate |
| SliverFloatingHeader, FloatingHeaderSnapMode | sliver.floating-header, sliver.snap |
| PinnedHeaderSliver | sliver.pinned-header |
| SliverAppBar collapse | appbar.medium-collapse, appbar.large-collapse |
| NestedScrollView and SliverOverlapAbsorber | nested.scroll-coord |
| SliverList and SliverGrid with huge item counts | list.jump-free |
| ListView stagger, AnimatedList, SliverAnimatedList | list.stagger, list.insert, list.remove |
| AnimatedGrid and SliverAnimatedGrid | grid.insert, grid.remove, sliver-grid.insert, sliver-grid.remove |
| ReorderableListView | list.reorder |
| Dismissible, single and batch | list.dismiss, list.multi-dismiss |
| Swipe actions | list.swipe-actions |
| Draggable, LongPressDraggable | list.drag-feedback, list.long-press-drag |
| FLIP reflow, table sort | list.flip-reflow, table.sort |
| ExpansionTile, ExpansionPanelList | expansion.tile, expansion.panel, expansion.collapse |
| Dialog and showGeneralDialog | overlay.dialog, overlay.dialog-close |
| AnimationStyle on a dialog | overlay.dialog-style |
| Modal bottom sheet and DraggableScrollableSheet | overlay.sheet, overlay.sheet-drag |
| AnimationStyle on a sheet | overlay.sheet-style |
| CupertinoSheetRoute | overlay.cupertino-sheet |
| MenuAnchor, PopupMenuButton | overlay.menu |
| Popover, Tooltip | overlay.popover, overlay.tooltip |
| SnackBar, MaterialBanner, toast | overlay.snackbar, overlay.banner, overlay.toast |
| Coach marks and spotlight | overlay.coach-mark |
| SearchAnchor, SearchBar | overlay.search-expand, overlay.search-suggest |
| FloatingActionButton morph and extend | overlay.fab-morph, overlay.fab-extend, overlay.fab-snackbar |
| Button press, ripple | button.press, button.ink, icon-button.press |
| Switch, Checkbox, Radio, Chip | toggle.switch, checkbox.tick, radio.fill, chip.select |
| SegmentedButton | segmented.select |
| Slider | slider.drag, gesture.knob |
| TextField focus and validation | field.focus, field.blur |
| Like, save, copy to clipboard | like.save, copy.to-clipboard |
| Badge, avatar stack, value change | badge.pop, avatar.stack, value.change |
| Progress indicator, skeleton | progress.indeterminate, skeleton.shimmer, skeleton.to-content |
| RefreshIndicator | pull-refresh.spin, pull-refresh.done |
| Empty, error, success, retry states | state.empty, state.error, state.retry, state.success |
| First run and onboarding | state.onboarding, state.onboarding-done |
| Live and offline indicators | state.live-indicator, data.sync, data.offline |
| Splash, logo, wordmark | splash.staged, splash.min-display, splash.exit, logo.path-draw, wordmark.glyph-stagger, logo.scale-settle |
| InteractiveViewer pinch | gesture.pinch |
| VelocityTracker, fling handoff | gesture.fling |
| Custom Simulation, ScrollSpringSimulation | gesture.custom-simulation, gesture.scroll-spring |
| Drag to confirm | gesture.drag-confirm |
| Scroll reveal, parallax | gesture.scroll-reveal, gesture.parallax |
| Image fade, blur-up, viewer | media.image-fade, media.blur-up, media.image-open |
| Video controls, waveform, mic level | media.video-controls, media.waveform, media.mic-level |
| Lottie, Rive | media.lottie, media.rive |
| Chart draw and morph, countdown, ticker, odometer | data.chart-draw, data.chart-morph, data.countdown, data.ticker, data.odometer |
| Hover, focus ring, keyboard | desktop.hover, desktop.focus-ring, desktop.keyboard |
| Window resize, tray, scrollbar | desktop.window-resize, desktop.tray, desktop.scrollbar |
| Drag and drop onto a window | desktop.drop-target |
| Web prefers-reduced-motion | web.reduced-pref |
| Screen reader announcement and focus | a11y.announce, a11y.focus-move |
| Photosensitive flashing cap | a11y.flash-cap |

## Out of scope

Not motion surfaces in Flutter, so no row exists and none should be invented: visionOS and spatial computing, watchOS, Android home-screen widgets, Live Activities, Apple TV (Flutter has no runtime there); After Effects export and Figma plugin specifics (process, not a Flutter API); video and audio encoding; game loops.
