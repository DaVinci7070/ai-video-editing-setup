#!/usr/bin/env bash
# Prüft, welche Teile des AI-Video-Editing-Setups installiert sind. Ändert nichts.
set -u
AI_DIR="${AI_EDITING_DIR:-$HOME/Movies/AI Editing}"
ok()   { printf "  \033[32m✓\033[0m %-28s %s\n" "$1" "$2"; }
miss() { printf "  \033[31m✗\033[0m %-28s %s\n" "$1" "$2"; }
cmd()  { # name, binary, version-command
  if command -v "$2" >/dev/null 2>&1; then ok "$1" "$(eval "$3" 2>/dev/null | head -1)"; else miss "$1" "fehlt"; fi; }
path() { if [ -e "$2" ]; then ok "$1" "$2"; else miss "$1" "fehlt: $2"; fi; }

echo "Basis"
[ "$(uname -m)" = arm64 ] && ok "Apple Silicon" "$(uname -m)" || miss "Apple Silicon" "$(uname -m) (geht, aber langsamer)"
cmd "Homebrew" brew "brew --version"
cmd "Claude Code" claude "claude --version"
cmd "Node.js" node "node -v"
cmd "Python 3" python3 "python3 --version"
cmd "uv" uv "uv --version"
cmd "ffmpeg" ffmpeg "ffmpeg -version"
cmd "gh (GitHub CLI)" gh "gh --version"
path "Google Chrome" "/Applications/Google Chrome.app"

echo "Transkription"
cmd "mlx-whisper" mlx_whisper "echo installiert"
cmd "whisper.cpp" whisper-cli "brew list --versions whisper-cpp"

echo "Motion Graphics"
cmd "HyperFrames CLI" hyperframes "hyperframes --version"
if [ -f "$HOME/.claude/plugins/installed_plugins.json" ] && grep -q '"hyperframes@hyperframes"' "$HOME/.claude/plugins/installed_plugins.json"; then
  ok "HyperFrames Plugin" "installiert"; else miss "HyperFrames Plugin" "fehlt"; fi
path "/effects Skill" "$HOME/.claude/skills/effects/SKILL.md"

echo "Editoren"
path "Meta Edits" "/Applications/Edits.app"
path "Concat" "${CONCAT_BIN:-/Applications/Concat.app/Contents/MacOS/concat}"

echo "Arbeitsordner"
path "Arbeitsordner" "$AI_DIR"
path "Master-Prompt" "$AI_DIR/CLAUDE.md"
path "Asset-Index" "$AI_DIR/asset-index.md"
path "Assets" "$AI_DIR/Assets"
path "Storyboard-MCP" "$AI_DIR/_tools/storyboard/server.py"
path "Concat-Adapter" "$HOME/.claude/mcp-adapters/concat-adapter/adapter.py"

echo "MCP-Server in Claude Code"
if command -v claude >/dev/null 2>&1; then
  list="$(claude mcp list 2>/dev/null)"
  for n in storyboard concat metapilot-native; do
    if printf "%s\n" "$list" | grep -q "^$n:"; then ok "$n" "registriert"; else miss "$n" "nicht registriert"; fi
  done
fi
