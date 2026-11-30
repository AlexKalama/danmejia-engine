#!/bin/zsh
# r7 (Dan 2026-11-26: swap the first montage line - Ash looked away - for Dan's "I'm having a panic attack"): hook -> mix -> splice onto R6 -> preview -> QA -> deliver
set -e; setopt pipefail nullglob
cd "$(dirname "$0")"; eval "$(python3 proj.py --sh)"; P="$PJ_PYTHON"; FF="$PJ_FFMPEG"
echo "== hook"; $P full_hook.py; $P hook4.py all > hook4_r7.log 2>&1; tail -2 hook4_r7.log
echo "== mix"; $P full_audio.py | grep -E "hook|I:|Peak|LRA" || true
echo "== splice"; $P r7_splice.py
rm -f full/asm/PREVIEW_1080p.mp4
$FF -v error -y -i full/asm/FINAL_4K.mp4 -vf "scale=1920:1080:flags=lanczos" -c:v libx264 -preset medium -crf 19 -profile:v high -level:v 4.2 -maxrate 14M -bufsize 28M -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart full/asm/PREVIEW_1080p.mp4
$FF -hide_banner -nostats -i full/asm/PREVIEW_1080p.mp4 -vf "blackdetect=d=0.25:pix_th=0.06,freezedetect=n=0.002:d=1.2" -an -f null - 2> full/qa/scan_r7.txt || true
$FF -hide_banner -nostats -i full/asm/FINAL_4K.mp4 -vn -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2 > full/qa/loud_r7.txt || true
mkdir -p full/bak_round7_out && cp full/hook.json full/hook_words.json full/timeline.json full/bak_round7_out/
D=/Users/aktorking/Downloads/danmejia-engine/out/2026-11-26/pending/TEMPLE-OF-TRUTH-R7; mkdir -p "$D"
ln -f full/asm/FINAL_4K.mp4 "$D/HOW TO STOP RUNNING FROM ANXIETY - Temple of Truth R7 (4K).mp4"
ln -f full/asm/PREVIEW_1080p.mp4 "$D/HOW TO STOP RUNNING FROM ANXIETY - Temple of Truth R7 (1080p preview).mp4"
df -h ~ | tail -1
echo FINISH-TEMPLE7-DONE
