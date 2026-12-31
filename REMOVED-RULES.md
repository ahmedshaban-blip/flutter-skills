# Removed skill rules

Skills carry no line cap, so a rule leaves a `SKILL.md` only because the rule was
wrong, never because the file was full. Growth is by promotion: the detail moves
into a reference and a pointer line stays behind.

This file is where a rule that leaves a `SKILL.md` is declared.
`tools/validate-lessons.mjs` compares every `SKILL.md` with its version on the
base branch and fails on a rule that disappeared without an entry here.

## What counts as a rule

A list item (`* `, `- `, `1. `) or a table row. Headings, prose and fenced code
are structure and are not compared.

A rule that is only reworded is still the same rule and needs no entry: the check
recognises it when at least 70% of its words survive in one line of the new file.
Below that, declare it.

## Format

| Skill | Rule that left | Where it went | Why | Date |
| --- | --- | --- | --- | --- |
| `skill-name` | the old line, enough of it to identify | `references/file.md` when it moved, or `reworded: <old> -> <new>` | one short reason | YYYY-MM-DD |

## Declarations

| Skill | Rule that left | Where it went | Why | Date |
| --- | --- | --- | --- | --- |
| `flutter-hillclimb` | The screen and the route that opens it. Exclusions. The complaint in the user's own words. Languages and target sizes. Which states matter (empty, loading, error, long text, RTL if the app ships Arabic, plus any BottomSheets, Dialogs, or expandable widgets inside the screen). | moved into the verbatim gate template, `SKILL.md` → `### Send the gate exactly as written`, item 1-5 | presentation only: same option, same words, now one numbered line per option | 2026-12-31 |
| `flutter-hillclimb` | **Reviewer Mode**: let the user choose one of three modes: | moved into the verbatim gate template, `SKILL.md` → `### Send the gate exactly as written`, item 6 | presentation only: same option, same words, now one numbered line per option | 2026-12-31 |
| `flutter-hillclimb` | `manual` (default) — user pastes into a fresh external chat window (strongest independence). | moved into the verbatim gate template, `SKILL.md` → `### Send the gate exactly as written`, item 6.1 | presentation only: same option, same words, now one numbered line per option | 2026-12-31 |
| `flutter-hillclimb` | `api` — automated vision API call. The provider is inferred from whichever key is in the environment (`GEMINI_API_KEY`, `OPENAI_API_KEY`, `OPENROUTER_API_KEY`); `--api gemini/openai/openrouter` names one explicitly. With no key and no `--api`, the run stops with an actionable message instead of waiting for a manual paste. | moved into the verbatim gate template, `SKILL.md` → `### Send the gate exactly as written`, item 6.2 | presentation only: same option, same words, now one numbered line per option | 2026-12-31 |
| `flutter-hillclimb` | `subagent` — orchestrator spawns a **fresh, isolated read-only subagent per pass** (no code, no diff, no git, no round number, images + prompt file only) and lets the user choose a distinct `--subagent-model` (e.g. `pro` vs `flash` to separate judge and builder tiers). | moved into the verbatim gate template, `SKILL.md` → `### Send the gate exactly as written`, item 6.3 | presentation only: same option, same words, now one numbered line per option | 2026-12-31 |
| `flutter-hillclimb` | **Reload Method** (how code edits are recompiled & reloaded between rounds — let the user choose): | moved into the verbatim gate template, `SKILL.md` → `### Send the gate exactly as written`, item 7 | presentation only: same option, same words, now one numbered line per option | 2026-12-31 |
| `flutter-hillclimb` | `flutter-run` (recommended on Windows, 100% automatic) — user stops external IDE Run & Debug; orchestrator runs `flutter run -d <device>` as a background daemon and sends `r` (Hot Reload) / `R` (Hot Restart) to its stdin after every edit (full host recompile in <1s, zero manual clicks). | moved into the verbatim gate template, `SKILL.md` → `### Send the gate exactly as written`, item 7.1 | presentation only: same option, same words, now one numbered line per option | 2026-12-31 |
| `flutter-hillclimb` | `dds` (works with VS Code / Antigravity Run & Debug) — user pastes the session's VM Service URI from Debug Console (`--vm-service-uri <URI>`); `hc reload` calls Flutter Tooling's `s0.reloadSources` / `hotReload` on DDS to trigger real host-side recompilation without stopping Run & Debug. **Self-healing (0 tokens):** whenever `hc reload` fails, it automatically runs `dart analyze --no-fatal-infos` only on `git diff` modified `.dart` files and prints `ANALYZER_PROBLEMS` — fix those exact errors and retry `hc reload` once automatically before asking the user for a new URI or manual reload. | moved into the verbatim gate template, `SKILL.md` → `### Send the gate exactly as written`, item 7.2 | presentation only: same option, same words, now one numbered line per option | 2026-12-31 |
| `flutter-hillclimb` | `manual` (default) — user presses Hot Reload (`r` / ⚡) in their IDE/terminal after each edit. | moved into the verbatim gate template, `SKILL.md` → `### Send the gate exactly as written`, item 7.3 | presentation only: same option, same words, now one numbered line per option | 2026-12-31 |
| `flutter-hillclimb` | **Return-to-Screen Mode** (optional, 0 tokens between rounds): let the user choose how to return to the exact screen/tab after reload/restart: | moved into the verbatim gate template, `SKILL.md` → `### Send the gate exactly as written`, item 8 | presentation only: same option, same words, now one numbered line per option | 2026-12-31 |
| `flutter-hillclimb` | `manual` (default) — user returns to the screen manually. | moved into the verbatim gate template, `SKILL.md` → `### Send the gate exactly as written`, item 8.1 | presentation only: same option, same words, now one numbered line per option | 2026-12-31 |
| `flutter-hillclimb` | `hook` — invokes generic Dart VM Service extensions `ext.hillclimb.navigate` (after Hot Restart) / `ext.hillclimb.resetView` (after Hot Reload) in <50ms at 0 tokens. | moved into the verbatim gate template, `SKILL.md` → `### Send the gate exactly as written`, item 8.2 | presentation only: same option, same words, now one numbered line per option | 2026-12-31 |
| `flutter-hillclimb` | `nav-steps` — zero-code deterministic `adb` tap/back/scroll macro stored in `config.json` via `hc nav add` (works on **any** Flutter app without editing Dart code). | moved into the verbatim gate template, `SKILL.md` → `### Send the gate exactly as written`, item 8.3 | presentation only: same option, same words, now one numbered line per option | 2026-12-31 |
| `flutter-hillclimb` | `auto` — tries `hook` first if registered, falls back to `nav-steps` if configured, otherwise pauses for the user. | moved into the verbatim gate template, `SKILL.md` → `### Send the gate exactly as written`, item 8.4 | presentation only: same option, same words, now one numbered line per option | 2026-12-31 |
| `flutter-hillclimb` | **Criteria**: propose 3–5 for this screen, each with a one-line meaning of success. Get agreement. Frozen for the whole climb. | moved into the verbatim gate template, `SKILL.md` → `### Send the gate exactly as written`, item 9 | presentation only: same option, same words, now one numbered line per option | 2026-12-31 |
| `flutter-hillclimb` | **Budget**: 4 rounds by default. | moved into the verbatim gate template, `SKILL.md` → `### Send the gate exactly as written`, item 10 | presentation only: same option, same words, now one numbered line per option | 2026-12-31 |
