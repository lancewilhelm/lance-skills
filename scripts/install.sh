#!/usr/bin/env bash
# Link the lance-mode stack into each harness's skills folder. Safe to run again.
#
#   scripts/install.sh              link every skill, or change nothing if something is in the way
#   scripts/install.sh --dry-run    print what would happen
#   scripts/install.sh --replace    move anything in the way to a backup folder first
#   scripts/install.sh --uninstall  remove only the links that point into this repo
set -euo pipefail

SKILLS=(lance-mode setup-lance-mode ship release try-it design-candidates panel where-are-we cleanup)
TARGETS=("$HOME/.claude/skills" "$HOME/.codex/skills" "$HOME/.gemini/config/skills")

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
backup="$HOME/.local/share/lance-skills/backup/$(date +%Y%m%d-%H%M%S)-$$"
dry=0 replace=0 uninstall=0 blocked=0

for arg in "$@"; do
  case "$arg" in
    --dry-run) dry=1 ;;
    --replace) replace=1 ;;
    --uninstall) uninstall=1 ;;
    *) sed -n '2,7s/^# \{0,1\}//p' "${BASH_SOURCE[0]}"; exit 2 ;;
  esac
done

# Links into a disposable worktree would break when the worktree is removed.
if [ -f "$repo/.git" ]; then
  echo "Run this from the main checkout, not from a git worktree: $repo" >&2
  exit 1
fi

run() { if [ "$dry" = 1 ]; then echo "  would run: $*"; else "$@"; fi; }

# Look for conflicts first, so that a blocked run never leaves half of the stack linked.
if [ "$replace" = 0 ] && [ "$uninstall" = 0 ]; then
  for target in "${TARGETS[@]}"; do
    for skill in "${SKILLS[@]}"; do
      link="$target/$skill"
      if { [ -e "$link" ] || [ -L "$link" ]; } && [ "$(readlink "$link")" != "$repo/skills/$skill" ]; then
        echo "blocked  $link already exists"
        blocked=1
      fi
    done
  done
  if [ "$blocked" = 1 ]; then
    echo "Nothing was changed. Compare these, then run again with --replace to back them up and link." >&2
    exit 1
  fi
fi

for target in "${TARGETS[@]}"; do
  # Skip a harness that is not set up on this machine.
  if [ ! -d "$(dirname "$target")" ]; then
    echo "skip     $target (harness not found)"
    continue
  fi
  for skill in "${SKILLS[@]}"; do
    source="$repo/skills/$skill" link="$target/$skill"
    if [ -L "$link" ] && [ "$(readlink "$link")" = "$source" ]; then
      if [ "$uninstall" = 1 ]; then echo "unlink   $link"; run rm "$link"; else echo "ok       $link"; fi
      continue
    fi
    [ "$uninstall" = 1 ] && continue
    if [ -e "$link" ] || [ -L "$link" ]; then
      saved="$backup/$(basename "$(dirname "$target")")/$skill"
      echo "backup   $link -> $saved"
      run mkdir -p "$(dirname "$saved")"
      run mv "$link" "$saved"
    fi
    echo "link     $link"
    run mkdir -p "$target"
    run ln -s "$source" "$link"
  done
done
