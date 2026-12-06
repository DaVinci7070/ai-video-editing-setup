#!/usr/bin/env bash
# Registriert die MCP-Server in Claude Code (User-Scope). Liest URL/Token aus .env.
# --dry-run zeigt die Befehle, der Token wird dabei maskiert.
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
DRY=0; [ "${1:-}" = "--dry-run" ] && DRY=1
[ -f "$REPO/.env" ] && { set -a; . "$REPO/.env"; set +a; }
AI_DIR="${AI_EDITING_DIR:-$HOME/Movies/AI Editing}"
NAME="${EDITS_MCP_NAME:-metapilot-native}"
existing="$(claude mcp list 2>/dev/null || true)"

run() { # name, display, cmd...
  local n="$1" shown="$2"; shift 2
  if printf "%s\n" "$existing" | grep -q "^$n:"; then echo "= $n ist schon registriert (zum Ersetzen: claude mcp remove --scope user $n)"; return; fi
  echo "+ $shown"
  [ $DRY = 1 ] || "$@"
}

run storyboard "claude mcp add --scope user storyboard -e STORYBOARD_PORT=${STORYBOARD_PORT:-7431} -- /usr/bin/python3 -I \"$AI_DIR/_tools/storyboard/server.py\"" \
  claude mcp add --scope user storyboard -e "STORYBOARD_PORT=${STORYBOARD_PORT:-7431}" -- /usr/bin/python3 -I "$AI_DIR/_tools/storyboard/server.py"

run concat "claude mcp add --scope user concat -- /usr/bin/python3 -I ~/.claude/mcp-adapters/concat-adapter/adapter.py" \
  claude mcp add --scope user concat -- /usr/bin/python3 -I "$HOME/.claude/mcp-adapters/concat-adapter/adapter.py"

if [ -n "${EDITS_MCP_TOKEN:-}" ] && [ "${EDITS_MCP_TOKEN}" != "<YOUR_TOKEN>" ]; then
  run "$NAME" "claude mcp add --transport http --scope user $NAME ${EDITS_MCP_URL} --header \"Authorization: Bearer ****\"" \
    claude mcp add --transport http --scope user "$NAME" "${EDITS_MCP_URL:-http://127.0.0.1:19501/mcp}" --header "Authorization: Bearer ${EDITS_MCP_TOKEN}"
else
  echo "- $NAME übersprungen: EDITS_MCP_TOKEN in .env fehlt"
fi
echo "Claude Code neu starten, dann /mcp prüfen."
