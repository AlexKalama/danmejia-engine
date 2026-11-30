#!/usr/bin/env bash
# Cut a slate Short whose spans.json is already written: reframe 9:16 -> build -> render -> verify -> captions
# -> style -> plan -> face. Then hand-set zooms/music/B-roll on top (see tools/finish_v4.sh).
#   bash tools/recut_short.sh <edit_dir> [max_pause]
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"; cd "$ROOT"
export PATH="$ROOT/tools/bin:$HOME/.local/bin:$PATH"
E="$1"; MP="${2:-0.4}"
R=vendor/ai-video-editor/plugins/ai-editor; C=$R/skills/cut/scripts; S=$R/skills/style-edit/scripts
PY="$HOME/.ai-video-editor/venv/bin/python $R/lib/ai_editor/run.py"
[[ -f "$E/source-wide.mp4" ]] || $PY $R/skills/clips/scripts/clips.py reframe "$E"
# constant 30 fps (the reframe output can drift by a frame)
VENC=(-c:v libx264 -preset veryfast -crf 16 -g 30 -bf 0 -pix_fmt yuv420p)   # DAN_VENC encoder switch (tools/venc.py); unset = these args unchanged
[[ "${DAN_VENC:-libx264}" == libx264 ]] || read -ra VENC <<< "$(python3 tools/venc.py map "${VENC[@]}")"
ffmpeg -v error -y -i "$E/source.mp4" -vf fps=30 "${VENC[@]}" -c:a aac -b:a 192k -ar 48000 "$E/.cfr.mp4" && mv "$E/.cfr.mp4" "$E/source.mp4"
python3 $C/build_timeline.py "$E/source.mp4" "$E" --max-pause "$MP"
python3 $C/render.py "$E/source.mp4" "$E"
$PY $C/verify_cut.py "$E" --engine whisper | tail -5 || true
python3 $C/retakes.py captions "$E" | tail -1
[[ -f "$E/style.json" ]] || python3 $R/lib/ai_editor/profile.py style "$E" || cp edits/img5277-attention-currency/style.json "$E/style.json"
python3 $S/plan.py "$E/style.json" "$E/captions.json" --aspect 9:16 | tail -1
$PY $S/face.py "$E" | tail -1
echo "RECUT_OK $E $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$E/cut.mp4")"
