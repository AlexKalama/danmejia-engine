#!/bin/zsh
# r5b: render the exact old chunk-2 frame range (9952 -> 16571+94) and splice it into R4
set -e; setopt pipefail nullglob
cd "$(dirname "$0")"; eval "$(python3 proj.py --sh)"; P="$PJ_PYTHON"; FF="$PJ_FFMPEG"; A=full/asm
cp full/bak_round4_out/chunks.json $A/chunks.json
rm -f $A/body_*.mp4 $A/range_*.mp4
$P full_assemble.py range:$($P -c "print((9952+.01)/30)"):$($P -c "print((16665-.01)/30)") | tail -2
mv $A/range_9952_16665.mp4 $A/body_02.mp4
echo "== splice"; $P r5_splice.py 2
$FF -v error -y -i $A/FINAL_4K.mp4 -vf "scale=1920:1080:flags=lanczos" -c:v libx264 -preset medium -crf 19 -profile:v high -level:v 4.2 -maxrate 14M -bufsize 28M -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart $A/PREVIEW_1080p.mp4
$FF -hide_banner -nostats -i $A/PREVIEW_1080p.mp4 -vf "blackdetect=d=0.25:pix_th=0.06,freezedetect=n=0.002:d=1.2" -an -f null - 2> full/qa/scan_r5.txt || true
$FF -hide_banner -nostats -i $A/FINAL_4K.mp4 -vn -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2 > full/qa/loud_r5.txt || true
mkdir -p full/bak_round5_out && cp full/edl.json full/shots.json full/bak_round5_out/
D=/Users/aktorking/Downloads/danmejia-engine/out/2026-11-25/pending/TEMPLE-OF-TRUTH-R5; mkdir -p "$D"
ln -f $A/FINAL_4K.mp4 "$D/HOW TO STOP RUNNING FROM ANXIETY - Temple of Truth R5 (4K).mp4"
ln -f $A/PREVIEW_1080p.mp4 "$D/HOW TO STOP RUNNING FROM ANXIETY - Temple of Truth R5 (1080p preview).mp4"
rm -f $A/body_*.mp4 $A/r5_*.mp4
df -h ~ | tail -1
echo FINISH-TEMPLE5-DONE
