#!/bin/zsh
# Intake audio the Shanghai run made by hand (no script existed): run once after ex48.sh.
#   audio/NN.wav     16 kHz mono of each clip      -> tx2.py (whole-clip transcripts)
#   ref8k/rNN.wav    8 kHz mono of each clip       -> align_export.py
#   export_8k.wav    8 kHz mono of the FlowState export -> align_export.py
# PROJECT: same NN_ naming rule as ex48.sh
set -e
cd "$(dirname "$0")"; eval "$(python3 proj.py --sh)"
mkdir -p audio "$PJ_REF8K_DIR"
for f in "$PJ_RAW_DIR"/*.insv; do
  n=$(basename "$f" | cut -c1-2)
  [ -f audio/$n.wav ] || "$PJ_FFMPEG" -nostdin -v error -i "$f" -map 0:a:0 -ac 1 -ar 16000 -c:a pcm_s16le audio/$n.wav
  [ -f "$PJ_REF8K_DIR/r$n.wav" ] || "$PJ_FFMPEG" -nostdin -v error -i "$f" -map 0:a:0 -ac 1 -ar 8000 -c:a pcm_s16le "$PJ_REF8K_DIR/r$n.wav"
done
[ -f export_8k.wav ] || "$PJ_FFMPEG" -nostdin -v error -i "$PJ_EXPORT_360" -map 0:a:0 -ac 1 -ar 8000 -c:a pcm_s16le export_8k.wav
echo PREP-AUDIO-DONE
