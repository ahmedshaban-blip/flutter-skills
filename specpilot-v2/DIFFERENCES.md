# Differences from specpilot v1

This folder changes how the pipeline is delivered, not what it does. The behavioural
deviations from github/spec-kit are the ones in
[`../specpilot/DIFFERENCES.md`](../specpilot/DIFFERENCES.md) and apply here unchanged. What
follows is the packaging delta.

## 1. Nine skills instead of one router

`specpilot` is one skill whose `SKILL.md` maps a request to `commands/<name>.md`. Here each
of the nine pipeline stages is its own skill folder, so it appears in the `/` list as
`speckit-specify`, `speckit-plan` and so on, and an agent can be told to run one stage
without loading the other eight.

Consequence: there is no routing table. The user names the stage or describes it, and the
skill's `description` is what the agent matches against. The pipeline order, the artifact
map and the verdict values still live in
[`../specpilot/references/`](../specpilot/references/), and each skill states what it writes
and which stage usually follows.

## 2. The command body is inside the skill

In v1 a command lives at `commands/<name>.md` and the skill reads it. Here the body is
copied into `SKILL.md` under `## The command`, because a skill that has to read a sibling
file to know what to do is not standalone.

That copy is generated, never typed: `tools/build_skills.py` reads
`../specpilot/commands/<name>.md` and wraps it. The bodies stay byte-identical to v1's, so
the two folders cannot drift apart in behaviour; only the wrapper differs.

## 3. A shared preamble, repeated per skill

Each `SKILL.md` opens with the same five rules that v1 states once in its `SKILL.md`: the
shared bundle path, the `.specify/` bootstrap, how to invoke the stage's script, what
`$ARGUMENTS` means, and that hooks apply only when `.specify/extensions.yml` exists.

Repeating it is the cost of nine standalone skills. It is generated, so the five rules exist
in one place in `tools/build_skills.py`.

## 4. Shared assets live once, in `specpilot-core/`

Scripts, page templates and extension files are not copied into the nine skill folders.
They sit in `specpilot-core/`, which the installer puts next to the skills, and every
`SKILL.md` names `../specpilot-core/` as their location.

Consequence: `specpilot-core` has no `SKILL.md` on purpose, so it does not show up as a
skill in the `/` list. A skills installer that only copies folders containing a `SKILL.md`
will skip it, which is why `sp2-install.sh` installs both.

## 5. Scope: the nine pipeline stages only

`bug.*`, `assess.*` and `git.*` are not here. They are in the `specpilot` skill, which stays
installed alongside these. Running `converge` needs nothing from them; running the bug or
idea paths needs `specpilot`.

## 6. Regeneration instead of a hand-maintained copy

`tools/build_skills.py --check` fails when a `SKILL.md` no longer matches its source
command, and CI runs it. Editing one of the nine files by hand is therefore a change that
gets reverted on the next build; the edit belongs in `../specpilot/commands/` or in the
generator.
