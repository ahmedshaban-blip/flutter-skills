# Upstream

SpecPilot v2 is a packaging of [github/spec-kit](https://github.com/github/spec-kit) for
agent-skill use. The command logic, page templates and scripts are upstream's.

- Upstream repository: https://github.com/github/spec-kit
- Commit copied: `571736d35db0f0611f2faf90bc0703f2eb632670`
- Version at that commit: `1.5.2.dev0`
- License: MIT, kept at [LICENSE](LICENSE) (copyright GitHub, Inc.)

The command bodies are not copied here directly. They come through
[`../specpilot/commands/`](../specpilot/commands/), where the placeholders spec-kit's own
generator resolves (`{SCRIPT}`, `{ARGS}`, `__SPECKIT_COMMAND_*__`, project-relative paths)
are already resolved. `tools/build_skills.py` wraps those bodies into the nine `SKILL.md`
files, so the text in this folder is upstream's text plus a preamble.

The scripts, templates and extension files in `specpilot-core/` are byte-identical to the
ones in `../specpilot/`, which are byte-identical to upstream's. Refresh all three with
`python3 tools/sync-upstream.py <path-to-spec-kit-checkout>` from the `specpilot` folder,
then re-run `python3 tools/build_skills.py` here.
