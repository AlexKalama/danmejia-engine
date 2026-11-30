#!/bin/bash
# Prepares Claude Code's home before the loop starts. Keys come from the environment only.
set -euo pipefail
mkdir -p "$HOME/.claude"
# headless defaults: no telemetry prompts, no auto-update, the API key from the env is used
if [ ! -f "$HOME/.claude/settings.json" ]; then
  cat > "$HOME/.claude/settings.json" <<'JSON'
{
  "$schema": "https://json.schemastore.org/claude-code-settings.json",
  "env": { "DISABLE_AUTOUPDATER": "1" },
  "permissions": { "defaultMode": "default" }
}
JSON
fi
# Claude runs on your Claude account, not API credits (see README "Claude account")
if [ "${CLAUDE_AUTH:-subscription}" != "api" ] && [ -z "${CLAUDE_CODE_OAUTH_TOKEN:-}" ] \
   && [ ! -f "$HOME/.claude/.credentials.json" ]; then
  echo "WARNING: Claude CLI not logged in. Plan jobs will wait/fail until you set CLAUDE_CODE_OAUTH_TOKEN" \
       "(claude setup-token) or run: docker compose exec -it orchestrator claude  then /login" >&2
fi
if [ ! -d /engine/.claude/skills/dan-autopilot ]; then
  echo "WARNING: /engine has no dan-autopilot skill. Run deploy/vps/sync_engine.sh from the Mac first." >&2
fi
exec "$@"
