---
name: flutter-motion-design
description: Design Flutter screens with deliberate motion. Use when designing, restyling or animating a Flutter screen, sheet, dialog, drawer, list, grid, sliver header, gesture, navigation transition, reveal, media, chart, splash, micro-interaction or accessibility flow; when the UI looks generic or AI generated; or for a motion audit before delivery. Writes a short screen inventory, resolves it against a fixed motion catalogue with a script, draws the plan as a page the user watches and chooses from, and builds only the rows that come back.
---

# Flutter motion design
Before work, read [lessons.md](lessons.md), and `lessons.local.md` if it exists. Write every new lesson to `lessons.local.md`; the rules are in [LESSONS.md](../LESSONS.md).

A method for building Flutter UI that looks designed by a person and moves with intent. Three pace modes, a fixed vocabulary, a catalogue the model never reads whole, and a hard performance and accessibility floor.

## When to use

Designing a new screen, sheet, dialog, list, onboarding, empty state or splash. Restyling a screen, or fixing one that looks generic. Adding transitions, micro-interactions, or a loading, success and error feel. Auditing a screen before delivery.

Not for pure logic, data or infrastructure work.

## Non-negotiables

1. **Read the project before you design.** Find the existing tokens: colours, type scale, spacing, radii, elevation, and any motion tokens. Never invent one. If something is missing, ask once, at most five questions, in one message.
2. **One accent colour.** It means active, now, or mine. It is not decoration.
3. **One hero per screen.** Motion shows where something came from, what changed, or that the app heard the user. It never exists to look busy.
4. **Reduced motion always.** Every animation goes through the gate in `references/policy.md`, with the outcome the catalogue row names.
5. **Numbers come from the catalogue, not from you.** You never invent a duration, a curve, a distance or a stagger.

6. **No motion proposal without a preview page.** After the selector returns a plan and before any motion Dart, draw it: one self-contained HTML page, one card per proposal, each card holding a 412x915 frame with the real proposed screen moving in it, the row's numbers under the frame, a reduced-motion toggle, and a Dart block with the exact values. The user picks from the page. Method, schema and commands: `references/preview.md`.
7. **No jank, no leaks.** Dispose every controller and ticker. Never animate layout. Profile before you claim it is smooth.
8. **Arabic and English are both first class.** Real RTL through directional APIs, never flipped pixels.
9. **Show before you rewrite.** For an existing screen, show a preview or a scratch route before replacing the real one.

## Workflow

**0. Scope.** Name the screen, its single job, and where the user arrives from and leaves to. If the job is not obvious, state your reading in one line and continue.

**1. Read the project.** Locate the theme, tokens, fonts and existing components, including any `ThemeExtension` that already carries durations or curves. If a token is missing, ask once, with your best guess attached to each question so a one-word answer is enough.

**2. Ask the pace.** Offer the three modes in the user's language, using the line in `references/policy.md`, and say which you would pick and why in one sentence. Wait for the answer before writing motion code.

**3. Write the inventory.** Twenty to forty lines describing the screen, using only the fixed vocabulary in `references/catalogue.md` (Elements and Events). One line per element, with its events:

```
screen: tasks_list
mode: medium
platforms: ios, android, web
hero: none
page: push
app_bar: scroll
drawer: open, close, edge-swipe
list: mount, insert, remove
list_tile: tap, scroll
checkbox: toggle_on
scroll_view: refresh, refresh_done
fab: tap
error_state: error, retry
```

Every element and event you list must exist in the vocabulary. If the screen needs a surface the vocabulary does not have, say so in the report instead of inventing a name.

**4. Resolve it.** Run the selector. It returns a five-line plan and writes `plan.json`:

```
python3 scripts/pick.py inventory.txt --plan-json plan.json
```

Read the plan, not the catalogue. The plan names each motion with its duration, curve, cost tier and exclusion. If it excluded something you expected, that is a decision: the exclusion is the answer, or the inventory is wrong.

**5. Draw it, and let the user choose.** Write the plan's rows and the geometry of each one as JSON, one `group` per area of the screen, then:

```sh
./mp check docs/motion/<screen>.json                 # resolves every row, prints the numbers
./mp build docs/motion/<screen>.json -o preview.html # one self-contained file
```

