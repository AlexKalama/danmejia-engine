#!/bin/bash
# One-time (and safe to re-run) Hermes setup inside the hermes container:
#   docker compose exec hermes bash /opt/dan-hermes/setup.sh
# Copies our config, skill and health script into the Hermes home and registers the daily health cron.
set -euo pipefail
SRC=/opt/dan-hermes
HOME_DIR=${HERMES_HOME:-/opt/data}

cp "$SRC/config.yaml" "$HOME_DIR/config.yaml"
mkdir -p "$HOME_DIR/skills/dan" "$HOME_DIR/scripts"
rm -rf "$HOME_DIR/skills/dan/dan-status"
cp -r "$SRC/skills/dan-status" "$HOME_DIR/skills/dan/dan-status"
cp "$SRC/scripts/dan-health.sh" "$HOME_DIR/scripts/dan-health.sh"
chmod +x "$HOME_DIR/scripts/dan-health.sh"

if hermes cron list 2>/dev/null | grep -q "dan-daily-health"; then
  echo "cron dan-daily-health already registered"
else
  # script-only job: no LLM tokens, stdout goes to Dan's Telegram DM
  hermes cron create "every day at 8am" --no-agent --script dan-health.sh \
         --deliver telegram --name "dan-daily-health"
fi

echo "Hermes set up. Test the alert path:  hermes send --to telegram \"Dan Autopilot: Hermes is connected\""
echo "Restart once so the gateway reads the new config:  docker compose restart hermes"
