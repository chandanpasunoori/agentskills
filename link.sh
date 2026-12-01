#!/usr/bin/env bash
# Link every skill in ./skills into ~/.claude/skills, so Claude Code loads it straight from
# this repo and an edit here is live at once. Safe to rerun. It never replaces a real
# directory: move that one into skills/ first.
set -euo pipefail

src="$(cd "$(dirname "$0")" && pwd)/skills"
dest="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"
mkdir -p "$dest"
status=0

for dir in "$src"/*/; do
  [ -d "$dir" ] || continue
  dir="${dir%/}"
  name="$(basename "$dir")"
  target="$dest/$name"
  if [ -L "$target" ]; then
    old="$(readlink "$target")"
    if [ "$old" = "$dir" ]; then
      echo "ok       $name"
      continue
    fi
    ln -sfn "$dir" "$target"
    echo "relinked $name (was -> $old)"
  elif [ -e "$target" ]; then
    echo "skipped  $name: $target is a real directory, not a link" >&2
    status=1
  else
    ln -s "$dir" "$target"
    echo "linked   $name"
  fi
done

exit "$status"
