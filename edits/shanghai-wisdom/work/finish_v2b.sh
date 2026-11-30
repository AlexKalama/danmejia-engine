#!/bin/zsh
# Shanghai v2 fix: re-assemble body chunks 2-9 (B-roll now true 30 fps), join, preview, QA, copy to pending.
set -e
cd /Users/aktorking/Downloads/danmejia-engine/edits/shanghai-wisdom/work
P=~/.ai-video-editor/venv/bin/python; FF=~/.local/bin/ffmpeg
for i in 02 03 04 05 06 07 08 09; do rm -f full/asm/body_$i.mp4; done
$P full_assemble.py chunk2,4,6,8 > full/asm_even2.log 2>&1 &
$P full_assemble.py chunk3,5,7,9 > full/asm_odd2.log 2>&1 &
wait
tail -4 full/asm_even2.log full/asm_odd2.log
echo "== join"; $P full_assemble.py join | tail -2
$FF -v error -y -i full/asm/FINAL_4K.mp4 -vf "scale=1920:1080:flags=lanczos" -c:v libx264 -preset medium -crf 19 -profile:v high -level:v 4.2 -maxrate 14M -bufsize 28M -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart full/asm/PREVIEW_1080p.mp4
$FF -hide_banner -nostats -i full/asm/PREVIEW_1080p.mp4 -vf "blackdetect=d=0.25:pix_th=0.06,freezedetect=n=0.002:d=1.2" -an -f null - 2> full/qa/scan.txt || true
$FF -hide_banner -nostats -i full/asm/FINAL_4K.mp4 -vn -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2 > full/qa/loud.txt || true
D=/Users/aktorking/Downloads/danmejia-engine/out/2026-11-16/pending/SHANGHAI-WISDOM-V2
cp full/asm/FINAL_4K.mp4 "$D/Everything Has a Checkout Date - Shanghai v2 (4K).mp4"
cp full/asm/PREVIEW_1080p.mp4 "$D/Everything Has a Checkout Date - Shanghai v2 (1080p preview).mp4"
echo FINISH-V2B-DONE
