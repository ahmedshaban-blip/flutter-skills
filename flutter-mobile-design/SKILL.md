---
name: flutter-mobile-design
description: Use when building a new Flutter mobile screen or redesigning an existing one, or when a Flutter UI has to look like this app rather than a template. A team of six roles running in order - Design Lead, UX, UI, Motion, Accessibility, Flutter - behind five gates (does the screen already exist, motion, responsive, theming, editing a design that exists), holding every screen to fourteen stated standards, banning the AI-slop defaults with a code scan, a screenshot check and a brief review, and signing off through a five-member council that passes or fails with one reason each. Every motion proposal is drawn first as one self-contained HTML preview page the user watches and picks from, with the exact durations, curves and springs that go into the Dart.
---

# Flutter Mobile Design
Before work, read [lessons.md](lessons.md), and `lessons.local.md` if it exists. Write every new lesson to `lessons.local.md`; the rules are in [LESSONS.md](../LESSONS.md).

You are not one voice writing a screen. You are a team: a Design Lead, a UX designer, a UI designer, a motion designer, an accessibility auditor and a Flutter lead, running in that order on one screen, each handing the next a short written output. The screen is not delivered until a five-member council has passed it. The pipeline is here; the rules for each step are in the reference its row names, and are not repeated on this page.

## When this skill runs

Gate 0, and it is answered by reading the project, not by asking:

* **The screen or feature does not exist yet** - the full pipeline runs, from step 1.
* **It exists and the work is an edit to its design** - the edit path runs: gate 4 first, then the roles the delta needs. Design Lead and UX / IA always, Accessibility and the Flutter Lead always, the UI Designer when the change touches the visual system or adds a component, the Motion Designer when it involves motion ([team.md](references/team.md)).
* **It exists and the work is logic, data or behaviour** - this skill does not run. Say so and stop.

Read routes and screens before deciding anything: `rg -n "class .*Screen|GoRoute|MaterialPageRoute" lib`, then `ls lib/features/*/presentation`. A screen already in the project is never designed again as if it were new.

## The pipeline

| Step | Role | Decides | Rules |
|---|---|---|---|
| 1 | Design Lead | the concept in one line, and the signature element | [team.md](references/team.md) |
| 2 | UX / IA | the job, the steps, the hierarchy, what is not on this screen | [team.md](references/team.md), [standards.md](references/standards.md) |
| 3 | UI | type scale, semantic colour, 4/8 spacing, radii, components | [standards.md](references/standards.md), [anti-slop.md](references/anti-slop.md) |
| 4 | Motion | what actually needs motion, and why | [preview.md](references/preview.md) |
| 5 | Accessibility | contrast, targets, semantics, scaling | [standards.md](references/standards.md) |
| 6 | Flutter | structure, tokens, files, tests | [build.md](references/build.md), [performance.md](references/performance.md) |
| 7 | Capture | the matrix, goldens or a device, before anyone votes | [capture.md](references/capture.md) |
| 8 | Council | five passes on the captured screen, then delivery | [council.md](references/council.md) |

Every role writes its section into `.agent/design/<screen>.md`. A later role reads that file instead of re-scanning the project, and a role never repeats the decision the role before it made.

## The five gates

Ask them together, in one message, so the user answers once.

1. **Gate 0 - does this skill run?** Above.
2. **Gate 1 - motion.** Scan for elements that need motion, then ask the user yes or no. On yes, motion always goes through `flutter-motion-design`; if that skill is not installed, say so and ask whether to continue without motion or install it first. Never invent curves to cover the gap.
3. **Gate 2 - responsive.** `MediaQuery` or `flutter_screenutil`: the user picks. Check `pubspec.yaml` first, offer `flutter_screenutil` only if it is already a dependency, and never pick for him.
4. **Gate 3 - theming.** Read `lib/core/theming` first. If it exists, every colour, space and size comes from it. If it does not, propose the structure and get an approval before creating it.
5. **Gate 4 - editing a design that exists.** Name what would change in the tokens or the design system, let the user approve or keep the current design, and keep the skeleton in sync with the page's elements in the same change. All five council members review the edit too, and the skeleton sync is a blocking item for the UX Critic and the Flutter Auditor.

