#!/usr/bin/env bash
# signature-motion: create a project from the studio root.  bash new_project.sh <slug> [16x9|9x16|1x1]
set -euo pipefail
SK="$(cd "$(dirname "$0")/.." && pwd)"; ST="${STUDIO:-$HOME/video-editing}"; [ -d "$ST" ] || ST="$HOME/Documents/video editing"; cd "$ST"
NAME="${1:?usage: new_project.sh <slug> [16x9|9x16|1x1]}"; D="projects/$(date +%F)_$(echo "$NAME" | tr 'A-Z ' 'a-z-' | tr -cd 'a-z0-9-')"
[ -e "$D" ] && { echo "exists: $D" >&2; exit 1; }
mkdir -p "$D"/{raw,edit,work,exports}; [ -f projects/_template/notes.md ] && cp projects/_template/notes.md "$D/"
cp "$SK"/template/{config.json,reel.js,score.py} "$D/edit/"; cp "$SK/template/storyboard.md" "$D/storyboard.md"
case "${2:-16x9}" in 9x16) sed -i.bak 's/"w": 1920, "h": 1080/"w": 1080, "h": 1920/' "$D/edit/config.json";; 1x1) sed -i.bak 's/"w": 1920, "h": 1080/"w": 1080, "h": 1080/' "$D/edit/config.json";; esac
rm -f "$D/edit/config.json.bak"; echo "$ST/$D"
