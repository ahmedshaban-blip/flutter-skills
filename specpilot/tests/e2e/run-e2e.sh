#!/usr/bin/env sh
# End-to-end check: bootstrap a project from this skill, drive the scripts the commands
# call, and run the sample feature that the live scenarios produced.
#
#   ./tests/e2e/run-e2e.sh
#
# Exits non-zero on the first failure, with the failing check named.
set -eu

HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
ROOT=$(CDPATH= cd -- "$HERE/../.." && pwd)
PY=${SP_PYTHON:-python3}
FIXTURE="$HERE/scenario-csvmd"
WORK=$(mktemp -d "${TMPDIR:-/tmp}/specpilot-e2e.XXXXXX")
trap 'rm -rf "$WORK"' EXIT INT TERM

pass=0
fail=0
ok() { pass=$((pass + 1)); printf '  ok   %s\n' "$1"; }
no() { fail=$((fail + 1)); printf '  FAIL %s\n' "$1"; }
check() { if [ "$1" = 0 ]; then ok "$2"; else no "$2"; fi; }

say() { printf '%s\n' "$1"; }

say "bootstrap"
PROJECT="$WORK/project"
mkdir -p "$PROJECT"
"$PY" "$ROOT/scripts/sp_init.py" --project "$PROJECT" --json > "$WORK/init.json"
check $? "sp_init.py creates .specify/"
"$PY" "$ROOT/scripts/sp_init.py" --project "$PROJECT" --check > /dev/null
check $? "sp_init.py --check reports ready"
[ -f "$PROJECT/.specify/memory/constitution.md" ]
check $? "constitution seeded from the template"
[ ! -d "$PROJECT/specs" ]
check $? "bootstrap left specs/ alone"

say "specify"
cd "$PROJECT"
SPEC_JSON=$("$PY" .specify/scripts/python/resolve_template.py spec-template --json)
printf '%s' "$SPEC_JSON" | grep -q 'User Scenarios & Testing'
check $? "spec template resolves"
mkdir -p specs/001-csv-to-markdown
cp "$FIXTURE/specs/001-csv-to-markdown/spec.md" specs/001-csv-to-markdown/spec.md
printf '{\n  "feature_directory": "specs/001-csv-to-markdown"\n}\n' > .specify/feature.json
PATHS=$("$PY" .specify/scripts/python/check_prerequisites.py --json --paths-only)
printf '%s' "$PATHS" | grep -q 'FEATURE_SPEC'
check $? "feature paths resolve from .specify/feature.json"

say "plan and tasks"
"$PY" .specify/scripts/python/setup_plan.py --json > "$WORK/plan.json"
[ -f specs/001-csv-to-markdown/plan.md ]
check $? "setup_plan.py writes plan.md from the template"
cp "$FIXTURE/specs/001-csv-to-markdown/plan.md" specs/001-csv-to-markdown/plan.md
"$PY" .specify/scripts/python/setup_tasks.py --json > "$WORK/tasks.json"
grep -q TASKS_TEMPLATE_CONTENT "$WORK/tasks.json"
check $? "setup_tasks.py resolves the tasks template"
cp "$FIXTURE/specs/001-csv-to-markdown/tasks.md" specs/001-csv-to-markdown/tasks.md
"$PY" .specify/scripts/python/check_prerequisites.py --json --require-spec --require-tasks --include-tasks > "$WORK/prereq.json"
grep -q 'tasks.md' "$WORK/prereq.json"
check $? "prerequisites accept spec + plan + tasks"

say "implement (the sample feature, run for real)"
cp -R "$FIXTURE/src" "$FIXTURE/tests" .
rm -rf src/csvmd/__pycache__ tests/__pycache__
PYTHONPATH=src "$PY" -m unittest discover -s tests -t . > "$WORK/tests.log" 2>&1
check $? "sample suite passes ($(grep -oE 'Ran [0-9]+ tests' "$WORK/tests.log" | head -1))"
printf 'name,age\nada,36\n' | PYTHONPATH=src "$PY" -m csvmd - --align > "$WORK/align.out"
grep -q '| --- | ---: |' "$WORK/align.out"
check $? "--align right-aligns the numeric column"
set +e
PYTHONPATH=src "$PY" -m csvmd /nonexistent.csv > /dev/null 2> "$WORK/missing.err"
missing_code=$?
PYTHONPATH=src "$PY" -m csvmd "$FIXTURE/latin1.csv" > /dev/null 2> "$WORK/latin1.err"
latin1_code=$?
set -e
[ "$missing_code" = 1 ] && grep -q 'no such file' "$WORK/missing.err"
check $? "missing file exits 1 with a message"
[ "$latin1_code" = 1 ] && ! grep -q Traceback "$WORK/latin1.err" && grep -q 'cannot decode' "$WORK/latin1.err"
check $? "undecodable file exits 1 with no traceback (the fixed bug)"

say "converge"
cp -R "$FIXTURE/.specify/assessments" .specify/ 2>/dev/null || true
cp -R "$FIXTURE/.specify/bugs" .specify/ 2>/dev/null || true
[ -f .specify/assessments/batch-mode/decision.md ] && grep -q 'Verdict' .specify/assessments/batch-mode/decision.md
check $? "assess artifacts present with a verdict"
[ -f .specify/bugs/latin1-traceback/test.md ] && grep -q 'verified' .specify/bugs/latin1-traceback/test.md
check $? "bug artifacts present with a result"

say "git extension"
git init -q . && git add -A && git -c user.email=e2e@example.com -c user.name=e2e commit -qm "e2e"
"$PY" .specify/extensions/git/scripts/python/create_new_feature_branch.py --json --short-name "e2e-check" "e2e branch" > "$WORK/branch.json"
BRANCH=$(git rev-parse --abbrev-ref HEAD)
grep -q "$BRANCH" "$WORK/branch.json"
check $? "git.feature creates and switches to $BRANCH"

say ""
say "passed: $pass, failed: $fail"
[ "$fail" = 0 ]
