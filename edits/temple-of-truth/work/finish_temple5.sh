#!/bin/zsh
# r5 (Dan: 8:50 truth 3 cut off): one new shot, fresh tx/caps/mix, re-render ONLY the body chunk holding truth 3, splice it into the R4 master
set -e; setopt pipefail nullglob
cd "$(dirname "$0")"; eval "$(python3 proj.py --sh)"; P="$PJ_PYTHON"; FF="$PJ_FFMPEG"; A=full/asm
echo "== shot"; $P render_full.py 0 1 > render_r5.log 2>&1
$P -c "
import json,os; m=[s['file_out'] for s in json.load(open('full/shots.json')) if not os.path.exists(s['file_out'])]; print('missing shots', len(m)); assert not m"
echo "== transcription"; $P full_tx.py > full_tx_r5.log 2>&1
$P splice_check.py > full/qa/splice_check_r5.txt 2>&1 || true
echo "== captions"; $P full_caps.py | tail -1
echo "== mix"; $P full_audio.py | grep -E "transitions|I:|Peak|LRA" || true
$P make_manifest.py | tail -1
echo "== chunks"; $P full_assemble.py chunk999 | tail -1
K=$($P r5_plan.py)          # asserts every other chunk is unchanged (or shifted by the insert), prints the chunk to re-render
echo "re-render chunk $K"; rm -f $A/body_*.mp4
$P full_assemble.py chunk$K | tail -1
echo "== splice"; $P r5_splice.py $K
$FF -v error -y -i $A/FINAL_4K.mp4 -vf "scale=1920:1080:flags=lanczos" -c:v libx264 -preset medium -crf 19 -profile:v high -level:v 4.2 -maxrate 14M -bufsize 28M -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart $A/PREVIEW_1080p.mp4
$FF -hide_banner -nostats -i $A/PREVIEW_1080p.mp4 -vf "blackdetect=d=0.25:pix_th=0.06,freezedetect=n=0.002:d=1.2" -an -f null - 2> full/qa/scan_r5.txt || true
$FF -hide_banner -nostats -i $A/FINAL_4K.mp4 -vn -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2 > full/qa/loud_r5.txt || true
mkdir -p full/bak_round5_out && cp $A/chunks.json full/edl.json full/shots.json full/bak_round5_out/
D=/Users/aktorking/Downloads/danmejia-engine/out/2026-11-25/pending/TEMPLE-OF-TRUTH-R5; mkdir -p "$D"
ln -f $A/FINAL_4K.mp4 "$D/HOW TO STOP RUNNING FROM ANXIETY - Temple of Truth R5 (4K).mp4"
ln -f $A/PREVIEW_1080p.mp4 "$D/HOW TO STOP RUNNING FROM ANXIETY - Temple of Truth R5 (1080p preview).mp4"
rm -f $A/body_*.mp4 $A/r5_*.mp4
df -h ~ | tail -1
echo FINISH-TEMPLE5-DONE
