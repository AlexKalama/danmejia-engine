# Dan Autopilot orchestrator (lane C): deterministic job loop + Claude Code headless.
# Node (Claude Code CLI, HyperFrames), Python (loop, engine tools), ffmpeg (ffprobe for planning).
FROM node:22.23.5-bookworm-slim

ARG CLAUDE_CODE_VERSION=2.1.329
ENV PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 PIP_BREAK_SYSTEM_PACKAGES=1 \
    DISABLE_AUTOUPDATER=1 CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1 \
    ENGINE_DIR=/engine WORK_DIR=/work DAN_ORCH_DIR=/app

RUN apt-get update \
 && apt-get install -y --no-install-recommends python3 python3-pip python3-venv ffmpeg jq ca-certificates \
      fonts-dejavu-core tini \
 && rm -rf /var/lib/apt/lists/* \
 && ln -sf /usr/bin/python3 /usr/local/bin/python \
 && npm install -g @anthropic-ai/claude-code@${CLAUDE_CODE_VERSION} \
 && npm cache clean --force

WORKDIR /app
COPY requirements.txt .
RUN pip3 install -r requirements.txt
COPY *.py entrypoint.sh ./

# run as an unprivileged user; the node image already has uid 1000 "node", rename it "dan"
RUN usermod -l dan -d /home/dan -m node && groupmod -n dan node \
 && mkdir -p /work /engine /home/dan/.claude && chown -R dan:dan /work /home/dan
USER dan
ENV HOME=/home/dan

ENTRYPOINT ["/usr/bin/tini", "--", "/app/entrypoint.sh"]
CMD ["python3", "/app/orchestrator.py"]