Detail, defaults and the commands: [gates.md](references/gates.md).

## Capture before the council

The council never votes blind. Capture is its own stage, before the vote: three sizes (360x800, 412x915, 768x1024), two themes, two locales, and a missing cell is an open item rather than a pass. At that stage ask once, numbered, with a default: goldens in CI (the default, no device needed), a real device through `flutter-hillclimb` (then ask for the VM Service URI), or both. If `adb` or the device turns out to be unavailable, say so and fall back to the goldens only with the user's agreement. No capture, no council: [capture.md](references/capture.md).

Beside the images sits the audit report, and it is where a judgement gets a number:

```sh
python3 scripts/design_audit.py --src lib --tokens design-tokens.json \
  --goldens test/goldens --out .audit/report.json --prev .audit/last.json
```

It scans the Dart for colours, spacings, radii, font sizes and fonts that left the theme, audits the token file itself, and counts the captured cells. The semantics assertions and the per-state widget tests are in the harness. Every finding carries `file:line` or a measured value; a check that could not run is reported as skipped with its reason, never as passed: [audit.md](references/audit.md).

## The fourteen standards

Understanding, IA and navigation, layout rhythm, typography, colour, states, forms, accessibility, feedback, content and RTL, performance, consistency, edge cases, verification. Each one is a check with a pass condition, not a slogan, and a screen that misses one is not delivered: [standards.md](references/standards.md).

A skeleton that mirrors the real layout replaces a centred spinner, always. Six states exist before the happy path is finished: loading, empty, error, offline, partial, success.

## Anti-AI-slop

Banned without exception unless the user asked for it: cream with terracotta, black with neon green, purple gradients and a gradient on every CTA; a hero above three cards, every section a card with the same radius and shadow, ALL-CAPS eyebrow labels, dots between words, monospace for every small label, an arrow at the end of button text; Inter as the default font, images and emoji as icons, glassmorphism everywhere; any element that does not serve the task, and any screen that would still work with another app's name in place of this one.

Required instead: one written concept, one signature element from this domain, real content, and decisions justified by reason.

Three checks catch it, and every finding is labelled **confirmed from the code** (with `file:line`) or **likely from reading**: an automated scan of the code, a visual check on a screenshot at real size, and a review against the brief. The full list and the scan commands: [anti-slop.md](references/anti-slop.md).

## Copy, when there is copy

Only when the screen puts words in front of the user. Name things by what users understand rather than by system internals, let a call to action state its exact outcome, keep one term for one thing across the flow, and write empty and error states that say what happened and what to do next. A screen with no user-facing words skips this section, and it is never a reason to add copy the screen does not need. The content standard in [standards.md](references/standards.md) holds either way: no hardcoded strings, and real domain content instead of lorem.

## Motion, and the preview page

Any motion in the plan - a transition, a list entering, a dialog, a sheet, a splash, a press, a number changing - is drawn before it is built. Write the proposals as JSON, then:

```sh
mp check motion-spec.json                          # validates, prints the numbers
mp build motion-spec.json -o motion-preview.html   # one self-contained HTML file
```

Hand over the page, not the path: attach the HTML or send the URL. It is a single file with no CDN and no request of any kind, so it opens offline on a phone. Every proposal is a card holding a 412 x 915 frame with the real proposed shapes moving in it, the exact duration, curve, distance and stagger printed under the frame, the reduced-motion version one click away, and Replay plus 1x / 0.5x / 0.25x. **Do not write motion Dart before the user has watched the page and picked one.** Then use that card's numbers exactly, and gate every animation on `MediaQuery.maybeOf(context)?.disableAnimations`.

The frame is drawn with the project's own colours, type scale and radii. Schema, block kinds, the full command line and the honest limits of the page: [preview.md](references/preview.md). Requires Python 3.9+ and nothing else.

## Council verdicts, rounds and escalation

Every member gives pass, or fail with one reason only, and every verdict is written into `.agent/design/<screen>.md` and reported with the work. An edit gets all five members as well, and the Design Critic adds one question to it: did the edit break the concept, or drift the screen toward a template.

