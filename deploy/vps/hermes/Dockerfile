# Hermes Agent as the Dan Autopilot operator: Telegram alerts, daily health cron, "status" answers.
# Derived image only to add psql (the docs recommend derived images for system packages).
FROM nousresearch/hermes-agent:v0.23.3
USER root
RUN apt-get update \
 && apt-get install -y --no-install-recommends postgresql-client \
 && rm -rf /var/lib/apt/lists/*
# config.yaml, skills and scripts are mounted at /opt/dan-hermes and copied into /opt/data by setup.sh
