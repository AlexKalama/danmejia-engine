#!/bin/bash
# Runs once, on the first start of an empty postgres volume, after 01-schema.sql.
# Makes a read-only role for Hermes (status answers, health cron) so the operator can never change data.
set -euo pipefail
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" \
     -v pw="$HERMES_DB_PASSWORD" <<'SQL'
CREATE ROLE hermes_ro LOGIN PASSWORD :'pw';
GRANT CONNECT ON DATABASE dan TO hermes_ro;
GRANT USAGE ON SCHEMA public TO hermes_ro;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO hermes_ro;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO hermes_ro;
SQL
