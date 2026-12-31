#!/usr/bin/env sh
# Install the SpecPilot skill and bootstrap the .specify/ structure it runs in.
#
#   ./sp-install.sh                    bootstrap ./.specify, and copy the skill into the agents found
#   ./sp-install.sh --project DIR      bootstrap DIR instead of the current directory
#   ./sp-install.sh --claude           copy the skill to ~/.claude/skills
#   ./sp-install.sh --opencode         copy the skill to ~/.config/opencode/skills
#   ./sp-install.sh --antigravity      copy the skill to ~/.gemini/config/skills
#   ./sp-install.sh --agents           copy the skill to ~/.agents/skills
#   ./sp-install.sh --all              copy the skill to every one of those
#   ./sp-install.sh --no-bootstrap     only copy the skill
#   ./sp-install.sh --no-skill         only bootstrap .specify
#   ./sp-install.sh --check            report what is missing, write nothing
#
# Nothing needs root. Python 3.9+ is required for the scripts the skill drives.
set -eu

DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
NAME=specpilot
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
    -h|--help) sed -n '2,20p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    *) say "error: unknown option $1 (try --help)"; exit 2 ;;
  esac
  shift
done

if ! command -v "$PY" >/dev/null 2>&1; then
  say "error: $PY not found. Install Python 3.9+ or set SP_PYTHON."
  exit 1
fi
say "python: $("$PY" -V 2>&1)"

if [ "$do_bootstrap" = 1 ]; then
  if [ ! -d "$project" ]; then
    say "error: project directory does not exist: $project"
    exit 1
  fi
  if [ "$check_only" = 1 ]; then
    "$PY" "$DIR/scripts/sp_init.py" --project "$project" --check
  else
    "$PY" "$DIR/scripts/sp_init.py" --project "$project"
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
  for target in $targets; do
    dest="$target/$NAME"
    if [ "$check_only" = 1 ]; then
      if [ -f "$dest/SKILL.md" ]; then say "skill: $dest present"; else say "skill: $dest MISSING"; fi
      continue
    fi
    mkdir -p "$target"
    if [ -e "$dest" ]; then
      say "replacing $dest"
      rm -rf "$dest"
    fi
    mkdir -p "$dest"
    cp -R "$DIR/SKILL.md" "$DIR/README.md" "$DIR/DIFFERENCES.md" "$DIR/UPSTREAM.md" \
          "$DIR/LICENSE" "$DIR/lessons.md" "$DIR/commands" "$DIR/references" \
          "$DIR/templates" "$DIR/scripts" "$DIR/extensions" "$dest/"
    if [ -f "$dest/SKILL.md" ]; then
      say "skill: installed $dest"
    else
      say "skill: FAILED to install $dest"
      exit 1
    fi
  done
fi
