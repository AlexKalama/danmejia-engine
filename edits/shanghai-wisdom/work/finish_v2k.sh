#!/bin/zsh
# v2k: captions regenerated for the v2j cut (12:37 on were 2 s early; "So crazy, bro." captioned) - rebuild chunks 6-8, join, preview, QA
set -e
cd /Users/aktorking/Downloads/danmejia-engine/edits/shanghai-wisdom/work
P=~/.ai-video-editor/venv/bin/python; FF=~/.local/bin/ffmpeg
$P full_assemble.py chunk999 | tail -1
$P -c "import json; a=json.load(open('full/bak_v2j/chunks.json')); b=json.load(open('full/asm/chunks.json')); print('chunks', b)"
rm -f full/asm/body_06.mp4 full/asm/body_07.mp4 full/asm/body_08.mp4
$P full_assemble.py chunk6,7,8 > full/asm_v2k.log 2>&1; tail -3 full/asm_v2k.log
echo "== join"; $P full_assemble.py join | tail -2
$FF -v error -y -i full/asm/FINAL_4K.mp4 -vf "scale=1920:1080:flags=lanczos" -c:v libx264 -preset medium -crf 19 -profile:v high -level:v 4.2 -maxrate 14M -bufsize 28M -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart full/asm/PREVIEW_1080p.mp4
$FF -hide_banner -nostats -i full/asm/PREVIEW_1080p.mp4 -vf "blackdetect=d=0.25:pix_th=0.06,freezedetect=n=0.002:d=1.2" -an -f null - 2> full/qa/scan.txt || true
$FF -hide_banner -nostats -i full/asm/FINAL_4K.mp4 -vn -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2 > full/qa/loud.txt || true
echo FINISH-V2K-DONE