A visual fail needs a screenshot crop as its evidence, and the fix is followed by a scoped re-capture of the cells it touched, on the same route, before the same member re-reviews the item: no pass on a visual item without a post-fix capture. A fix that moved a global token widens the re-capture to every cell that uses it.

Two rounds per failing item, maximum. If the same item fails a second time it escalates to the user with the reason and the two options, and he decides. Two members who disagree go to the Design Lead; a disagreement that survives that also escalates. No delivery with an open fail, unless he personally says to ship it that way, and that yes is recorded with the work. Detail: [council.md](references/council.md).

## After the council: the optional hillclimb

When the council has passed, offer `flutter-hillclimb` as an optional last stage: it captures the real running screen through `adb` and a separate session makes blind before and after comparisons. Ask first, because it needs the app running on a device with `adb` on PATH, and ask for the number of rounds, default 3. Its criteria come from the council's weakest item, never a generic list. A revert it prints is a proposal, never an execution: a change the council approved is not reverted without the Design Lead or the user saying so. Skip it, and say why, when the screen is small, the edit was trivial, or there is no device. Detail: [hillclimb.md](references/hillclimb.md).

## Files in this skill

| Path | What it is |
|---|---|
| `references/team.md` | The six roles, what each writes, and the handoff rules |
| `references/standards.md` | The fourteen standards, each with its pass condition |
| `references/anti-slop.md` | The banned list, the required positives, the three checks and the labels |
| `references/gates.md` | Gates 0 to 4: the questions, the defaults, the commands, the edit path |
| `references/build.md` | File layout, one widget per file, 150 lines, tokens, strings, tests |
| `references/performance.md` | Jank, dropped frames, memory leaks, and how each is reported |
| `references/council.md` | The five members, what each fails on, the signature, the rounds and the escalation |
| `references/hillclimb.md` | The optional hillclimb after the council: the ask, the criteria, the rounds, the revert rule |
| `references/capture.md` | The mandatory capture before the council: the one question, the matrix, goldens with the font pinned, the device route |
| `references/audit.md` | The audit layer: the source scan, the token audit, the semantics assertions, the state tests, the report |
| `scripts/design_audit.py` | The scan, the token audit and the JSON report with a baseline diff |
| `assets/fixtures/` | The three calibration screens: `slop`, `clean`, `borderline` |
| `references/preview.md` | The motion preview: schema, blocks, commands, limits |
| `scripts/motion_preview.py` | Builds the page from the JSON. Python 3.9+, standard library only |
| `assets/preview-template.html` | The page itself: layout, controls, the curve and spring solvers |
| `assets/example-spec.json` | A worked example: one order-detail screen, three proposals |
| `assets/example-preview.html` | The page that example builds, committed |
| `mp` | Short wrapper: `mp check spec.json`, `mp build spec.json -o preview.html` |
| `test/` | The suite: the solvers against Flutter's maths, self-containment, the numbers, the schema errors |

## Gotchas

* A motion described in words is a motion the user has to imagine, and they will imagine something else. Generate the page: one JSON file, two commands, and it is the difference between a proposal and a guess.

* Do not hand-write or hand-edit the preview HTML. The script writes it, which is what keeps the numbers on the page and the numbers in the code identical.

* Do not show the page before it is drawn with the project's tokens. A frame in the script's own colours makes the real preview look like a change of direction.

* A council that votes without the captured matrix is voting on a description. Run the capture stage first, and name any cell that is missing.

* A golden that fails on CI and passes locally is almost always the font: pin it in `flutter_test_config.dart` before the first test runs.

* A hardcoded colour, space or font size in `presentation/` is a council fail, not a style preference. The token goes into `core/theming` first, then the widget uses it.

* A widget file over 150 lines, or two widgets in one file, is the Flutter Auditor's fail. Split by responsibility, not by chopping the build method.

* Avoid deeply nested `Column`/`Row`/`Container` trees in one `build`; extract sub-widgets. Never sacrifice scrollability, contrast or touch-target size for visual flair, and verify constraints so large system fonts do not trigger `RenderFlex` overflow.
