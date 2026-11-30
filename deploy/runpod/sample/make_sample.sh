#!/usr/bin/env bash
# Build a fake "R2 bucket" folder for handler.py --local:
#   bash deploy/runpod/sample/make_sample.sh <root> [source.mp4]
# <root>/sources/<sid>/original.mp4   10 s of the given clip (or a generated test pattern + tone)
# <root>/bundles/<job_id>.tar.gz      render.sh + captions.ass + job.json (packed like the VPS does)
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$1"; SRC="${2:-}"
JOB=$(python3 -c "import json;print(json.load(open('$HERE/job.json'))['job_id'])")
SID=$(python3 -c "import json;print(json.load(open('$HERE/job.json'))['source_id'])")
mkdir -p "$ROOT/sources/$SID" "$ROOT/bundles"
if [[ -n "$SRC" ]]; then
  ffmpeg -v error -y -ss 12 -i "$SRC" -t 10 -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -c:a aac "$ROOT/sources/$SID/original.mp4"
else
  ffmpeg -v error -y -f lavfi -i "testsrc2=size=1080x1920:rate=30" -f lavfi -i "sine=frequency=440:sample_rate=48000" -t 10 \
    -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -c:a aac "$ROOT/sources/$SID/original.mp4"
fi
STAGE=$(mktemp -d); cp "$HERE/bundle/render.sh" "$HERE/bundle/captions.ass" "$HERE/job.json" "$STAGE/"
tar -C "$STAGE" -czf "$ROOT/bundles/$JOB.tar.gz" render.sh captions.ass job.json; rm -rf "$STAGE"
echo "sample root: $ROOT  (job $JOB)"