Hand over the page, not the path: attach the HTML in the chat, or send a URL to it. It makes no request of any kind, so it opens offline on a phone. Each card names the catalogue row it came from, draws the proposed screen moving in it, prints the duration, curve, travel and stagger the row resolves to, and carries a collapsible Dart block with the exact `Duration`, `Curves.*` and `SpringDescription`. Haptics, sound and cost tier C cannot be drawn, so they are side notes on the card. **Do not write motion Dart before the user has watched the page and picked a card.**

The page is a form, not a slideshow. Every card has a checkbox and its own `Calm | Medium | Bold` pace, every group header has a checkbox and a live count, and the summary panel lists what was ticked, grouped by area, with a `Copy` button and a select-the-text fallback. A card's own pace decides its numbers, its Dart and its motion: switch a card to Bold and it prints Bold's numbers for its own row and moves that way, while its neighbours keep theirs. The page never honours `prefers-reduced-motion` (the reviewer's OS setting must not hide the thing he is judging); reduced motion is a manual, preview-only toggle on the card and in the toolbar. The code you write afterwards still gates every animation on the platform setting.

**6. Build.** Use the implicit widget for one property change, and one controller for a sequence. Read `examples/<id>.dart` only for the rows you are actually implementing, and adapt it to the project's tokens. Register `MotionSpec` in the theme when the project has no motion tokens yet (`examples/motion_spec.dart`).

**7. Verify.** Check the reduced-motion gate on every animated surface, the cost tier of each motion, the accessibility rules in `references/accessibility.md`, then profile in profile mode on a device. Report what you measured and what you could not.

**8. Report.** The preview page and the card that was picked, the mode, the motions applied per interaction, the rows excluded and why, the tokens you asked for, what you verified, and what you could not verify.

## The preview and an interview pass

The preview obligation belongs to proposing motion, not to whichever skill started the conversation. When a requirements or interview pass is driving - numbered rounds of decisions, a recommended answer per question, nothing acted on until the user confirms a shared understanding - the motion questions in that pass are answered by watching the page, not by reading a description of it.

- **Generate the preview as soon as the screen, its content and the mode are settled.** Then the interview's motion questions are answered by the page instead of by a paragraph.
- **The preview is a proposal artifact, not implementation.** It writes no app code and changes nothing in the project: one HTML file, outside the app. It does not break a rule that says do not act yet. Implementation still waits for the explicit go-ahead.
- **Before the screen, the content or the mode are settled, say the preview comes once they are.** Do not generate a half-specified one.

## Imports

Flutter 3.50 deprecates the in-framework design libraries. Current code imports:

```dart
import 'package:material_ui/material_ui.dart';
import 'package:cupertino_ui/cupertino_ui.dart'; // only when you need Cupertino widgets or CupertinoPageTransitionsBuilder
```

Match the project you are working in. If it still imports `package:flutter/material.dart`, keep that and do not migrate it unasked: the examples here use `material_ui`, and swapping the import is the only change needed. `CupertinoPageTransitionsBuilder` moved to the Cupertino package in Flutter 3.44.

## Files

| File | Read it for |
|---|---|
| `references/policy.md` | Modes and their numbers, nine principles, one hero, reduced motion, tokens, never animate, anti-slop, audit |
| `references/performance.md` | Cost tiers, controller and ticker discipline, long lists, how to profile, what a device must confirm |
| `references/accessibility.md` | Announcements, focus, flashing limits, contrast and targets, RTL and Arabic |
| `references/packages.md` | Package facts and verdicts, only for a package row the plan returned |
| `examples/<id>.dart` | The code for one catalogue row, only when implementing it |
| `scripts/pick.py` | The selector: inventory in, plan out |
| `mp` | Short wrapper: `./mp check spec.json`, `./mp build spec.json -o preview.html` |
| `references/catalogue.md` | Data for the selector. Never read it into context |
| `references/preview.md` | The mandatory preview page: when to generate it, the spec, the blocks, the commands, and what the page cannot draw |
| `scripts/motion_preview.py`, `scripts/preview/` | The preview engine, as `check` and `build`, one module per job. Python 3.9+, standard library only |
| `assets/preview-template.html`, `preview.css`, `preview.js` | The page itself: layout, the selection layer, and the curve and spring solvers |
| `assets/example-spec.json`, `assets/example-preview.html` | A worked example and the page it builds |

## Scope

Flutter on iOS, Android, web, macOS, Windows and Linux. No spatial computing, watchOS, home-screen widgets, Live Activities or TV: Flutter has no runtime there. Where a technique needs an OS-drawn surface, the example says so.
