#!/bin/zsh
# r6 retry after the join hit a full disk: re-render body chunks 0+1, join with a disk check, preview, QA, deliver
set -e; setopt pipefail nullglob
cd "$(dirname "$0")"; eval "$(python3 proj.py --sh)"; P="$PJ_PYTHON"; FF="$PJ_FFMPEG"
for i in 2 3 4; do test -s full/asm/body_0$i.mp4; done
$P full_assemble.py chunk0 > full/asm_even.log 2>&1 &
$P full_assemble.py chunk1 > full/asm_odd.log 2>&1 &
wait
tail -1 full/asm_even.log full/asm_odd.log
for i in 0 1 2 3 4; do test -s full/asm/body_0$i.mp4; done
df -h ~ | tail -1
FREE=$(df -k ~ | tail -1 | awk '{print $4}'); test $FREE -gt 6500000 || { echo "NOT ENOUGH DISK FOR JOIN: $FREE KB"; exit 1; }
echo "== join"; rm -f full/asm/FINAL_4K.mp4 full/asm/PREVIEW_1080p.mp4
$P full_assemble.py join 2>&1 | tail -3
$FF -v error -y -i full/asm/FINAL_4K.mp4 -vf "scale=1920:1080:flags=lanczos" -c:v libx264 -preset medium -crf 19 -profile:v high -level:v 4.2 -maxrate 14M -bufsize 28M -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart full/asm/PREVIEW_1080p.mp4
mkdir -p full/qa
$FF -hide_banner -nostats -i full/asm/PREVIEW_1080p.mp4 -vf "blackdetect=d=0.25:pix_th=0.06,freezedetect=n=0.002:d=1.2" -an -f null - 2> full/qa/scan_r6.txt || true
$FF -hide_banner -nostats -i full/asm/FINAL_4K.mp4 -vn -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2 > full/qa/loud_r6.txt || true
$FF -v error -y -i full/asm/PREVIEW_1080p.mp4 -vf "select='not(mod(n\,900))',scale=480:270,tile=6x9" -frames:v 1 full/qa/sheet_r6.jpg || true
mkdir -p full/bak_round6_out && cp full/asm/chunks.json full/edl.json full/shots.json full/subs_body.json full/bak_round6_out/
D=/Users/aktorking/Downloads/danmejia-engine/out/2026-11-26/pending/TEMPLE-OF-TRUTH-R6; mkdir -p "$D"
ln -f full/asm/FINAL_4K.mp4 "$D/HOW TO STOP RUNNING FROM ANXIETY - Temple of Truth R6 (4K).mp4"
ln -f full/asm/PREVIEW_1080p.mp4 "$D/HOW TO STOP RUNNING FROM ANXIETY - Temple of Truth R6 (1080p preview).mp4"
rm -f full/asm/video.mp4 full/asm/body_*.mp4
df -h ~ | tail -1
echo FINISH-TEMPLE6-DONE
