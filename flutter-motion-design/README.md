# flutter-motion-design

An agent skill for designing Flutter screens that look designed by a person and move with intent. Works with any coding agent that reads `SKILL.md`, in any Flutter project.

What it makes an agent do:

1. Read the project first and find the real colour, type, spacing, radius and elevation tokens.
2. Ask at most five questions, once, when a token is missing, instead of inventing one.
3. Ask for the animation pace: calm, medium or bold.
4. Write a short inventory of the screen's elements and events, and resolve it against a fixed motion catalogue with `scripts/pick.py`.
5. Build with real Flutter APIs, one controller per sequence, and the cost tier each motion is allowed.
6. Gate every animation on reduced motion, then profile before claiming it is smooth.

The catalogue holds one row per motion surface in current Flutter: what moves, its duration in each mode, its curve or spring, its package, its cost tier, what reduced motion does instead, and its hard exclusion. The agent never reads the catalogue; the selector returns only the rows that match the screen.

## What's inside

```
flutter-motion-design/
├── SKILL.md                    the entry point: when to use, workflow, hard rules, imports
├── README.md                   this file
├── references/
│   ├── catalogue.md            data: the motion rows, the vocabulary, the coverage manifest
│   ├── packages.md             data: package versions, platforms, verdicts
│   ├── policy.md               modes and their numbers, principles, reduced motion, tokens, anti-slop
│   ├── performance.md          cost tiers, controller discipline, profiling, what needs a device
│   └── accessibility.md        announcements, focus, flashing, contrast, RTL
├── examples/<id>.dart          code for a catalogue row, loaded only when implementing it
├── scripts/pick.py             the selector: inventory in, five-line plan out
└── tests/                      catalogue integrity, fixtures, plan stability
```

## Install

Clone or copy this folder into your skills directory, then point your agent at `SKILL.md`. The folder name matters for the commands below: `flutter-motion-design`.

### OpenCode

```bash
mkdir -p ~/.config/opencode/skills
cp -r flutter-motion-design ~/.config/opencode/skills/
```

Per project, if your build reads project-scoped skills:

```bash
mkdir -p .opencode/skills
cp -r flutter-motion-design .opencode/skills/
```

### Codex

```bash
mkdir -p ~/.codex/skills
cp -r flutter-motion-design ~/.codex/skills/
```

Then add to `~/.codex/AGENTS.md`, or the project's `AGENTS.md`:

```markdown
## Skills
- `~/.codex/skills/flutter-motion-design/SKILL.md`, designing Flutter screens with motion.
  Read it before designing or restyling any Flutter screen, and follow its references.
```

Optional slash command, saved as `~/.codex/prompts/motion-design.md`:

```markdown
Read ~/.codex/skills/flutter-motion-design/SKILL.md and follow it for: $ARGUMENTS
```

### Antigravity

Antigravity reads project skills from `.agent/skills/`, which is where the rest of this repo's skills go:

```bash
mkdir -p .agent/skills
cp -r flutter-motion-design .agent/skills/
```

If your build reads rules instead, put the same pointer in `.agent/rules/flutter-motion-design.md`:

```markdown
# Flutter motion design
Before designing, restyling or animating any Flutter screen, read
`.agent/skills/flutter-motion-design/SKILL.md` and follow it.
```

### Any other agent

Drop the folder anywhere in the project and reference `SKILL.md` from `AGENTS.md`, `CLAUDE.md`, or the agent's instruction file. Everything the skill needs is inside the folder. The selector needs Python 3.9 or newer and nothing else.

## Example invocations

**A settings screen, calm**

> Use `flutter-motion-design` on the Settings screen. Calm pace. Read the theme first and ask me before inventing any colour or size.

The agent reads the theme, asks at most five questions, writes an inventory of grouped rows and toggles, runs the selector, and implements only what comes back: field focus, toggle, save confirmation. No entrance choreography.

**A task list, medium**

> Use `flutter-motion-design` on the tasks list. Medium pace. Staggered entrance for the first screenful, insert and remove, a sheet for editing, and no jank on a 200 item list.

The agent's inventory lists `list: mount, insert, remove`, `bottom_sheet: open, drag`, `checkbox: toggle_on`, `error_state: error, retry`. The plan returns one controller for the stagger, `AnimatedList` for insert and remove, and the sheet's own transition. The 200 item list gets no per-item animation.

**Onboarding, bold**

> Use `flutter-motion-design` on onboarding. Bold pace. Three steps, one hero from the mic button, Arabic and English with real RTL.

The plan marks the shared element as the single hero and drops every other hero row. The wordmark animation is refused for Arabic script, and the example says why.

**Arabic prompt**

> استخدم skill `flutter-motion-design` على شاشة الإعدادات، ووضع الحركة كالم. اقرأ الثيم الأول واسألني قبل ما تخترع أي لون أو مقاس.

## Changing the default mode

The mode is a `ThemeExtension` (`MotionSpec` in `examples/motion-spec.dart`):

```dart
MaterialApp(
  theme: ThemeData(extensions: const [MotionSpec.medium]),
)
```

To let the user switch in-app, store a setting and rebuild the theme with `MotionSpec.calm`, `MotionSpec.medium` or `MotionSpec.bold`.

## Tests

```bash
cd flutter-motion-design && python3 -m unittest discover -s tests -v
```

Catalogue integrity, inventory fixtures, plan stability, and a check that no file outside `policy.md` and the catalogue restates a timing number.

## Notes

- The skill is written for Flutter. The design and motion reasoning carries to other stacks; the API names are Flutter's.
- Every technique in the catalogue is a real, current Flutter API, checked against the API docs for Flutter 3.50.
- If an agent ignores the skill, it is almost always a path problem: confirm the instruction file points at the actual `SKILL.md`.
