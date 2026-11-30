#!/bin/bash
# Runs once on the first start of an empty postgres volume: a separate database for Evolution API
# (the WhatsApp gateway). On an existing volume run once:
#   docker compose exec postgres createdb -U dan evolution
set -euo pipefail
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" -c "CREATE DATABASE evolution OWNER $POSTGRES_USER"
