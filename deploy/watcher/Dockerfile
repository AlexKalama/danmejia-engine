# Dan Autopilot Drive watcher (lane C)
FROM python:3.12.16-slim-bookworm
ENV PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY watcher.py .
RUN useradd -m -u 1000 dan && mkdir -p /tmp/watcher && chown dan /tmp/watcher
USER dan
CMD ["python", "watcher.py"]
