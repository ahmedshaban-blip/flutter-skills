#!/usr/bin/env sh
# End-to-end check for SpecPilot v2: install the nine skills into a throwaway HOME,
# bootstrap a project from the installed bundle, and run the `/speckit-specify` stage
# the way its own SKILL.md says to.
#
#   ./tests/e2e/run-e2e.sh
#
# Exits non-zero on the first failure, naming the check.
set -eu

HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
ROOT=$(CDPATH= cd -- "$HERE/../.." && pwd)
PY=${SP_PYTHON:-python3}
WORK=$(mktemp -d "${TMPDIR:-/tmp}/specpilot-v2-e2e.XXXXXX")
trap 'rm -rf "$WORK"' EXIT INT TERM

pass=0
fail=0
ok() { pass=$((pass + 1)); printf '  ok   %s\n' "$1"; }
no() { fail=$((fail + 1)); printf '  FAIL %s\n' "$1"; }
check() { if [ "$1" = 0 ]; then ok "$2"; else no "$2"; fi; }
say() { printf '%s\n' "$1"; }

export HOME="$WORK/home"
mkdir -p "$HOME/.claude" "$WORK/project"

say "install"
sh "$ROOT/sp2-install.sh" --claude --project "$WORK/project" > "$WORK/install.log" 2>&1
check $? "sp2-install.sh installs and bootstraps"
SK="$HOME/.claude/skills"
CORE="$SK/specpilot-core"
count=$(ls -d "$SK"/speckit-*/ 2>/dev/null | wc -l | tr -d ' ')
[ "$count" = 9 ]
check $? "nine speckit-* skills installed (found $count)"
[ -f "$CORE/scripts/sp_init.py" ]
check $? "shared bundle installed beside them"
[ ! -f "$CORE/SKILL.md" ]
check $? "the bundle is not registered as a skill"

say "every skill resolves its bundle"
missing=0
for skill in "$SK"/speckit-*/SKILL.md; do
  grep -q '\.\./specpilot-core/' "$skill" || missing=1
done
[ "$missing" = 0 ]
check $? "each SKILL.md names ../specpilot-core/"

say "bootstrap from the installed bundle"
"$PY" "$CORE/scripts/sp_init.py" --project "$WORK/project" --check > /dev/null
check $? "--check reports ready"
[ -f "$WORK/project/.specify/memory/constitution.md" ]
check $? "constitution seeded"

say "speckit-specify, run from where it was installed"
cd "$WORK/project"
TEMPLATE=$("$PY" "$CORE/scripts/python/resolve_template.py" spec-template --json)
printf '%s' "$TEMPLATE" | grep -q 'User Scenarios & Testing'
check $? "the stage script resolves the spec template"
mkdir -p specs/001-tag-filtering/checklists
cat > specs/001-tag-filtering/spec.md <<'SPEC'
# Feature Specification: Tag filtering

**Input**: User description: "Filter bookmarks by tag"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Filter by one tag (Priority: P1)

**Acceptance Scenarios**:

1. **Given** two bookmarks tagged flutter, **When** the list runs with --tag flutter, **Then** both print.

## Requirements *(mandatory)*

- **FR-001**: The list command MUST filter by one or more tags.

## Success Criteria *(mandatory)*

- **SC-001**: A person finds every bookmark for a tag in one command.
SPEC
printf '{\n  "feature_directory": "specs/001-tag-filtering"\n}\n' > .specify/feature.json
"$PY" "$CORE/scripts/python/check_prerequisites.py" --json --paths-only > "$WORK/paths.json"
grep -q 'FEATURE_SPEC' "$WORK/paths.json"
check $? "feature.json resolves the stage paths"

say "the next stage refuses until its input exists"
set +e
"$PY" "$CORE/scripts/python/check_prerequisites.py" --json --require-tasks --include-tasks > "$WORK/out.json" 2> "$WORK/err.txt"
code=$?
set -e
[ "$code" != 0 ] && grep -q '/speckit-plan' "$WORK/err.txt"
check $? "converge/implement refuse with a named next stage"

say "speckit-constitution and speckit-plan scripts"
"$PY" "$CORE/scripts/python/resolve_template.py" constitution-template --json > "$WORK/const.json"
grep -q 'Core Principles' "$WORK/const.json"
check $? "constitution template resolves"
"$PY" "$CORE/scripts/python/setup_plan.py" --json > "$WORK/plan.json"
[ -f specs/001-tag-filtering/plan.md ]
check $? "setup_plan writes plan.md from the template"

say "generator and drift"
cd "$ROOT"
"$PY" tools/build_skills.py --check > /dev/null
check $? "the nine SKILL.md files match their source commands"

say ""
say "passed: $pass, failed: $fail"
[ "$fail" = 0 ]
