#!/usr/bin/env bash
# Finish one monk-mode Short: tier plan -> hand hook/big words -> overlay -> -14 LUFS final.
#   bash tools/finish_short.sh <edit_dir> "<hook phrase>" [word1,word2]
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export PATH="$ROOT/tools/bin:$HOME/.local/bin:$PATH"
E="$1"; HOOK="$2"; BIG="${3:-}"
# one overlay at a time across all callers
LOCK="$ROOT/tools/.finish.lock"; until mkdir "$LOCK" 2>/dev/null; do sleep 20; done; trap 'rmdir "$LOCK"' EXIT
node "$ROOT/library/dan-text/make.cjs" "$E" "$E/dan-text" --mode monk
if [[ -n "$BIG" ]]; then python3 "$ROOT/tools/set_hook.py" "$E" "$HOOK" --big "$BIG"; else python3 "$ROOT/tools/set_hook.py" "$E" "$HOOK"; fi
bash "$ROOT/library/dan-text/build.sh" "$E" --keep-plan --mode monk
ffmpeg -v error -y -i "$E/final-dan.mp4" -c:v copy -af "loudnorm=I=-14:TP=-1.0:LRA=11" -c:a aac -b:a 192k -ar 48000 "$E/final-dan-loud.mp4"
echo "done $E $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$E/final-dan-loud.mp4")s"
