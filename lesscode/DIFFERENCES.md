# DIFFERENCES

Every place `lesscode` differs from the skill it was ported from, and why. The
instruction body is the product: the rules, the ladder, the thresholds, the
`shortcut:` format and the "never cut" list are the original text, word for
word. Only the wrapper is new.

Source: [github.com/dietrichgebert/ponytail](https://github.com/dietrichgebert/ponytail),
`skills/ponytail/SKILL.md`. MIT, copyright DietrichGebert; the licence text
travels with this folder as [LICENSE](LICENSE) and the source is named here and
in `SKILL.md`'s frontmatter.

## What changed, and only this

| # | Change | Why it is not a rule change |
|---|--------|-----------------------------|
| 1 | Name `ponytail` becomes `lesscode`, in the folder, the frontmatter `name`, and the trigger word ("lesscode" instead of "ponytail"). | The name is the wrapper. The behaviour it switches on is identical. |
| 2 | `description` rewritten; the trigger conditions are kept: any coding task (writing, fixing, refactoring, reviewing, choosing dependencies), plus the phrases "lesscode", "be lazy", "simplest solution", "yagni", and complaints about over-engineering or bloat. The levels line (`lite, full (default), ultra`) is unchanged. | Triggers are what make the skill activate; the conditions are the same set, with the new name in place of the old one. |
| 3 | Level switching is written `lesscode lite\|full\|ultra` instead of `/ponytail lite\|full\|ultra`. | The original spelling is a slash command that ships with the ponytail plugin. This repository ships skills, not plugin commands, so the same switch is written as the skill's own name. The three levels and their behaviour are identical. |
| 4 | The closing switch phrase is `"stop lesscode"` instead of `"stop ponytail"`. `"normal mode"` is unchanged. | Same instruction, new name. |
| 5 | One line added under the title: the repository's lessons protocol (`Before work, read [lessons.md](lessons.md)...`). `lessons.md` added. | This repository requires it in every skill folder, and `tools/validate-lessons.mjs` fails without it. It adds a step before the work; it removes no rule. |
| 6 | One pointer line at the end to `references/examples/` and to `SCENARIOS.md`. The eleven worked examples are copied verbatim. | Navigation to the evidence that the ladder works. The examples are the original text, unedited, including the benchmark arms they came from. `SCENARIOS.md` is new: three runs of this skill against a real project, added as proof of parity, not as a rule. |

Nothing else in the body was touched: the same ladder in the same order, the
same nine bullets, the same `shortcut: <the limit>, <when to upgrade>` comment
format (so any tool that greps for `shortcut:` still finds every deferral), the
same "Never cut" list, the same three-level table.

## What was not ported, and why

The source repository is more than one skill. These parts are outside the
behaviour this skill carries:

- **Six sibling skills**: `ponytail-audit`, `ponytail-review`, `ponytail-debt`,
  `ponytail-gain`, `ponytail-help`, `ponytail-task-to-pr`. Each has its own
  trigger and its own job (a repo audit, a change review, a `shortcut:` ledger,
  a benchmark display, a help card, a task-to-PR loop). They are separate skills
  in the source, not behaviour of the core one, and folding them in would change
  when this skill activates. Port them as separate skills if they are wanted.
- **The host layer**: hooks, statusline scripts, mode trackers, plugin manifests
  for Claude, Codex, Cursor, Copilot, Windsurf, Gemini, OpenCode, Qwen, Kimi,
  Grok, Devin, Kiro and OpenClaw, and the slash commands in `commands/`. Those
  install the source skill into specific hosts; this repository installs a
  folder with a `SKILL.md`, and the same hooks would be dead weight here.
- **The benchmark harness and the translated READMEs**: `benchmarks/`,
  `scripts/`, `i18n/`. They prove and publish the savings; they are not the
  behaviour. The examples they produced are kept under `references/examples/`.

## Verification

`tests/test_skill.py` asserts the parity rather than describing it: every rule
sentence of the source body is checked to be present in `SKILL.md` character for
character, the trigger phrases are checked in the description, the level table
is checked line by line, and the `shortcut:` format is checked exactly. If a
rule is ever edited, that test fails.
