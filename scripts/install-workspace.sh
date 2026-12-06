#!/usr/bin/env bash
# Legt den Arbeitsordner an und kopiert Tools und Master-Prompt hinein.
# Überschreibt nie: Existiert eine Datei schon, landet die Repo-Version als <datei>.new daneben.
# Standard: neutrale Master-Prompt-Vorlage. Mit --example wird mein eigener Master-Prompt (Surf/Travel-Stil) kopiert.
set -euo pipefail
PROMPT=CLAUDE.template.md; [ "${1:-}" = "--example" ] && PROMPT=CLAUDE.md
REPO="$(cd "$(dirname "$0")/.." && pwd)"
AI_DIR="${AI_EDITING_DIR:-$HOME/Movies/AI Editing}"
ADAPTER_DIR="$HOME/.claude/mcp-adapters/concat-adapter"

place() { # src dst
  mkdir -p "$(dirname "$2")"
  if [ -e "$2" ]; then
    if cmp -s "$1" "$2"; then echo "  = $2 (identisch)"
    else cp "$1" "$2.new"; echo "  ! $2 existiert, neue Version: $2.new"; fi
  else cp "$1" "$2"; echo "  + $2"; fi
}

echo "Ordner in $AI_DIR"
for d in "Assets/sound effects" "Assets/video effects" Projekte Exports _tests _tools/storyboard; do
  mkdir -p "$AI_DIR/$d"
done

echo "Dateien"
place "$REPO/workspace/$PROMPT"         "$AI_DIR/CLAUDE.md"
place "$REPO/tools/storyboard/server.py"              "$AI_DIR/_tools/storyboard/server.py"
place "$REPO/tools/storyboard/storyboard-template.html" "$AI_DIR/_tools/storyboard/storyboard-template.html"
place "$REPO/tools/concat-adapter/adapter.py"         "$ADAPTER_DIR/adapter.py"
echo "Fertig. Eigene Sounds/Video-FX nach $AI_DIR/Assets kopieren und Claude asset-index.md schreiben lassen."
echo "Für Claude Desktop: den Inhalt von $AI_DIR/CLAUDE.md als Projekt-Anweisungen einfügen (siehe README)."
