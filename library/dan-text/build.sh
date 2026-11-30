#!/usr/bin/env bash
# Dan Mejia text system: tier plan -> transparent overlay -> final-dan.mp4
#   bash library/dan-text/build.sh <edit_dir> [--keep-plan] [--rebase] [--mode monk|civilian] [--front-only]
# --keep-plan  reuse <edit_dir>/dan-text/tierplan.json after hand edits
# --rebase     re-render the caption-free base even if base-nocap.mp4 exists
set -euo pipefail
EDIT="$(cd "${1:?usage: build.sh <edit_dir> [--keep-plan] [--rebase]}" && pwd)"; shift
KEEP=""; REBASE=""; MAKEARGS=()
while [[ $# -gt 0 ]]; do case $1 in --keep-plan) KEEP=--keep-plan;; --rebase) REBASE=1;; --front-only) MAKEARGS+=(--front-only);; --mode) MAKEARGS+=(--mode "$2"); shift;; esac; shift; done
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
export PATH="$ROOT/tools/bin:$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"
PROJ="$EDIT/dan-text"
export PRODUCER_ENABLE_CHUNKED_ENCODE="${PRODUCER_ENABLE_CHUNKED_ENCODE:-true}" FFMPEG_ENCODE_TIMEOUT_MS="${FFMPEG_ENCODE_TIMEOUT_MS:-1800000}"
PY="${PYTHON:-python3}"; [[ -x "$HOME/.ai-video-editor/venv/bin/python3" ]] && PY="$HOME/.ai-video-editor/venv/bin/python3"

# 1. caption-free base (ai-editor render with captions off; original plan kept as backup)
if [[ ! -f "$EDIT/base-nocap.mp4" || -n "$REBASE" ]]; then
  [[ -f "$EDIT/plan.with-captions.json" ]] || cp "$EDIT/plan.json" "$EDIT/plan.with-captions.json"
  [[ -f "$EDIT/render.mp4" && ! -f "$EDIT/render.with-captions.mp4" ]] && cp "$EDIT/render.mp4" "$EDIT/render.with-captions.mp4"
  "$PY" - "$EDIT/plan.json" <<'EOF'
import json,sys; p=json.load(open(sys.argv[1])); p["captions"]["style"]["present"]=False; json.dump(p,open(sys.argv[1],"w"),indent=1)
EOF
  "$PY" "$ROOT/vendor/ai-video-editor/plugins/ai-editor/skills/style-edit/scripts/edit.py" render "$EDIT"
  cp "$EDIT/render.mp4" "$EDIT/base-nocap.mp4"
fi

# 2. tier plan + overlay projects (front = A/B/C and D not behind; back = D behind subject)
node "$HERE/make.cjs" "$EDIT" "$PROJ" $KEEP ${MAKEARGS[@]+"${MAKEARGS[@]}"}
(cd "$PROJ/front" && npx --yes hyperframes render --format mov -o "$PROJ/front.mov" --quiet)
BEHIND="$(cat "$PROJ/behind.txt" 2>/dev/null || true)"
if [[ -n "$BEHIND" ]]; then
  (cd "$PROJ/back" && npx --yes hyperframes render --format mov -o "$PROJ/back.mov" --quiet)
fi

# 3. composite: base -> D text -> matted person (only in behind windows) -> other tiers
BASE="$EDIT/base-nocap.mp4"
if [[ -z "$BEHIND" ]]; then
  ffmpeg -v error -y -i "$BASE" -i "$PROJ/front.mov" -filter_complex "[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v]" \
    -map "[v]" -map 0:a? -c:v libx264 -crf 17 -preset medium -c:a copy "$EDIT/final-dan.mp4"
else
  # person matte only for the behind windows (cheap), each placed back at its time
  INPUTS=(-i "$BASE" -i "$PROJ/back.mov" -i "$PROJ/front.mov"); FC="[0:v][1:v]overlay=0:0:format=auto[b0];"; LAST=b0; n=3; k=0
  while read -r A B; do
    [[ -z "$A" ]] && continue
    M="$PROJ/matte_$k.mov"
    if [[ ! -f "$M" ]]; then
      ffmpeg -v error -y -ss "$A" -to "$B" -i "$BASE" -an -c:v libx264 -crf 12 "$PROJ/win_$k.mp4"
      npx --yes hyperframes remove-background "$PROJ/win_$k.mp4" -o "$M"
    fi
    INPUTS+=(-itsoffset "$A" -i "$M")
    FC+="[$LAST][$n:v]overlay=0:0:format=auto:eof_action=pass:enable='between(t,$A,$B)'[b$((k+1))];"
    LAST="b$((k+1))"; n=$((n+1)); k=$((k+1))
  done <<< "$BEHIND"
  FC+="[$LAST][2:v]overlay=0:0:format=auto,format=yuv420p[v]"
  ffmpeg -v error -y "${INPUTS[@]}" -filter_complex "$FC" -map "[v]" -map 0:a? -c:v libx264 -crf 17 -preset medium -c:a copy "$EDIT/final-dan.mp4"
fi
echo "[dan-text] wrote $EDIT/final-dan.mp4"
