#!/usr/bin/env sh
# Install the nine SpecPilot v2 skills and the shared bundle they read, then bootstrap
# the project so the stages have .specify/ to work in.
#
#   ./sp2-install.sh                   every agent found, and ./.specify
#   ./sp2-install.sh --project DIR     bootstrap DIR instead of the current directory
#   ./sp2-install.sh --claude          ~/.claude/skills
#   ./sp2-install.sh --opencode        ~/.config/opencode/skills
#   ./sp2-install.sh --antigravity     ~/.gemini/config/skills
#   ./sp2-install.sh --agents          ~/.agents/skills
#   ./sp2-install.sh --all             all four
#   ./sp2-install.sh --no-bootstrap    only install the skills
#   ./sp2-install.sh --no-skill        only bootstrap .specify
#   ./sp2-install.sh --check           report what is missing, write nothing
#
# Nothing needs root. Python 3.9+ is required for the scripts the stages call.
set -eu

DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
SKILLS="$DIR/.agents/skills"
CORE="$DIR/specpilot-core"
PY=${SP_PYTHON:-python3}

project="."
targets=""
do_skill=1
do_bootstrap=1
check_only=0

say() { printf '%s\n' "$*"; }

while [ $# -gt 0 ]; do
  case "$1" in
    --project) shift; [ $# -gt 0 ] || { say "error: --project needs a directory"; exit 2; }; project=$1 ;;
    --project=*) project=${1#*=} ;;
    --claude) targets="$targets $HOME/.claude/skills" ;;
    --opencode) targets="$targets $HOME/.config/opencode/skills" ;;
    --antigravity) targets="$targets $HOME/.gemini/config/skills" ;;
    --agents) targets="$targets $HOME/.agents/skills" ;;
    --all) targets="$targets $HOME/.claude/skills $HOME/.config/opencode/skills $HOME/.gemini/config/skills $HOME/.agents/skills" ;;
    --no-skill) do_skill=0 ;;
    --no-bootstrap) do_bootstrap=0 ;;
    --check) check_only=1 ;;
    -h|--help) sed -n '2,21p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    *) say "error: unknown option $1 (try --help)"; exit 2 ;;
  esac
  shift
done

if ! command -v "$PY" >/dev/null 2>&1; then
  say "error: $PY not found. Install Python 3.9+ or set SP_PYTHON."
  exit 1
fi
say "python: $("$PY" -V 2>&1)"

[ -d "$SKILLS" ] || { say "error: no skills at $SKILLS"; exit 1; }
[ -f "$CORE/scripts/sp_init.py" ] || { say "error: shared bundle incomplete: $CORE/scripts/sp_init.py missing"; exit 1; }

if [ "$do_bootstrap" = 1 ]; then
  if [ ! -d "$project" ]; then
    say "error: project directory does not exist: $project"
    exit 1
  fi
  if [ "$check_only" = 1 ]; then
    "$PY" "$CORE/scripts/sp_init.py" --project "$project" --check || true
  else
    "$PY" "$CORE/scripts/sp_init.py" --project "$project"
  fi
fi

if [ "$do_skill" = 1 ]; then
  if [ -z "$targets" ]; then
    for candidate in "$HOME/.claude/skills" "$HOME/.config/opencode/skills" \
                     "$HOME/.gemini/config/skills" "$HOME/.agents/skills"; do
      parent=$(dirname "$candidate")
      [ -d "$parent" ] && targets="$targets $candidate"
    done
  fi
  if [ -z "$targets" ]; then
    say "skill: no agent directory found. Name one: --claude, --opencode, --antigravity, --agents, --all"
  fi

  failed=0
  for target in $targets; do
    if [ "$check_only" = 1 ]; then
      for skill in "$SKILLS"/*/; do
        name=$(basename "$skill")
        if [ -f "$target/$name/SKILL.md" ]; then say "skill: $target/$name present"; else say "skill: $target/$name MISSING"; failed=1; fi
      done
      [ -f "$target/specpilot-core/scripts/sp_init.py" ] || { say "skill: $target/specpilot-core MISSING"; failed=1; }
      continue
    fi

    mkdir -p "$target"
    # The shared bundle goes in once, next to the skills, because each SKILL.md
    # resolves it as ../specpilot-core.
    rm -rf "$target/specpilot-core"
    cp -R "$CORE" "$target/specpilot-core"
    count=0
    for skill in "$SKILLS"/*/; do
      [ -f "$skill/SKILL.md" ] || continue
      name=$(basename "$skill")
      rm -rf "$target/$name"
      cp -R "$skill" "$target/$name"
      count=$((count + 1))
    done
    say "skills: installed $count into $target"

    # Verify from the installed location, not from this folder.
    for skill in "$SKILLS"/*/; do
      name=$(basename "$skill")
      if [ ! -f "$target/$name/SKILL.md" ]; then
        say "verify: FAILED $target/$name/SKILL.md"
        failed=1
      fi
    done
    if [ -f "$target/specpilot-core/scripts/sp_init.py" ]; then
      say "verify: $target/specpilot-core/scripts/sp_init.py present"
    else
      say "verify: FAILED shared bundle at $target/specpilot-core"
      failed=1
    fi
  done
  [ "$failed" = 0 ] || exit 1
fi
