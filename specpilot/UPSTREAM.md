# Upstream

SpecPilot is a packaging of [github/spec-kit](https://github.com/github/spec-kit) for agent-skill use.
The command logic, page templates and scripts are upstream's, not rewritten here.

- Upstream repository: https://github.com/github/spec-kit
- Commit copied: `571736d35db0f0611f2faf90bc0703f2eb632670`
- Version at that commit: `1.5.2.dev0`
- License: MIT, kept at [LICENSE](LICENSE) (copyright GitHub, Inc.)
- Commands ported (22): `/speckit-constitution`, `/speckit-specify`, `/speckit-clarify`, `/speckit-plan`, `/speckit-tasks`, `/speckit-analyze`, `/speckit-implement`, `/speckit-converge`, `/speckit-checklist`, `/speckit-git-initialize`, `/speckit-git-feature`, `/speckit-git-validate`, `/speckit-git-remote`, `/speckit-git-commit`, `/speckit-bug-assess`, `/speckit-bug-fix`, `/speckit-bug-test`, `/speckit-assess-intake`, `/speckit-assess-research`, `/speckit-assess-define`, `/speckit-assess-shape`, `/speckit-assess-decide`

What came across verbatim:

| Upstream path | Here |
| --- | --- |
| `templates/commands/*.md` | `commands/*.md` (placeholders resolved, frontmatter kept) |
| `templates/*-template.md`, `templates/vscode-settings.json` | `templates/` |
| `scripts/python/*.py`, `scripts/bash/*.sh`, `scripts/powershell/*.ps1` | `scripts/` |
| `extensions/{git,bug,assess}/` | `extensions/` |

Refresh it with `python3 tools/sync-upstream.py <path-to-spec-kit-checkout>`.
