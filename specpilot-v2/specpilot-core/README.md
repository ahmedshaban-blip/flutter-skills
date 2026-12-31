# specpilot-core

The shared bundle for the nine `speckit-*` skills in this folder's parent. Scripts, page
templates and extension files live here once, so the nine skills do not each carry a copy.

- `scripts/python/`, `scripts/bash/`, `scripts/powershell/` — the pipeline scripts, called
  by the stages. `scripts/sp_init.py` bootstraps `.specify/` in a project.
- `templates/` — the spec, plan, tasks, checklist and constitution templates.
- `extensions/{git,bug,assess}/` — extension commands' scripts and config, installed into
  `.specify/extensions/` by `sp_init.py`.

This folder has no `SKILL.md` on purpose: it is data, not a skill, and it should not appear
in the agent's `/` list. It must be installed next to the nine `speckit-*` folders, because
each `SKILL.md` resolves it as `../specpilot-core/`.

Do not edit these files by hand. They are copies; see `../UPSTREAM.md`.
