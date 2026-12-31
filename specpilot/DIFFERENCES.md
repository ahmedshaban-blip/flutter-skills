# Differences from github/spec-kit

SpecPilot is the same command logic in a different container. Everything below is a
deviation from upstream at commit `571736d` (`specify-cli` 1.5.2.dev0), and nothing else
in the command text, templates or scripts was changed.

## 1. Packaging replaces the CLI

Upstream ships `specify`, a Python CLI with dependencies (typer, rich, pyyaml, json5,
pydantic, lark, mcp). SpecPilot has no CLI. The one thing an agent needs from `specify
init`, materializing `.specify/` in a project, is `scripts/sp_init.py`: it copies the
bundled scripts, templates and extension files to the same paths and seeds
`.specify/memory/constitution.md`, `.specify/init-options.json` and
`.specify/integration.json` the way `specify init` does. It is idempotent and refreshes
the bundle without touching `specs/`, `feature.json`, or an existing constitution.

Not ported, because each is a subcommand of that CLI rather than part of a command:

- `specify init` / `specify upgrade` / `specify check` as such (use `sp_init.py`, re-run it to upgrade)
- integration switching (`--integration`), the per-agent command/skill writers, `ai-skills` layout selection
- extension, preset, bundle and workflow installs from a catalog, and `specify extension add`
- the MCP server, catalogs, authentication, air-gapped sources
- `specify self` diagnostics and the `_installed_list.json` manifest

Consequence: upgrading SpecPilot is `git pull` plus `sp_init.py` again, and a command the
project already used keeps working because the paths did not move.

## 2. Command delivery: skill dispatch instead of generated per-agent files

Upstream renders one command file (or one `SKILL.md` per command) for the chosen agent at
init time, with `{SCRIPT}` already resolved to that platform's script variant. SpecPilot
keeps the 22 command bodies in `commands/`, and `SKILL.md` maps a request to the right
file. The bodies keep spec-kit's frontmatter, including the `sh`/`ps`/`py` script lines,
so provenance stays visible.

Two resolutions happen ahead of time, exactly as upstream's generator does them:

- `{SCRIPT}` is replaced by the `py` variant, invoked as `python3 .specify/scripts/python/<script>.py <args>`.
  On Windows run it as `python ...`, or use the PowerShell twin named in the frontmatter
  with `-Json`/`-RequireSpec` style flags.
- `__SPECKIT_COMMAND_<NAME>__` becomes `/speckit-<name>`, and `{ARGS}` becomes `$ARGUMENTS`.
  Both match spec-kit's own skills-mode output.

## 3. One path fix: `/memory/constitution.md` becomes `.specify/memory/constitution.md`

Upstream's command bodies refer to the constitution as `/memory/constitution.md`, while
`constitution` itself writes `.specify/memory/constitution.md`. An agent reading that
literally looks at the filesystem root and finds nothing. SpecPilot rewrites the shorthand
in every body. This is the only prose edit; it changes a path, not a rule.

Bare `scripts/` and `templates/` references in bodies are rewritten to `.specify/scripts/`
and `.specify/templates/`, which is what upstream's `rewrite_project_relative_paths` does
for generated commands.

## 4. Hooks: read and obeyed, not executed by a runtime

Every command's hook sections are kept verbatim. What is missing is the HookExecutor:
upstream can fire hooks from the CLI at runtime, evaluate `condition` expressions, and emit
extension runtime events. Here the agent reads `.specify/extensions.yml` and follows the
command's own instructions: disabled hooks skipped, a non-empty `condition` left alone,
optional hooks printed, mandatory hooks actually run before the command continues.

With no `.specify/extensions.yml`, every command skips that section silently, which is
also upstream's behaviour in a fresh project: `specify init` does not create the file.
Branch creation therefore does not happen by default here either.

## 5. Extension scope: git, bug and assess are bundled

Bundled with their commands, scripts and configs: `git` (5 commands), `bug` (3),
`assess` (5).

Not bundled: `github` (`taskstoissues`, needs a token and API access), `agent-context`
(writes an agent context file), `template` (a scaffold for authoring extensions),
`selftest`, and everything in the community catalogs. A command body that mentions one of
them still says so; the file it would need is not here.

## 6. Python 3.9 instead of 3.11

The CLI requires 3.11+. The scripts it drives are stdlib-only, so SpecPilot's floor is
3.9. `common.py` keeps upstream's YAML handling: with PyYAML present it parses preset and
extension template layers normally, and without it, it uses the same subprocess-based
fallback upstream ships. Core commands do not need YAML at all.

## 7. Template layering without a preset installer

`resolve_template.py` is upstream's resolver, so `.specify/templates/overrides/`,
`.specify/presets/<id>/templates/` and `.specify/extensions/<id>/templates/` are all still
consulted in that order over the core template. What is gone is the installer that puts
presets there; a user drops files in by hand, and the resolver picks them up.

## 8. Smaller ones

- `templates/vscode-settings.json` is copied into `.specify/templates/` for completeness;
  upstream's `specify init` writes it to `.vscode/settings.json` when asked. SpecPilot does
  not write into `.vscode/`.
- Upstream's README, CHANGELOG, docs site, newsletters and media are not copied. The
  license and the provenance record are ([LICENSE](LICENSE), [UPSTREAM.md](UPSTREAM.md)).
- The spec-kit repo's own `.specify/memory/constitution.md` (its internal engineering
  constitution) is not copied. A project starts from the constitution template, as
  `specify init` does.
- Command files keep their `handoffs:` frontmatter. Nothing consumes it: a handoff is
  advice about the next command, and `SKILL.md`'s routing table says the same thing.
